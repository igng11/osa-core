from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from docx import Document
from docx.enum.section import WD_SECTION
from docx.image.image import Image
from docx.oxml.ns import qn
from docx.shared import Emu, Pt

from engine import (
    apply_document_geometry,
    overflowing_word,
    embed_fonts,
    get_asset_path,
    get_colors,
    get_gradient_stops,
    get_token_px,
    get_typography,
    load_osa_config,
    load_type_styles,
    set_document_defaults,
    text_width_px,
    wrap_lines,
)
from components import (
    Canvas,
    ShapeIds,
    TextSpan,
    add_logo,
    add_reserved_block,
    add_rounded_card,
    append_canvas_to_paragraph,
    append_paragraph_xml,
    paragraph_xml,
    rich_spans,
    run_props_xml,
    run_xml,
    set_page_background_color,
)


# ---------------------------------------------------------------------------
# Composición A4 (14_Documentos_A4.md). Medidas en px a 96 dpi.
# Lo que el paquete publica como token (márgenes, gutter, padding, radios,
# sellos, degradado) se lee de tokens.json; acá quedan solo las medidas de
# composición que el paquete escribe en prosa.
# ---------------------------------------------------------------------------

CONTENT_TOP_PX = 120          # "El titular empieza en y=120".
TITLE_GAP_PX = 32             # "El contenido corre desde 120, a 32 del titular".
COVER_TITLE_GAP_PX = 32       # Portada: "32 debajo [del sello], el título".
TEXT_COLUMNS = 8              # "Texto corrido en 8 columnas".
PILL_HEIGHT_PX = 24           # Pill de sección / de etapa: alto 24.
PILL_PADDING_X_PX = 12
PILL_TOP_PX = 64              # "Pill de sección en (56, 64)".
PAGE_NUMBER_CENTER_FROM_BOTTOM_PX = 28   # "n de N" con el centro en y=1095.
EJE_LINE_HEIGHT_PX = 4        # Línea del eje: alto 4 (8 × 0,5).
EJE_LINE_SHARES = (("block", 0.40), ("title_second_tone", 0.30), ("data", 0.30))
CRYSTAL_AIR_PX = 32           # Cristal: al menos 32 de aire con el texto (A4).
CLOSING_CRYSTAL_AIR_PX = 64   # Cierre: al menos 64 de aire con titular y texto.
CHIP_PX = 32                  # Chips Ø32 a Ø56 en A4.
CONTACT_ROW_PX = 40
SERIES_FIGURE_PX = 48         # Cifra: "Serie 48" cuando la de 80 no entra.
PROCESS_PADDING_PX = 16       # P8 en A4: padding de 16.
BLOCK_GAP_PX = 32             # Separación antes de un módulo.
AFTER_MODULE_GAP_PX = 48      # Separación después de un módulo.
PARAGRAPH_GAP_PX = 14         # "con 14 entre párrafos".
SUBTITLE_BEFORE_PX = 48
SUBTITLE_AFTER_PX = 16
CARD_ROW_GAP_PX = 12

PAGE_KINDS = {"free", "cover", "content", "closing"}
TITLE_STYLES = {"display", "h1", "h2", "h3"}


class OsaPlanBuilder:
    def __init__(
        self,
        project_root: Path,
        plan_path: Path,
        config_path: Path | None = None,
        *,
        embed_fonts: bool = True,
    ):
        self.project_root = project_root.resolve()
        self.plan_path = plan_path.resolve()
        self.config_path = (
            config_path.resolve() if config_path is not None else self.project_root
        )
        self.embed_fonts = embed_fonts

        self.config = load_osa_config(self.config_path)
        self.colors = get_colors(self.config)
        self.typography = get_typography(self.config)
        self.styles = load_type_styles(self.config)

        with self.plan_path.open("r", encoding="utf-8-sig") as f:
            self.plan = yaml.safe_load(f)

        if not isinstance(self.plan, dict):
            raise ValueError(f"Document plan must be a YAML mapping: {self.plan_path}")

        self.doc = Document()
        self.ids = ShapeIds()
        self.warnings: list[str] = []

        if self.doc.paragraphs:
            p = self.doc.paragraphs[0]
            p._element.getparent().remove(p._element)

    # ------------------------------------------------------------------
    # Identity lookups
    # ------------------------------------------------------------------

    @property
    def display_family(self):
        return self.typography["display"]["family"]

    @property
    def body_family(self):
        return self.typography["body"]["family"]

    def resolve_color(self, name: str) -> str:
        """Resolve a semantic role (title, card...) or an identity token
        name (navy, superficie...). Values come from the OSA package's
        tokens.json; anything else is rejected."""
        if name not in self.colors:
            raise ValueError(
                f"Unknown OSA color role or token: {name}. "
                f"Known: {', '.join(sorted(self.colors))}"
            )

        return self.colors[name]

    def token_px(self, group: str, name: str) -> float:
        return get_token_px(self.config, group, name)

    def style(self, key: str):
        if key not in self.styles:
            raise ValueError(
                f"Unknown A4 text style: {key}. Known: {', '.join(sorted(self.styles))}"
            )
        return self.styles[key]

    def pending_fill(self, background: str | None = None) -> str:
        """Fill of the [dato] mark; on a surface of the same color it falls
        back to the page color so the mark stays visible."""
        fill = self.resolve_color("pending")
        if background is not None and background.upper() == fill.upper():
            return self.resolve_color("page")
        return fill

    # ------------------------------------------------------------------
    # Geometry
    # ------------------------------------------------------------------

    def get_document_config(self) -> dict[str, Any]:
        document_cfg = self.plan.get("document", {})

        if not isinstance(document_cfg, dict):
            raise ValueError("document must be a mapping")

        deck_keys = {
            "canvas",
            "aspect_ratio",
            "deck",
            "resolution",
            "width_px",
            "height_px",
        }
        size = str(document_cfg.get("size", "")).strip().lower()

        if deck_keys.intersection(document_cfg) or size in {"deck", "1920x1080"}:
            raise ValueError(
                "Deck geometry is forbidden in OSA Doc. "
                "Documents must use formats.document."
            )

        fmt = self.config["formats"]["document"].copy()

        if "size" in document_cfg:
            fmt["default_size"] = document_cfg["size"]

        if "orientation" in document_cfg:
            fmt["default_orientation"] = document_cfg["orientation"]

        if "margins_mm" in document_cfg:
            fmt["default_margins_mm"] = document_cfg["margins_mm"]

        cfg = dict(self.config)
        cfg["formats"] = dict(self.config["formats"])
        cfg["formats"]["document"] = fmt

        return cfg

    def create_page_section(self, index: int):
        if index == 0:
            section = self.doc.sections[0]
        else:
            section = self.doc.add_section(WD_SECTION.NEW_PAGE)

        apply_document_geometry(section, self.get_document_config())

        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False

        return section

    @staticmethod
    def _px(length) -> float:
        return int(length) / 9525

    def page_geometry(self, section) -> dict[str, float]:
        g = {
            "page_w": self._px(section.page_width),
            "page_h": self._px(section.page_height),
            "left": self._px(section.left_margin),
            "right": self._px(section.right_margin),
            "bottom": self._px(section.bottom_margin),
            "top": self._px(section.top_margin),
        }
        g["content_w"] = g["page_w"] - g["left"] - g["right"]
        gutter = self.token_px("spacing", "a4-gutter")
        g["gutter"] = gutter
        g["col"] = (g["content_w"] - 11 * gutter) / 12
        return g

    def span(self, columns: float) -> float:
        g = self.geo
        columns = max(1, min(12, columns))
        return columns * g["col"] + (columns - 1) * g["gutter"]

    def apply_background(self, section, background: dict[str, Any] | None):
        document_rules = self.config["formats"]["document"]["rules"]

        if not background:
            background = {
                "type": "color",
                "value": document_rules["default_background"],
            }

        if not isinstance(background, dict):
            raise ValueError("Page background must be a mapping")

        bg_type = background.get("type")

        if bg_type == "color":
            token = background["value"]
            allowed = document_rules.get("allowed_backgrounds", ["page"])

            if token not in allowed:
                raise ValueError(
                    f"Solid document background '{token}' is forbidden. "
                    f"Allowed: {', '.join(allowed)} (see formats.document.guide)."
                )

            color = self.resolve_color(token)
            set_page_background_color(section, color)
            self.page_background = color

        else:
            raise ValueError(f"Unsupported background type: {bg_type}")

    # ------------------------------------------------------------------
    # Page furniture: header (pill + sello), footer (n de N), cover
    # ------------------------------------------------------------------

    def _sello_path(self) -> Path:
        path = get_asset_path(self.config, "logo.sello_navy_png")
        if not path.exists():
            raise FileNotFoundError(f"Logo not found: {path}")
        return path

    def _tight_paragraph(self, p_element) -> None:
        """Header/footer/section-break paragraph that takes no height."""
        spacing = p_element.get_or_add_pPr().get_or_add_spacing()
        spacing.set(qn("w:before"), "0")
        spacing.set(qn("w:after"), "0")
        spacing.set(qn("w:line"), "20")
        spacing.set(qn("w:lineRule"), "exact")

    def pill_width(self, text: str) -> float:
        return text_width_px(text, self.style("label")) + 2 * PILL_PADDING_X_PX

    def draw_pill(self, canvas: Canvas, x: float, y: float, text: str, *, filled: bool = False):
        label = self.style("label")
        navy = self.resolve_color("title")
        fill = navy if filled else self.resolve_color("page")
        text_color = self.resolve_color("on_block") if filled else navy
        width = self.pill_width(text)
        para = paragraph_xml(
            [TextSpan(text, style=label, color=text_color)],
            line_px=label.line_px,
            align="center",
        )
        canvas.shape(
            x, y, width, PILL_HEIGHT_PX,
            fill=fill, stroke=navy, stroke_px=1, radius_px=PILL_HEIGHT_PX / 2,
            paragraphs=[para], v_anchor="ctr", name="OSA pill",
        )
        return width

    def add_internal_header(self, section, label: str | None):
        g = self.geo
        header_p = section.header.paragraphs[0]._p
        self._tight_paragraph(header_p)
        section.header_distance = Emu(0)
        canvas = Canvas(self.ids, rel_h="page", rel_v="page")
        sello = self.token_px("sello", "sello-a4")
        top = self.token_px("spacing", "a4-margen")
        canvas.image(
            section.header.part, self._sello_path(),
            g["page_w"] - g["right"] - sello, top, sello, sello, name="OSA sello",
        )
        if label:
            pill_y = top + (sello - PILL_HEIGHT_PX) / 2
            self.draw_pill(canvas, g["left"], pill_y, label)
        append_canvas_to_paragraph(header_p, canvas)

    def add_page_number(self, section, number: int, total: int):
        label = self.style("label")
        navy = self.resolve_color("title")
        line = label.line_px
        section.footer_distance = Pt(
            0.75 * (PAGE_NUMBER_CENTER_FROM_BOTTOM_PX - line / 2)
        )

        rpr = run_props_xml(label, navy)

        def field(instr: str, cached: int) -> str:
            # Campo complejo con el mismo formato en todos sus tramos: Word
            # conserva el estilo del código al actualizar el resultado.
            return (
                f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r>'
                f'<w:r>{rpr}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
                f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r>'
                f"{run_xml(str(cached), label, navy)}"
                f'<w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>'
            )

        extra = (
            field("PAGE", number)
            + run_xml(" de ", label, navy)
            + field("NUMPAGES", total)
        )
        footer = section.footer
        old = footer.paragraphs[0]._p
        xml = paragraph_xml(
            [TextSpan("", style=label, color=navy)],
            line_px=line, align="right", extra_runs=extra,
        )
        from docx.oxml import parse_xml

        old.getparent().replace(old, parse_xml(xml))

    def add_eje_line(self, canvas: Canvas):
        g = self.geo
        x = 0.0
        y = g["page_h"] - EJE_LINE_HEIGHT_PX
        for role, share in EJE_LINE_SHARES:
            width = g["page_w"] * share
            canvas.shape(
                x, y, width + 0.5, EJE_LINE_HEIGHT_PX,
                fill=self.resolve_color(role), name="OSA línea del eje",
            )
            x += width

    # ------------------------------------------------------------------
    # Flow helpers
    # ------------------------------------------------------------------

    def take_gap(self, before: float) -> float:
        """Collapse the previous block's gap after with this one's before."""
        if self.first_on_page:
            self.first_on_page = False
            return 0.0
        gap = max(self.pending_after, before)
        self.pending_after = 0.0
        return gap

    def finish_block(self, height: float, after: float):
        self.y += height
        self.pending_after = after

    def add_text_paragraph(
        self,
        text: str,
        *,
        style,
        color: str,
        before: float,
        width_px: float | None = None,
        align: str = "left",
        keep_next: bool = False,
        background: str | None = None,
    ):
        width_px = self.geo["content_w"] if width_px is None else width_px
        right_indent = max(0.0, self.geo["content_w"] - width_px)
        spans = rich_spans(
            text, style=style, color=color,
            pending_fill=self.pending_fill(background or self.page_background),
            emphasis=self._medium(style),
        )
        xml = paragraph_xml(
            spans, line_px=style.line_px, before_px=before,
            right_indent_px=right_indent, align=align, keep_next=keep_next,
        )
        p = append_paragraph_xml(self.doc, xml)
        self.page_paragraphs.append(p)
        lines = len(wrap_lines(text.replace("**", ""), style, width_px))
        return p, before + lines * style.line_px

    def _medium(self, style):
        if style.weight == 500:
            return style
        return style.with_weight(500, self.config)

    def text_width(self, block: dict[str, Any], default: str = "text") -> float:
        width = block.get("width", default)
        if width == "full":
            return self.geo["content_w"]
        if width == "text":
            return self.span(TEXT_COLUMNS)
        if isinstance(width, (int, float)):
            return self.span(float(width))
        raise ValueError(f"Unsupported width: {width} (text | full | 1-12 columns)")

    def reserve(self, canvas: Canvas, *, before: float, height: float):
        """Flow reservation that hosts ``canvas``; ``before`` is folded into
        the reserved height so the anchors and the gap never drift apart."""
        p = add_reserved_block(self.doc, canvas, height_px=before + height)
        self.page_paragraphs.append(p)
        return p

    # ------------------------------------------------------------------
    # Blocks
    # ------------------------------------------------------------------

    def add_block(self, block: dict[str, Any]):
        if not isinstance(block, dict):
            raise ValueError("Each document block must be a mapping")

        block_type = block["type"]
        handler = getattr(self, f"block_{block_type}", None)
        if handler is None:
            raise ValueError(f"Unsupported block type: {block_type}")
        handler(block)

    # -- legacy-compatible blocks ---------------------------------------

    def block_heading(self, block: dict[str, Any]):
        style_key = block.get("style", "h2" if self.kind == "free" else "h3")
        if style_key not in TITLE_STYLES:
            raise ValueError(f"heading.style must be one of {sorted(TITLE_STYLES)}")
        style = self.style(style_key)
        if "size" in block or "line_height" in block:
            style = style.with_size(
                float(block.get("size", style.size_pt)) / 0.75,
                block.get("line_height"),
            )
        color = self.resolve_color(block.get("color", "title"))
        if style_key == "h3" and self.kind != "free":
            before = block.get("space_before", SUBTITLE_BEFORE_PX)
            after = SUBTITLE_AFTER_PX
        else:
            before = block.get("space_before", 0)
            after = block.get("space_after", PARAGRAPH_GAP_PX)
        gap = self.take_gap(before)
        _, height = self.add_text_paragraph(
            block["text"], style=style, color=color, before=gap,
            width_px=self.text_width(block, "full"), keep_next=True,
        )
        self.finish_block(height, after)

    def block_body(self, block: dict[str, Any]):
        style_key = block.get("style", "cuerpo")
        if style_key == "lead":
            # "Párrafo en cuerpo grande 18" (cierre): la medida del título de
            # tarjeta, en Regular.
            style = self.style("titulo_tarjeta")
        else:
            style = self.style(style_key)
        if "size" in block or "line_height" in block:
            style = style.with_size(
                float(block.get("size", style.size_pt)) / 0.75,
                block.get("line_height"),
            )
        color = self.resolve_color(block.get("color", "body"))
        gap = self.take_gap(block.get("space_before", 0))
        default_width = "full" if self.kind == "free" else "text"
        _, height = self.add_text_paragraph(
            block["text"], style=style, color=color, before=gap,
            width_px=self.text_width(block, default_width),
        )
        self.finish_block(height, block.get("space_after", PARAGRAPH_GAP_PX))

    def block_logo(self, block: dict[str, Any]):
        if self.kind != "free":
            # En páginas con tipo, el sello lo pone el engine (header o
            # portada): uno por página, en su posición.
            self.warnings.append("logo block ignored: the page kind places the sello")
            return
        asset_ref = block.get("asset", "logo.sello_navy_png")
        if "." not in asset_ref:
            asset_ref = f"logo.{asset_ref}"

        p = add_logo(
            self.doc,
            get_asset_path(self.config, asset_ref),
            # Sello Ø48 px en portada A4 ≈ 12,7 mm (14_Documentos_A4.md).
            width_mm=block.get("width_mm", 12.7),
        )
        self.page_paragraphs.append(p._p)
        self.first_on_page = False
        self.pending_after = PARAGRAPH_GAP_PX

    def block_card(self, block: dict[str, Any]):
        host = add_rounded_card(
            self.doc,
            title=block["title"],
            body=block["body"],
            width_pt=block.get("width_pt", 420),
            height_pt=block.get("height_pt", 120),
            radius_percent=block.get("radius_percent", 12),
            fill=self.resolve_color(block.get("fill", "card")),
            stroke=self.colors["line"],
            title_family=self.display_family,
            body_family=self.body_family,
            title_color=self.resolve_color(block.get("title_color", "title")),
            body_color=self.resolve_color(block.get("body_color", "body")),
        )
        self.page_paragraphs.append(host._p)
        self.first_on_page = False

    # -- A4 v2 blocks -----------------------------------------------------

    def block_title(self, block: dict[str, Any]):
        """Two-tone headline: each tone in its own paragraph, no gap."""
        default = "display" if self.kind in {"cover", "closing"} else "h1"
        style_key = block.get("style", default)
        if style_key not in TITLE_STYLES:
            raise ValueError(f"title.style must be one of {sorted(TITLE_STYLES)}")
        style = self.style(style_key)
        width = self.text_width(block, "full")
        gap = self.take_gap(block.get("space_before", 0))
        tones = [(block["text"], "title")]
        if block.get("second_tone"):
            tones.append((block["second_tone"], "title_second_tone"))
        total = 0.0
        for i, (text, role) in enumerate(tones):
            _, h = self.add_text_paragraph(
                text, style=style, color=self.resolve_color(role),
                before=gap if i == 0 else 0, width_px=width,
                keep_next=True,
            )
            total += h
        self.finish_block(total, block.get("space_after", TITLE_GAP_PX))
        self.title_bottom = self.y

    def _sequence_fills(self, count: int) -> list[str]:
        """#FFFFFF con borde → superficie → celeste → navy; con 5 o más,
        los intermedios repiten superficie / celeste (06_Primitivos.md P4b)."""
        if count == 1:
            return ["block"]
        middle = ["card", "data"]
        fills = ["page"]
        for i in range(count - 2):
            fills.append(middle[i % 2])
        fills.append("block")
        return fills

    def _surface_text(self, fill_role: str) -> dict[str, str]:
        """Text roles for each surface (03_Color.md, "Texto en tarjetas")."""
        if fill_role == "block":
            return {"number": "data", "title": "on_block", "body": "line", "divider": "on_block"}
        if fill_role == "data":
            return {"number": "title", "title": "title", "body": "title", "divider": "title"}
        return {"number": "title", "title": "title", "body": "secondary", "divider": "title"}

    @staticmethod
    def _require_whole_words(kind: str, items, style, inner: float, columns: int) -> None:
        """Una palabra que no entra entera en la columna no se resuelve
        comiendo el padding ni achicando la tipografía: la fila pasa a 2×2
        (P4 en 06_Primitivos.md). Se rechaza el plan con esa indicación."""
        for item in items:
            word = overflowing_word(item.get("title", ""), style, inner)
            if word:
                hint = ("usá columns: 2 (2×2)" if columns > 2
                        else "acortá el título")
                raise ValueError(
                    f"{kind}: '{word}' no entra entero en una columna de "
                    f"{inner:.0f} px con {columns} columnas; {hint}."
                )

    def block_cards(self, block: dict[str, Any]):
        """P4 · fila de tarjetas (2–4 columnas, mismo alto)."""
        items = block.get("items") or []
        if not items:
            raise ValueError("cards.items is empty")
        variant = block.get("variant", "parallel")
        columns = int(block.get("columns", min(4, len(items))))
        if not 1 <= columns <= 4:
            raise ValueError("cards.columns must be between 1 and 4")
        numbered = bool(block.get("numbered", False))

        g = self.geo
        gutter = g["gutter"]
        width = self.text_width(block, "full")
        col_w = (width - (columns - 1) * gutter) / columns
        pad = self.token_px("spacing", "a4-padding-tarjeta")
        radius = self.token_px("radius", "a4-bloque")
        inner = col_w - 2 * pad
        tt, body, num = self.style("titulo_tarjeta"), self.style("cuerpo"), self.style("numero")
        self._require_whole_words("cards", items, tt, inner, columns)

        if variant == "sequence":
            fills = self._sequence_fills(len(items))
        elif variant == "parallel":
            highlights = [bool(i.get("highlight")) for i in items]
            if sum(highlights) > 1:
                raise ValueError("cards: a parallel list has at most one highlight")
            fills = ["block" if h else "card" for h in highlights]
        else:
            raise ValueError("cards.variant must be parallel or sequence")

        title_h = max(len(wrap_lines(i["title"], tt, inner)) for i in items) * tt.line_px
        body_h = max(
            (len(wrap_lines(i.get("body", ""), body, inner)) * body.line_px)
            if i.get("body") else 0
            for i in items
        )
        title_gap = 8 if body_h else 0
        content_h = title_h + title_gap + body_h
        number_h = num.line_px + 24 if numbered else 0
        card_h = 2 * pad + number_h + content_h
        if numbered:
            # Regla del 60%: título + texto no superan el 60% del alto.
            card_h = max(card_h, content_h / 0.6)
        card_h = round(card_h)

        rows = (len(items) + columns - 1) // columns
        gap = self.take_gap(block.get("space_before", BLOCK_GAP_PX))
        canvas = Canvas(self.ids)
        for index, item in enumerate(items):
            row, col = divmod(index, columns)
            x = col * (col_w + gutter)
            y = gap + row * (card_h + CARD_ROW_GAP_PX)
            fill_role = fills[index]
            fill = self.resolve_color(fill_role)
            roles = self._surface_text(fill_role)
            stroke = self.resolve_color("line") if fill_role == "page" else None
            canvas.shape(x, y, col_w, card_h, fill=fill, stroke=stroke, radius_px=radius,
                         name="OSA tarjeta")
            pending = self.pending_fill(fill)
            if numbered:
                number = str(item.get("number", f"{index + 1:02d}"))
                canvas.text(x + pad, y + pad, inner, num.line_px + 2, [paragraph_xml(
                    [TextSpan(number, style=num, color=self.resolve_color(roles["number"]))],
                    line_px=num.line_px)])
            ty = y + card_h - pad - content_h
            canvas.text(x + pad, ty, inner, title_h + 2, [paragraph_xml(
                rich_spans(item["title"], style=tt, color=self.resolve_color(roles["title"]),
                           pending_fill=pending), line_px=tt.line_px)])
            if item.get("body"):
                canvas.text(x + pad, ty + title_h + title_gap, inner, body_h + 2, [paragraph_xml(
                    rich_spans(item["body"], style=body, color=self.resolve_color(roles["body"]),
                               pending_fill=pending, emphasis=self._medium(body)),
                    line_px=body.line_px)])
        height = rows * card_h + (rows - 1) * CARD_ROW_GAP_PX
        self.reserve(canvas, before=gap, height=height)
        self.finish_block(gap + height, block.get("space_after", AFTER_MODULE_GAP_PX))

    def block_process(self, block: dict[str, Any]):
        """P8 · proceso: pills de 24 sobre una línea de 2 px y una tarjeta
        por etapa con número, título, divisor, texto y pie "Entregable"."""
        items = block.get("items") or []
        if not 2 <= len(items) <= 4:
            raise ValueError("process.items must have between 2 and 4 stages")
        current = block.get("current")
        g = self.geo
        gutter = g["gutter"]
        width = g["content_w"]
        n = len(items)
        columns = int(block.get("columns", n))
        if columns not in {n, 2}:
            raise ValueError("process.columns must be the number of stages or 2 (2×2)")
        col_w = (width - (columns - 1) * gutter) / columns
        pad = PROCESS_PADDING_PX
        radius = self.token_px("radius", "a4-bloque")
        inner = col_w - 2 * pad
        tt, body, num = self.style("titulo_tarjeta"), self.style("cuerpo"), self.style("numero")
        label, value = self.style("label"), self.style("dato")
        self._require_whole_words("process", items, tt, inner, columns)
        deliverable_label = block.get("deliverable_label", "Entregable")

        title_h = max(len(wrap_lines(i["title"], tt, inner)) for i in items) * tt.line_px
        body_h = max(len(wrap_lines(i.get("body", ""), body, inner)) for i in items) * body.line_px
        value_h = max(len(wrap_lines(i.get("deliverable", ""), value, inner)) for i in items) * value.line_px
        has_footer = any(i.get("deliverable") for i in items)

        y_title = pad + num.line_px + 24
        y_div = y_title + title_h + 12
        y_body = y_div + 1 + 12
        y_foot = y_body + body_h + 16
        card_h = y_foot + ((label.line_px + 4 + value_h) if has_footer else -16) + pad
        card_h = round(card_h)

        gap = self.take_gap(block.get("space_before", BLOCK_GAP_PX))
        canvas = Canvas(self.ids)
        rows = (n + columns - 1) // columns
        # Entre filas de un 2×2: el aire de bloque (32), para que la pill de
        # la fila siguiente no quede pegada a las tarjetas de arriba.
        row_gap = 32
        row_h = PILL_HEIGHT_PX + 16 + card_h
        stops = [c for c in get_gradient_stops(self.config, "degradado-linea-proceso")]
        for row in range(rows):
            # En 2×2 cada fila lleva su tramo de línea; la secuencia se lee
            # por filas, como el texto.
            canvas.shape(0, gap + row * (row_h + row_gap) + PILL_HEIGHT_PX / 2 - 1,
                         width, 2, gradient=stops, name="OSA línea de proceso")
        fills = self._sequence_fills(n)
        for index, item in enumerate(items):
            row, col = divmod(index, columns)
            row_top = gap + row * (row_h + row_gap)
            x = col * (col_w + gutter)
            cards_top = row_top + PILL_HEIGHT_PX + 16
            self.draw_pill(canvas, x, row_top, item.get("stage", item["title"]),
                           filled=(current == index))
            fill_role = fills[index]
            fill = self.resolve_color(fill_role)
            roles = self._surface_text(fill_role)
            stroke = self.resolve_color("line") if fill_role == "page" else None
            y = cards_top
            canvas.shape(x, y, col_w, card_h, fill=fill, stroke=stroke, radius_px=radius,
                         name="OSA etapa")
            pending = self.pending_fill(fill)
            number = str(item.get("number", f"{index + 1:02d}"))
            canvas.text(x + pad, y + pad, inner, num.line_px + 2, [paragraph_xml(
                [TextSpan(number, style=num, color=self.resolve_color(roles["number"]))],
                line_px=num.line_px)])
            canvas.text(x + pad, y + y_title, inner, title_h + 2, [paragraph_xml(
                rich_spans(item["title"], style=tt, color=self.resolve_color(roles["title"]),
                           pending_fill=pending), line_px=tt.line_px)])
            canvas.shape(x + pad, y + y_div, inner, 1,
                         fill=self.resolve_color(roles["divider"]), alpha=0.3,
                         name="OSA divisor")
            if item.get("body"):
                canvas.text(x + pad, y + y_body, inner, body_h + 2, [paragraph_xml(
                    rich_spans(item["body"], style=body, color=self.resolve_color(roles["body"]),
                               pending_fill=pending, emphasis=self._medium(body)),
                    line_px=body.line_px)])
            if item.get("deliverable"):
                foot_color = "data" if fill_role == "block" else "title"
                canvas.text(x + pad, y + y_foot, inner, label.line_px + 4 + value_h + 2, [
                    paragraph_xml([TextSpan(deliverable_label, style=label,
                                            color=self.resolve_color(foot_color))],
                                  line_px=label.line_px, after_px=4),
                    paragraph_xml(rich_spans(item["deliverable"], style=value,
                                             color=self.resolve_color(roles["body"]),
                                             pending_fill=pending),
                                  line_px=value.line_px),
                ])
        height = rows * row_h + (rows - 1) * row_gap
        self.reserve(canvas, before=gap, height=height)
        self.finish_block(gap + height, block.get("space_after", AFTER_MODULE_GAP_PX))

    def block_figures(self, block: dict[str, Any]):
        """P6 · cifras con descriptor; una destacada opcional en bloque navy."""
        items = block.get("items") or []
        if not 1 <= len(items) <= 4:
            raise ValueError("figures.items must have between 1 and 4 figures")
        if sum(bool(i.get("highlight")) for i in items) > 1:
            raise ValueError("figures: at most one highlighted figure")
        g = self.geo
        gutter = g["gutter"]
        width = self.text_width(block, "full")
        n = len(items)
        col_w = (width - (n - 1) * gutter) / n
        pad = self.token_px("spacing", "a4-padding-tarjeta")
        radius = self.token_px("radius", "a4-bloque")
        any_highlight = any(i.get("highlight") for i in items)
        inner = col_w - (2 * pad if any_highlight else 0)
        cifra, body = self.style("cifra"), self.style("cuerpo")
        if n > 1 or any(text_width_px(str(i["value"]), cifra) > inner for i in items):
            # Más de una cifra en fila es una serie (cifra 80, serie 48).
            cifra = cifra.with_size(SERIES_FIGURE_PX)
        desc_h = max(len(wrap_lines(i.get("label", ""), body, inner)) for i in items) * body.line_px
        content_h = cifra.line_px + 16 + desc_h
        box_h = round(content_h + (2 * pad if any_highlight else 0))

        gap = self.take_gap(block.get("space_before", BLOCK_GAP_PX))
        canvas = Canvas(self.ids)
        for index, item in enumerate(items):
            x = index * (col_w + gutter)
            highlight = bool(item.get("highlight"))
            offset = pad if any_highlight else 0
            if highlight:
                fill = self.resolve_color("block")
                canvas.shape(x, gap, col_w, box_h, fill=fill, radius_px=radius,
                             name="OSA cifra destacada")
                value_color, desc_color = "data", "on_block"
            else:
                fill = self.page_background
                value_color, desc_color = "title", "body"
            pending = self.pending_fill(fill)
            canvas.text(x + offset, gap + offset, inner, cifra.line_px + 4, [paragraph_xml(
                rich_spans(str(item["value"]), style=cifra, color=self.resolve_color(value_color),
                           pending_fill=pending), line_px=cifra.line_px)])
            if item.get("label"):
                canvas.text(x + offset, gap + offset + cifra.line_px + 16, inner, desc_h + 2, [
                    paragraph_xml(rich_spans(item["label"], style=body,
                                             color=self.resolve_color(desc_color),
                                             pending_fill=pending, emphasis=self._medium(body)),
                                  line_px=body.line_px)])
        self.reserve(canvas, before=gap, height=box_h)
        self.finish_block(gap + box_h, block.get("space_after", AFTER_MODULE_GAP_PX))

    def block_contacts(self, block: dict[str, Any]):
        """Contactos del cierre: hasta 2 en fila, con chips; web una vez."""
        items = block.get("items") or []
        if len(items) > 2:
            raise ValueError("contacts: at most 2 contacts")
        g = self.geo
        tt, body = self.style("titulo_tarjeta"), self.style("cuerpo")
        col_w = self.span(6)
        text_x = CHIP_PX + 12
        gap = self.take_gap(block.get("space_before", BLOCK_GAP_PX))
        canvas = Canvas(self.ids)
        part = self.doc.part
        page = self.page_background

        def chip_row(x: float, y: float, chip: str, text: str):
            canvas.image(part, get_asset_path(self.config, f"chips.{chip}"),
                         x, y + (CONTACT_ROW_PX - CHIP_PX) / 2, CHIP_PX, CHIP_PX,
                         name="OSA chip")
            canvas.text(x + text_x, y + (CONTACT_ROW_PX - body.line_px) / 2,
                        col_w - text_x, body.line_px + 2, [paragraph_xml(
                            rich_spans(text, style=body, color=self.resolve_color("body"),
                                       pending_fill=self.pending_fill(page)),
                            line_px=body.line_px)])

        height = 0.0
        for index, item in enumerate(items):
            x = index * (col_w + g["gutter"])
            y = gap
            if item.get("name"):
                canvas.text(x, y, col_w, tt.line_px + 2, [paragraph_xml(
                    rich_spans(item["name"], style=tt, color=self.resolve_color("title"),
                               pending_fill=self.pending_fill(page)), line_px=tt.line_px)])
                y += tt.line_px
            if item.get("role"):
                canvas.text(x, y, col_w, body.line_px + 2, [paragraph_xml(
                    rich_spans(item["role"], style=body, color=self.resolve_color("secondary"),
                               pending_fill=self.pending_fill(page)), line_px=body.line_px)])
                y += body.line_px
            if item.get("name") or item.get("role"):
                y += 8
            for key, chip in (("email", "mail"), ("phone", "telefono")):
                if item.get(key):
                    chip_row(x, y, chip, item[key])
                    y += CONTACT_ROW_PX
            height = max(height, y - gap)
        if block.get("web"):
            chip_row(0, gap + height, "web", block["web"])
            height += CONTACT_ROW_PX
        self.reserve(canvas, before=gap, height=max(height, 1))
        self.finish_block(gap + height, block.get("space_after", AFTER_MODULE_GAP_PX))
        self.text_right = max(self.text_right, (col_w if len(items) < 2 else g["content_w"]))

    def block_prepared_for(self, block: dict[str, Any]):
        """Portada: "Preparado para" + cliente (18) y fecha (14), anclados al
        margen inferior. Va como cuadro de texto fijo a la página."""
        tt, body = self.style("titulo_tarjeta"), self.style("cuerpo")
        g = self.geo
        page = self.page_background
        paragraphs = [paragraph_xml(
            rich_spans(block["text"], style=tt, color=self.resolve_color("title"),
                       pending_fill=self.pending_fill(page)), line_px=tt.line_px)]
        height = tt.line_px
        if block.get("date"):
            paragraphs.append(paragraph_xml(
                rich_spans(block["date"], style=body, color=self.resolve_color("secondary"),
                           pending_fill=self.pending_fill(page)),
                line_px=body.line_px, before_px=4))
            height += 4 + body.line_px
        top = g["page_h"] - g["bottom"] - height
        self.page_canvas.text(g["left"], top, g["content_w"], height + 2, paragraphs,
                              name="OSA preparado para")
        self.bottom_group_top = top

    # ------------------------------------------------------------------
    # Crystal (18_Cristales.md)
    # ------------------------------------------------------------------

    def place_crystal(self, spec: dict[str, Any] | str):
        if isinstance(spec, str):
            spec = {"asset": spec}
        ref = spec["asset"]
        if not str(ref).startswith("cristales."):
            raise ValueError("crystal.asset must be a cristales.* asset")
        path = get_asset_path(self.config, ref)
        if not path.exists():
            raise FileNotFoundError(f"Crystal not found: {path}")
        image = Image.from_file(str(path))
        file_w, file_h = float(image.px_width), float(image.px_height)
        g = self.geo
        bleed = spec.get("bleed", "left" if self.kind == "cover" else "right")

        if self.kind == "cover":
            zone_top = self.y + CRYSTAL_AIR_PX
            zone_bottom = self.bottom_group_top - CRYSTAL_AIR_PX
            zone_h = max(1.0, zone_bottom - zone_top)
            scale = min(1.0, zone_h / file_h, (g["page_w"] * 2 / 3) / file_w)
        else:
            zone_top = (self.title_bottom or self.y) + CLOSING_CRYSTAL_AIR_PX
            zone_bottom = g["page_h"] - g["bottom"]
            zone_h = max(1.0, zone_bottom - zone_top)
            # Regla 4: entre 1/3 y 1/2 de la pieza; en el cierre, al mínimo
            # (1/3 del alto) para dejar el texto como protagonista.
            scale = min(1.0, zone_h / file_h, (g["page_h"] / 3) / file_h)

        if "width_px" in spec:
            scale = float(spec["width_px"]) / file_w
        if scale > 1.0:
            # Regla 11: nunca más grande que su archivo.
            self.warnings.append(f"crystal {ref} capped at its file size")
            scale = 1.0
        w, h = file_w * scale, file_h * scale

        if bleed == "left":
            x = -0.1 * w
        elif bleed == "right":
            x = g["page_w"] - 0.75 * w
            x_min = g["left"] + self.text_right + CLOSING_CRYSTAL_AIR_PX
            if x < x_min:
                x = x_min
        else:
            x = g["left"]
        x = float(spec.get("x_px", x))
        if self.kind == "cover":
            y = zone_top + (zone_h - h) / 2
        else:
            y = zone_top
        y = float(spec.get("y_px", y))
        self.page_canvas.image(self.doc.part, path, x, y, w, h,
                               flip_h=bool(spec.get("flip", False)), name="OSA cristal")

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build_page(self, index: int, page: dict[str, Any], total: int):
        kind = page.get("kind", "free")
        if kind not in PAGE_KINDS:
            raise ValueError(f"Unsupported page kind: {kind} ({', '.join(sorted(PAGE_KINDS))})")
        self.kind = kind
        section = self.create_page_section(index)
        self.apply_background(section, page.get("background"))
        self.geo = self.page_geometry(section)

        if kind == "cover":
            sello = self.token_px("sello", "sello-a4-portada")
            top = self.token_px("spacing", "a4-margen") + sello + COVER_TITLE_GAP_PX
        elif kind in {"content", "closing"}:
            top = CONTENT_TOP_PX
        else:
            top = self.geo["top"]
        if kind != "free":
            section.top_margin = Emu(round(top * 9525))
            section.header_distance = Emu(0)
            self.geo = self.page_geometry(section)

        self.y = self.geo["top"]
        self.first_on_page = True
        self.pending_after = 0.0
        self.page_paragraphs = []
        self.page_canvas = Canvas(self.ids, rel_h="page", rel_v="page")
        self.title_bottom = None
        self.text_right = 0.0
        self.bottom_group_top = self.geo["page_h"] - self.geo["bottom"]

        if kind == "cover":
            sello = self.token_px("sello", "sello-a4-portada")
            margin = self.token_px("spacing", "a4-margen")
            self.page_canvas.image(self.doc.part, self._sello_path(), self.geo["left"],
                                   margin, sello, sello, name="OSA sello")
        if kind in {"content", "closing"}:
            self.add_internal_header(section, page.get("section"))
        else:
            self._tight_paragraph(section.header.paragraphs[0]._p)
        if kind == "content":
            self.add_page_number(section, index + 1, total)
        else:
            self._tight_paragraph(section.footer.paragraphs[0]._p)

        blocks = page.get("blocks", []) or []
        deferred = [b for b in blocks if isinstance(b, dict) and b.get("type") == "prepared_for"]
        for block in blocks:
            if block in deferred:
                continue
            self.add_block(block)
        for block in deferred:
            self.add_block(block)
        if kind == "closing" and self.text_right == 0.0:
            self.text_right = self.span(6)

        if page.get("crystal"):
            self.place_crystal(page["crystal"])
        if kind in {"cover", "closing"} and page.get("eje_line", True):
            self.add_eje_line(self.page_canvas)

        if self.page_canvas.items:
            if not self.page_paragraphs:
                host = append_paragraph_xml(
                    self.doc,
                    paragraph_xml([], line_px=1),
                )
                self.page_paragraphs.append(host)
            append_canvas_to_paragraph(self.page_paragraphs[0], self.page_canvas)

    def _tighten_section_breaks(self):
        body = self.doc.element.body
        for p in body.iterchildren(qn("w:p")):
            ppr = p.find(qn("w:pPr"))
            if ppr is not None and ppr.find(qn("w:sectPr")) is not None and not p.findall(qn("w:r")):
                self._tight_paragraph(p)

    def build(self):
        pages = self.plan.get("pages", [])

        if not isinstance(pages, list) or not pages:
            raise ValueError("document-plan.yml has no pages")

        for page in pages:
            if not isinstance(page, dict):
                raise ValueError("Each document page must be a mapping")

        set_document_defaults(self.doc, self.config, self.style("cuerpo"))

        for index, page in enumerate(pages):
            self.build_page(index, page, len(pages))

        self._tighten_section_breaks()

        if self.embed_fonts and not getattr(self, "_fonts_embedded", False):
            embed_fonts(self.doc, self.config)
            self._fonts_embedded = True

        return self.doc

    def save(self, output: Path):
        output.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(output)
        return output


if __name__ == "__main__":
    project = Path.cwd()
    config = project / "design-system" / "osa-config.yml"

    plan = (
        project
        / "docs"
        / "osa-docs"
        / "_plan-example"
        / "document-plan.yml"
    )

    output = (
        project
        / "docs"
        / "osa-docs"
        / "_plan-example"
        / "plan-example.docx"
    )

    builder = OsaPlanBuilder(project, plan, config)
    builder.build()
    builder.save(output)

    print(output)
