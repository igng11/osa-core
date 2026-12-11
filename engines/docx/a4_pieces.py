"""Piezas A4 del engine DOCX: tabla, índice, divisor, botón, gráficos G y
diagramas D (14_Documentos_A4.md, 07_Datos.md, 08_Modulos.md,
09_Iconos_y_diagramas.md).

Todo se dibuja con las formas DrawingML de ``components.Canvas`` (o una
tabla de Word, en el caso de la tabla) y con la escala A4 de tokens.json.
Este módulo no conoce valores de marca: los colores llegan por rol o por
nombre de token y las medidas publicadas como token se leen de tokens.json.
Las medidas que el paquete escribe solo en prosa están comentadas con su
fuente.
"""

from __future__ import annotations

import math
from typing import Any
from xml.sax.saxutils import escape

from components import (
    PENDING_DATA,
    Canvas,
    TextSpan,
    _NS_DECLS,
    add_reserved_block,
    append_paragraph_xml,
    paragraph_xml,
    rich_spans,
    run_props_xml,
    twips,
)
from engine import box_width_px, px_to_pt, text_width_px, wrap_lines

# --------------------------------------------------------------------------
# Medidas de composición escritas en prosa (sin token)
# --------------------------------------------------------------------------

# Índice (14_Documentos_A4.md): filas de 56, número en bloque de 32.
INDEX_ROW_PX = 56
INDEX_NUMBER_BOX_PX = 32
INDEX_NUMBER_GAP_PX = 16
# Tabla (14_Documentos_A4.md): padding vertical de celda 10; encabezado con
# 8 debajo y separación entre columnas igual al gutter (muestra del informe).
TABLE_CELL_PAD_Y_PX = 10
TABLE_HEAD_PAD_BOTTOM_PX = 8
# Botón (14_Documentos_A4.md, cierre: "botón de tamaño normal (alto 44)");
# padding lateral y aire antes de la muestra del informe.
BUTTON_H_PX = 44
BUTTON_PAD_X_PX = 24
BUTTON_BEFORE_PX = 24
# Gráficos (07_Datos.md a escala A4 0,5).
CHART_TITLE_GAP_PX = 16          # título en label suelto → gráfico
CHART_VALUE_PX = 16              # "en gráficos 16" (cifra Light)
G2_BAR_SHARE = 0.56              # la barra ocupa el 56% de su columna
G2_PLOT_PX = 150                 # alto de la barra más alta (muestra del informe)
G2_VALUE_GAP_PX = 8              # cifra → barra (muestra)
G2_LABEL_GAP_PX = 8              # eje → rótulos (muestra)
G3_BAR_PX = 32                   # 64 × 0,5
G3_GAP_PX = 8                    # 16 × 0,5
G3_VALUE_GAP_PX = 12             # 24 × 0,5
G1_PLOT_PX = 160
G1_NODE_PX = 6                   # Ø12 × 0,5
G1_DASH_PX = 3                   # proyección punteada (6/6 en slide × 0,5)
G4_CUT_PX = 2                    # corte de 4 px × 0,5
G5_DIAMETER_PX = 188             # Ø376 × 0,5
G5_RING_PX = 28                  # anillo de 56 × 0,5
G7_PILL_GAP_PX = 16
G8_SWATCH_PX = 8                 # muestra 16×16 × 0,5, radio 8 × 0,5
EXPLANATION_GAP_PX = 12
# Diagramas: kit de 09 en el lienzo base de 1200, escalado al ancho útil
# ("A4 ≈×0,57", redondeado a entero).
KIT_BASE = {
    "panel_radius": 20, "panel_pad": 32, "entity_radius": 14, "node": 48,
    "chip_h": 42, "stroke": 2, "terminal": 8, "dash": 4, "col_gap": 24,
}
DIAGRAM_MAX = {"D1": 6, "D2": 5, "D3": (4, 3), "D4": 5, "D5": 8, "D6": (8, 12)}
CHART_MAX = {"G1": 12, "G2": 8, "G3": 6, "G4": 5, "G5": 5, "G7": 5}
NODE_STATES = {"done", "current", "pending", "result"}


def fmt_number(value: Any) -> str:
    """Cifra con coma decimal y punto de miles (01_Sistema.md)."""
    if isinstance(value, str):
        return value
    number = float(value)
    if number.is_integer():
        return f"{int(number):,}".replace(",", ".")
    text = f"{number:,.2f}".rstrip("0").rstrip(".")
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def as_number(value: Any, where: str) -> float:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    text = str(value).strip()
    if PENDING_DATA in text:
        raise ValueError(
            f"{where}: un gráfico no se dibuja con [dato]; sin la cifra confirmada "
            "el dato va en texto (14_Documentos_A4.md)"
        )
    try:
        return float(text.replace(".", "").replace(",", "."))
    except ValueError as exc:
        raise ValueError(f"{where}: '{value}' no es una cifra") from exc


class A4PiecesMixin:
    """Bloques y páginas nuevas de OsaPlanBuilder."""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def c(self, role: str) -> str:
        return self.resolve_color(role)

    def put_text(
        self,
        canvas: Canvas,
        x: float,
        y: float,
        w: float,
        text: str,
        style,
        color: str,
        *,
        align: str = "left",
        background: str | None = None,
        nowrap: bool = False,
        name: str = "OSA texto",
    ) -> float:
        """Text box at (x, y); returns its measured height. ``nowrap`` grows
        the box (on the side opposite to the alignment) instead of wrapping."""
        text = str(text)
        if nowrap:
            need = text_width_px(text, style) + 4
            if need > w:
                if align == "center":
                    x -= (need - w) / 2
                elif align == "right":
                    x -= need - w
                w = need
            lines = 1
        else:
            lines = len(wrap_lines(text.replace("**", ""), style, w))
        height = lines * style.line_px
        spans = rich_spans(text, style=style, color=self.c(color),
                           pending_fill=self.pending_fill(background or self.page_background),
                           emphasis=self._medium(style) if style.weight == 400 else None)
        canvas.text(x, y, w, height + 2, [paragraph_xml(spans, line_px=style.line_px, align=align)],
                    name=name)
        return height

    def text_h(self, text: str, style, w: float) -> float:
        return len(wrap_lines(str(text).replace("**", ""), style, w)) * style.line_px

    def kit(self) -> dict[str, float]:
        """Medidas del kit de diagramas escaladas al ancho útil (09)."""
        s = self.geo["content_w"] / 1200
        return {k: max(1, round(v * s)) for k, v in KIT_BASE.items()}

    def _flow_canvas(self, block: dict[str, Any], height: float, canvas_fn, *,
                     default_before: float = 32, default_after: float = 48,
                     center: bool = False):
        """Reserve ``height`` in the flow and draw with ``canvas_fn(canvas, top)``.
        ``center``: centered in the free height below (diagramas, 09)."""
        gap = self.take_gap(block.get("space_before", default_before))
        offset = 0.0
        if center:
            free = self.geo["page_h"] - self.geo["bottom"] - (self.y + gap)
            offset = max(0.0, (free - height) / 2)
        canvas = Canvas(self.ids)
        canvas_fn(canvas, gap + offset)
        self.reserve(canvas, before=gap + offset, height=height)
        self.finish_block(gap + offset + height, block.get("space_after", default_after))

    # ------------------------------------------------------------------
    # Reglas de documento
    # ------------------------------------------------------------------

    def check_document_rules(self, pages: list[dict[str, Any]]) -> None:
        total = len(pages)
        kinds = [p.get("kind", "free") for p in pages]
        has_index = any(
            isinstance(b, dict) and b.get("type") == "index"
            for p in pages for b in (p.get("blocks") or [])
        )
        if "divider" in kinds and total < 12:
            self.note(
                f"divisor en un documento de {total} páginas: el divisor va solo "
                "en documentos de 12 páginas o más (14_Documentos_A4.md)"
            )
        fmt = str((self.plan.get("document") or {}).get("format", "")).lower()
        if fmt == "propuesta":
            if has_index and total <= 6:
                self.note("propuesta de 6 páginas o menos: va sin índice (14_Documentos_A4.md)")
            if kinds and (kinds[0] != "cover" or kinds[-1] != "closing"):
                self.note("propuesta: portada → contenido → cierre (14_Documentos_A4.md)")

    # ------------------------------------------------------------------
    # Divisor (página)
    # ------------------------------------------------------------------

    def build_divider(self, page: dict[str, Any]) -> None:
        """Número en Display 72 navy y, a 32, el nombre de la sección en H1;
        el grupo va centrado en la zona útil, sin bloque."""
        display, h1 = self.style("display"), self.style("h1")
        g = self.geo
        number = str(page.get("number", "")).strip()
        title = str(page.get("title") or page.get("section") or "").strip()
        if not number or not title:
            raise ValueError("divider pages need number and title")
        width = self.span(6)
        title_h = self.text_h(title, h1, width)
        group_h = display.line_px + 32 + title_h
        zone_top, zone_bottom = self.content_top, g["page_h"] - g["bottom"]
        center = (zone_top + zone_bottom) / 2
        top = center - group_h / 2
        navy = "title"
        self.put_text(self.page_canvas, g["left"], top, width, number, display, navy, nowrap=True,
                      name="OSA divisor número")
        self.put_text(self.page_canvas, g["left"], top + display.line_px + 32, width, title,
                      h1, navy, name="OSA divisor título")
        self.divider_center = center
        self.text_right = max(text_width_px(number, display),
                              max(text_width_px(l, h1) for l in wrap_lines(title, h1, width)))
        self.y = top + group_h

    # ------------------------------------------------------------------
    # Índice
    # ------------------------------------------------------------------

    def block_index(self, block: dict[str, Any]):
        """Filas de 56 separadas por 1 px línea; número en label 12 dentro de
        un bloque de 32 (radio 4, blanco con borde: no es una secuencia) y
        número de página a la derecha en dato 12."""
        items = block.get("items") or []
        if not items:
            raise ValueError("index.items is empty")
        pages = self.plan.get("pages") or []
        num, tt, dato = self.style("numero"), self.style("titulo_tarjeta"), self.style("dato")
        width = self.geo["content_w"]
        radius = self.token_px("radius", "a4-interno")
        height = len(items) * INDEX_ROW_PX

        def draw(canvas: Canvas, top: float):
            for i, item in enumerate(items):
                title = str(item["title"])
                page = item.get("page")
                if page is None:
                    page = next((n + 1 for n, p in enumerate(pages)
                                 if str(p.get("section", "")).strip().lower() == title.lower()),
                                PENDING_DATA)
                y = top + i * INDEX_ROW_PX
                if i:
                    canvas.rect(0, y, width, 1, self.c("line"), name="OSA índice separador")
                by = y + (INDEX_ROW_PX - INDEX_NUMBER_BOX_PX) / 2
                canvas.shape(0, by, INDEX_NUMBER_BOX_PX, INDEX_NUMBER_BOX_PX,
                             fill=self.c("page"), stroke=self.c("line"), radius_px=radius,
                             paragraphs=[paragraph_xml(
                                 [TextSpan(str(item.get("number", f"{i + 1:02d}")), style=num,
                                           color=self.c("title"))],
                                 line_px=num.line_px, align="center")],
                             v_anchor="ctr", name="OSA índice número")
                tx = INDEX_NUMBER_BOX_PX + INDEX_NUMBER_GAP_PX
                page_w = 48
                self.put_text(canvas, tx, y + (INDEX_ROW_PX - tt.line_px) / 2,
                              width - tx - page_w - INDEX_NUMBER_GAP_PX, title, tt, "title",
                              nowrap=True)
                self.put_text(canvas, width - page_w, y + (INDEX_ROW_PX - dato.line_px) / 2,
                              page_w, str(page), dato, "title", align="right", nowrap=True)

        self._flow_canvas(block, height, draw)

    # ------------------------------------------------------------------
    # Pasos (lista en filas con número, como "Próximos pasos" del informe)
    # ------------------------------------------------------------------

    def block_steps(self, block: dict[str, Any]):
        """Filas con el número en el bloque de 32 del índice, título de
        tarjeta 18 y detalle en cuerpo secundario; separadores de 1 px línea
        y padding vertical 14 (muestra del informe, página de propuesta).
        Un solo tono: no es una secuencia de color."""
        items = block.get("items") or []
        if not items:
            raise ValueError("steps.items is empty")
        num, tt, body = self.style("numero"), self.style("titulo_tarjeta"), self.style("cuerpo")
        width = self.text_width(block, "text")
        radius = self.token_px("radius", "a4-interno")
        tx = INDEX_NUMBER_BOX_PX + INDEX_NUMBER_GAP_PX
        tw = width - tx
        pad = 14
        rows = []
        for item in items:
            h = 4 + self.text_h(item["title"], tt, tw)
            if item.get("text"):
                h += 4 + self.text_h(item["text"], body, tw)
            rows.append(max(INDEX_NUMBER_BOX_PX, h) + 2 * pad)
        height = sum(rows)

        def draw(canvas: Canvas, top: float):
            y = top
            for i, (item, h) in enumerate(zip(items, rows)):
                if i:
                    canvas.rect(0, y, width, 1, self.c("line"), name="OSA separador")
                canvas.shape(0, y + pad, INDEX_NUMBER_BOX_PX, INDEX_NUMBER_BOX_PX,
                             fill=self.c("page"), stroke=self.c("line"), radius_px=radius,
                             paragraphs=[paragraph_xml(
                                 [TextSpan(str(item.get("number", f"{i + 1:02d}")), style=num,
                                           color=self.c("title"))],
                                 line_px=num.line_px, align="center")],
                             v_anchor="ctr", name="OSA paso número")
                ty = y + pad + 4
                ty += self.put_text(canvas, tx, ty, tw, item["title"], tt, "title")
                if item.get("text"):
                    self.put_text(canvas, tx, ty + 4, tw, item["text"], body, "secondary")
                y += h

        self._flow_canvas(block, height, draw, default_before=8)

    # ------------------------------------------------------------------
    # Tabla (variante A4 de G6)
    # ------------------------------------------------------------------

    def block_table(self, block: dict[str, Any]):
        """A 12 columnas en límites de grilla; encabezado en label 10 navy,
        celdas en cuerpo 14 con padding vertical 10, separadores de 1 px
        línea debajo del encabezado y de cada fila. Sin rellenos."""
        header = [str(h) for h in (block.get("header") or [])]
        rows = block.get("rows") or []
        spans = [int(c) for c in (block.get("columns") or [])]
        if not header or not rows:
            raise ValueError("table needs header and rows")
        if not spans:
            raise ValueError("table.columns: spans de grilla por columna (p. ej. [3, 5, 4])")
        total_cols = int(block.get("width", 12)) if block.get("width") != "full" else 12
        if sum(spans) != total_cols or any(s < 1 for s in spans):
            raise ValueError(f"table.columns must add up to {total_cols} grid columns")
        if len(header) != len(spans) or any(len(r) != len(spans) for r in rows):
            raise ValueError("table: header, rows and columns must have the same length")
        if len(spans) > 6 or len(rows) > 8:
            raise ValueError("table: hasta 6 columnas y 8 filas (G6, 07_Datos.md)")
        g = self.geo
        label, body = self.style("label"), self.style("cuerpo")
        gutter = g["gutter"]
        widths = [self.span(s) + (gutter if i < len(spans) - 1 else 0) for i, s in enumerate(spans)]
        inner = [w - (gutter if i < len(spans) - 1 else 0) for i, w in enumerate(widths)]
        line = self.c("line")
        border = f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{line.lstrip("#")}"/>'

        def cell(text: str, i: int, style, color: str, top: float, bottom: float, head: bool):
            spans_ = rich_spans(text, style=style, color=self.c(color),
                                pending_fill=self.pending_fill(self.page_background),
                                emphasis=self._medium(style) if not head else None)
            right = twips(px_to_pt(widths[i] - inner[i]))
            return (
                f"<w:tc><w:tcPr><w:tcW w:w=\"{twips(px_to_pt(widths[i]))}\" w:type=\"dxa\"/>"
                f"<w:tcBorders>{border}</w:tcBorders>"
                f"<w:tcMar><w:top w:w=\"{twips(px_to_pt(top))}\" w:type=\"dxa\"/>"
                f"<w:left w:w=\"0\" w:type=\"dxa\"/>"
                f"<w:bottom w:w=\"{twips(px_to_pt(bottom))}\" w:type=\"dxa\"/>"
                f"<w:right w:w=\"{right}\" w:type=\"dxa\"/></w:tcMar>"
                f"<w:vAlign w:val=\"{'bottom' if head else 'top'}\"/></w:tcPr>"
                + paragraph_xml(spans_, line_px=style.line_px).replace(f"<w:p {_NS_DECLS}>", "<w:p>")
                + "</w:tc>"
            )

        head_row = (
            "<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>"
            + "".join(cell(h, i, label, "title", 0, TABLE_HEAD_PAD_BOTTOM_PX, True)
                      for i, h in enumerate(header))
            + "</w:tr>"
        )
        body_rows = "".join(
            "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
            + "".join(cell(str(v), i, body, "body", TABLE_CELL_PAD_Y_PX, TABLE_CELL_PAD_Y_PX, False)
                      for i, v in enumerate(r))
            + "</w:tr>"
            for r in rows
        )
        none = "".join(f'<w:{s} w:val="nil"/>' for s in ("top", "left", "bottom", "right",
                                                         "insideH", "insideV"))
        grid = "".join(f'<w:gridCol w:w="{twips(px_to_pt(w))}"/>' for w in widths)
        total_w = twips(px_to_pt(sum(widths)))
        tbl = (
            f"<w:tbl {_NS_DECLS}><w:tblPr><w:tblW w:w=\"{total_w}\" w:type=\"dxa\"/>"
            f"<w:tblInd w:w=\"0\" w:type=\"dxa\"/><w:tblBorders>{none}</w:tblBorders>"
            f"<w:tblLayout w:type=\"fixed\"/>"
            f"<w:tblCellMar><w:left w:w=\"0\" w:type=\"dxa\"/><w:right w:w=\"0\" w:type=\"dxa\"/></w:tblCellMar>"
            f"<w:tblLook w:val=\"0000\" w:firstRow=\"0\" w:lastRow=\"0\" w:firstColumn=\"0\" "
            f"w:lastColumn=\"0\" w:noHBand=\"1\" w:noVBand=\"1\"/></w:tblPr>"
            f"<w:tblGrid>{grid}</w:tblGrid>{head_row}{body_rows}</w:tbl>"
        )
        gap = self.take_gap(block.get("space_before", 16))
        if gap > 0:
            self.reserve(Canvas(self.ids), before=0, height=gap)
        from docx.oxml import parse_xml

        anchor = self.doc.add_paragraph()
        anchor._p.getparent().replace(anchor._p, parse_xml(tbl))
        height = label.line_px + TABLE_HEAD_PAD_BOTTOM_PX + 1
        for r in rows:
            lines = max(len(wrap_lines(str(v).replace("**", ""), body, inner[i])) for i, v in enumerate(r))
            height += 2 * TABLE_CELL_PAD_Y_PX + lines * body.line_px + 1
        self.finish_block(gap + height, block.get("space_after", 48))

    # ------------------------------------------------------------------
    # Botón (CTA)
    # ------------------------------------------------------------------

    def block_button(self, block: dict[str, Any]):
        """Botón navy de alto 44, pill, texto blanco en cuerpo 14. Es el
        navy de la página (CTA)."""
        text = str(block["text"])
        body = self.style("cuerpo")
        width = text_width_px(text, body) + 2 * BUTTON_PAD_X_PX
        url = block.get("url")
        if url is None:
            url = ((self.config.get("email") or {}).get("defaults") or {}).get("cta", {}).get("url")
        rpr = run_props_xml(body, self.c("on_block"))
        run = f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
        if url:
            from docx.opc.constants import RELATIONSHIP_TYPE as RT

            r_id = self.doc.part.relate_to(str(url), RT.HYPERLINK, is_external=True)
            run = f'<w:hyperlink r:id="{r_id}" w:history="1">{run}</w:hyperlink>'
        para = (
            f"<w:p {_NS_DECLS}><w:pPr><w:spacing w:before=\"0\" w:after=\"0\" "
            f"w:line=\"{twips(px_to_pt(body.line_px))}\" w:lineRule=\"exact\"/>"
            f"<w:jc w:val=\"center\"/>{rpr}</w:pPr>{run}</w:p>"
        )
        self.count_navy("botón")

        def draw(canvas: Canvas, top: float):
            canvas.shape(0, top, width, BUTTON_H_PX, fill=self.c("block"),
                         radius_px=BUTTON_H_PX / 2, paragraphs=[para], v_anchor="ctr",
                         name="OSA botón")

        self._flow_canvas(block, BUTTON_H_PX, draw, default_before=BUTTON_BEFORE_PX,
                          default_after=32)
        self.text_right = max(self.text_right, width)

    # ------------------------------------------------------------------
    # Gráficos G1–G8 (07_Datos.md)
    # ------------------------------------------------------------------

    def block_chart(self, block: dict[str, Any]):
        kind = str(block.get("kind", "")).upper()
        handler = getattr(self, f"_chart_{kind.lower()}", None)
        if kind == "G6":
            raise ValueError("chart G6: en A4 la tabla es el bloque table (variante del informe)")
        if kind == "G8":
            raise ValueError("chart G8: la leyenda la ponen G1 y G4 cuando hay 2 o más series")
        if handler is None:
            raise ValueError("chart.kind must be G1, G2, G3, G4, G5 or G7")
        if not block.get("title"):
            raise ValueError("chart.title: el título en label suelto, con la unidad una vez")
        g = self.geo
        explanation = block.get("explanation")
        default_cols = 7 if explanation else 12
        cols = block.get("width", default_cols)
        cols = 12 if cols == "full" else int(cols)
        chart_w = self.span(cols)
        label, dato = self.style("label"), self.style("dato")
        # Cabecera: título (label suelto, a la izquierda) y, a la derecha, la
        # marca de ejemplo ("Datos ilustrativos") en texto secundario.
        head_h = label.line_px
        if block.get("note"):
            head_h = max(head_h, dato.line_px)
        body_h, drawer = handler(block, chart_w)
        chart_h = head_h + CHART_TITLE_GAP_PX + body_h
        exp_w = g["content_w"] - chart_w - g["gutter"]
        exp_h = 0.0
        if explanation:
            if exp_w < self.span(3):
                raise ValueError("chart.explanation needs width ≤ 9 columns for the chart")
            h3, body = self.style("h3"), self.style("cuerpo")
            exp_h = self.text_h(explanation.get("title", ""), h3, exp_w) if explanation.get("title") else 0
            if explanation.get("text"):
                exp_h += (12 if exp_h else 0) + self.text_h(explanation["text"], body, exp_w)
        total = max(chart_h, exp_h)
        side = (explanation or {}).get("side", "left")
        chart_x = (exp_w + g["gutter"]) if (explanation and side == "left") else 0.0
        exp_x = 0.0 if side == "left" else chart_w + g["gutter"]

        def draw(canvas: Canvas, top: float):
            ctop = top + total - chart_h
            self.put_text(canvas, chart_x, ctop, chart_w, block["title"], label, "title",
                          nowrap=True, name="OSA gráfico título")
            if block.get("note"):
                self.put_text(canvas, chart_x, ctop, chart_w, block["note"], dato, "secondary",
                              align="right", nowrap=True, name="OSA ilustrativo")
            drawer(canvas, chart_x, ctop + head_h + CHART_TITLE_GAP_PX)
            if explanation:
                y = top + total - exp_h  # alineada abajo con el gráfico (muestra)
                if explanation.get("title"):
                    y += self.put_text(canvas, exp_x, y, exp_w, explanation["title"],
                                       self.style("h3"), "title") + 12
                if explanation.get("text"):
                    self.put_text(canvas, exp_x, y, exp_w, explanation["text"],
                                  self.style("cuerpo"), "secondary")

        self._flow_canvas(block, total, draw)

    def _chart_items(self, block, kind: str) -> list[dict[str, Any]]:
        items = block.get("items") or []
        if not items:
            raise ValueError(f"chart {kind}: items is empty")
        if len(items) > CHART_MAX[kind]:
            raise ValueError(f"chart {kind}: hasta {CHART_MAX[kind]} ítems (07_Datos.md)")
        return items

    def _bar_colors(self, block, n: int) -> list[str]:
        """Progresión: la final en navy. Destacado: serie celeste y una navy."""
        variant = block.get("variant", "highlight" if "highlight" in block else "progression")
        if variant == "progression":
            colors = ["data"] * (n - 1) + ["block"]
        elif variant == "highlight":
            hi = block.get("highlight")
            if hi is not None and not 0 <= int(hi) < n:
                raise ValueError("chart.highlight out of range")
            colors = ["block" if (hi is not None and i == int(hi)) else "data" for i in range(n)]
        else:
            raise ValueError("chart.variant must be progression or highlight")
        if "block" in colors:
            self.count_navy("dato destacado del gráfico")
        return colors

    def _chart_g2(self, block, w):
        """G2 · barras verticales con la cifra arriba, sin eje Y."""
        items = self._chart_items(block, "G2")
        values = [as_number(i["value"], "chart G2") for i in items]
        vmax = max(values) or 1.0
        n = len(items)
        col = w / n
        bar_w = col * G2_BAR_SHARE
        cifra = self.style("cifra").with_size(CHART_VALUE_PX)
        dato = self.style("dato")
        labels_h = max(self.text_h(i.get("label", ""), dato,
                                   box_width_px(i.get("label", ""), dato, col - 8)) for i in items)
        colors = self._bar_colors(block, n)
        plot_top = cifra.line_px + G2_VALUE_GAP_PX
        base_y = plot_top + G2_PLOT_PX
        height = base_y + 1 + G2_LABEL_GAP_PX + labels_h

        def draw(canvas: Canvas, x0: float, y0: float):
            for i, (item, v) in enumerate(zip(items, values)):
                h = max(1.0, v / vmax * G2_PLOT_PX)
                cx = x0 + col * i + col / 2
                bx = cx - bar_w / 2
                by = y0 + base_y - h
                # Radio solo arriba: 12 si el lado corto mide 48 o más; 4 si no.
                r = self.token_px("radius", "a4-bloque" if min(bar_w, h) >= 48 else "a4-interno")
                adj = min(50000, round(r / max(1e-6, min(bar_w, h)) * 100000))
                canvas.shape(bx, by, bar_w, h, fill=self.c(colors[i]), geom="round2SameRect",
                             adj={"adj1": adj, "adj2": 0}, name="OSA barra")
                self.put_text(canvas, cx - col / 2, by - G2_VALUE_GAP_PX - cifra.line_px, col,
                              item.get("display", fmt_number(item["value"])), cifra, "title",
                              align="center", nowrap=True, name="OSA cifra gráfico")
                if item.get("label"):
                    lw = box_width_px(item["label"], dato, col - 8)
                    self.put_text(canvas, x0 + col * i + col / 2 - lw / 2,
                                  y0 + base_y + 1 + G2_LABEL_GAP_PX, lw, item["label"], dato,
                                  "title", align="center")
            canvas.rect(x0, y0 + base_y, w, 1, self.c("line"), name="OSA eje")

        return height, draw

    def _chart_g3(self, block, w):
        """G3 · barras horizontales con la cifra dentro (o todas afuera)."""
        items = self._chart_items(block, "G3")
        values = [as_number(i["value"], "chart G3") for i in items]
        vmax = max(values) or 1.0
        n = len(items)
        cifra = self.style("cifra").with_size(CHART_VALUE_PX)
        dato = self.style("dato")
        colors = self._bar_colors(block, n)
        label_w = min(w * 0.4, max(text_width_px(str(i.get("label", "")), dato) for i in items) + 16)
        texts = [i.get("display", fmt_number(i["value"])) for i in items]
        value_ws = [text_width_px(t, cifra) for t in texts]
        area = w - label_w
        # Cifra blanca solo dentro de eje-2 o navy y a 28 px o más: a 16 px
        # nunca va blanca, así que una barra navy lleva todas las cifras afuera.
        inside = "block" not in colors and all(
            vw + 2 * G3_VALUE_GAP_PX <= v / vmax * area for v, vw in zip(values, value_ws)
        )
        if not inside:
            area -= G3_VALUE_GAP_PX + max(value_ws) + 4
        radius = self.token_px("radius", "a4-interno")
        height = n * G3_BAR_PX + (n - 1) * G3_GAP_PX

        def draw(canvas: Canvas, x0: float, y0: float):
            for i, v in enumerate(values):
                y = y0 + i * (G3_BAR_PX + G3_GAP_PX)
                bw = max(1.0, v / vmax * area)
                self.put_text(canvas, x0, y + (G3_BAR_PX - dato.line_px) / 2, label_w - 16,
                              items[i].get("label", ""), dato, "title", nowrap=True)
                bx = x0 + label_w
                canvas.shape(bx, y, bw, G3_BAR_PX, fill=self.c(colors[i]), radius_px=radius,
                             name="OSA barra")
                vy = y + (G3_BAR_PX - cifra.line_px) / 2
                if inside:
                    self.put_text(canvas, bx + bw - G3_VALUE_GAP_PX - value_ws[i] - 4, vy,
                                  value_ws[i] + 4, texts[i], cifra, "title", align="right",
                                  nowrap=True, background=self.c(colors[i]))
                else:
                    self.put_text(canvas, bx + bw + G3_VALUE_GAP_PX, vy, value_ws[i] + 4, texts[i],
                                  cifra, "title", nowrap=True)

        return height, draw

    def _legend(self, canvas: Canvas, x: float, y: float, entries: list[tuple[str, str]]):
        """G8 · leyenda única: muestra 8×8 radio 4 y dato 12, en una fila."""
        dato = self.style("dato")
        for name, role in entries:
            canvas.shape(x, y + (dato.line_px - G8_SWATCH_PX) / 2, G8_SWATCH_PX, G8_SWATCH_PX,
                         fill=self.c(role), radius_px=G8_SWATCH_PX / 2, name="OSA leyenda")
            x += G8_SWATCH_PX + 6
            tw = text_width_px(name, dato) + 4
            self.put_text(canvas, x, y, tw, name, dato, "title", nowrap=True)
            x += tw + 16

    def _chart_g1(self, block, w):
        """G1 · líneas: hasta 3 series (navy principal, eje-2 secundaria,
        línea solo para la referencia), máx. 12 puntos, nodo Ø6, grilla
        horizontal de 1 px, proyección en punteado."""
        categories = [str(c) for c in (block.get("categories") or [])]
        series = block.get("series") or []
        if not categories or not series:
            raise ValueError("chart G1 needs categories and series")
        if len(categories) > CHART_MAX["G1"] or len(series) > 3:
            raise ValueError("chart G1: hasta 12 puntos y 3 series (07_Datos.md)")
        roles = {"main": "block", "secondary": "title_second_tone", "reference": "line"}
        data = []
        for s in series:
            vals = [as_number(v, "chart G1") for v in s.get("values", [])]
            if len(vals) != len(categories):
                raise ValueError("chart G1: each series needs one value per category")
            role = s.get("role", "main")
            if role not in roles:
                raise ValueError("chart G1 series.role must be main, secondary or reference")
            data.append((s, vals, roles[role]))
        if sum(1 for _, _, r in data if r == "block") > 1:
            raise ValueError("chart G1: una sola serie principal (navy)")
        dato = self.style("dato")
        cifra = self.style("cifra").with_size(CHART_VALUE_PX)
        vmax = max(max(v) for _, v, _ in data)
        ticks = 4
        raw = vmax / ticks if vmax > 0 else 1
        mag = 10 ** math.floor(math.log10(raw))
        nice = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
        top_v = nice * ticks
        y_label_w = max(text_width_px(fmt_number(top_v * k / ticks), dato) for k in range(ticks + 1)) + 8
        direct = [f"{s.get('display_last', fmt_number(v[-1]))}" for s, v, _ in data]
        # Progresión con 2+ series: leyenda única (G8) y la cifra final sola;
        # destacado: rotulado directo con el nombre (nada reiterado).
        legend = block.get("mode", "progression") == "progression" and len(data) >= 2
        right_w = max(text_width_px(d, cifra) + (0 if legend else text_width_px(str(s.get("name", "")), dato))
                      + 16 for d, (s, _, _) in zip(direct, data))
        legend_h = dato.line_px + 12 if legend else 0
        plot_w = w - y_label_w - right_w
        n = len(categories)
        dx = plot_w / n
        height = legend_h + G1_PLOT_PX + 8 + dato.line_px

        def draw(canvas: Canvas, x0: float, y0: float):
            if legend:
                self._legend(canvas, x0 + y_label_w, y0,
                             [(str(s.get("name", "")), r) for s, _, r in data])
            top = y0 + legend_h
            px0 = x0 + y_label_w
            for k in range(ticks + 1):
                gy = top + G1_PLOT_PX - k / ticks * G1_PLOT_PX
                canvas.rect(px0, gy, plot_w, 1, self.c("line"), name="OSA grilla")
                self.put_text(canvas, x0, gy - dato.line_px / 2, y_label_w - 8,
                              fmt_number(top_v * k / ticks), dato, "title", align="right",
                              nowrap=True)
            for i, cat in enumerate(categories):
                self.put_text(canvas, px0 + dx * i, top + G1_PLOT_PX + 8, dx, cat, dato, "title",
                              align="center", nowrap=True)
            for idx, (s, vals, role) in enumerate(data):
                color = self.c(role)
                pts = [(px0 + dx * (i + 0.5), top + G1_PLOT_PX - v / top_v * G1_PLOT_PX)
                       for i, v in enumerate(vals)]
                proj = s.get("projection_from")
                for i in range(len(pts) - 1):
                    dashed = proj is not None and i >= int(proj)
                    canvas.line(*pts[i], *pts[i + 1], color, width_px=2,
                                dash_px=G1_DASH_PX if dashed else None, name="OSA línea de dato")
                for x, y in pts:
                    canvas.ellipse(x - G1_NODE_PX / 2, y - G1_NODE_PX / 2, G1_NODE_PX, G1_NODE_PX,
                                   fill=color, name="OSA nodo")
                lx, ly = pts[-1]
                spans = [TextSpan(direct[idx], style=cifra, color=self.c("title"))]
                if s.get("name") and not legend:
                    spans.append(TextSpan(f"  {s['name']}", style=dato, color=self.c("secondary")))
                canvas.text(lx + 8, ly - cifra.line_px / 2, right_w, cifra.line_px + 2,
                            [paragraph_xml(spans, line_px=cifra.line_px)], name="OSA rótulo")

        return height, draw

    def _chart_g4(self, block, w):
        """G4 · barras apiladas, solo en progresión: hasta 3 segmentos y 5
        filas, celeste → eje-2 → navy, con corte del color de fondo."""
        items = self._chart_items(block, "G4")
        segments = [str(s) for s in (block.get("segments") or [])]
        if not 1 < len(segments) <= 3:
            raise ValueError("chart G4: de 2 a 3 segmentos (07_Datos.md)")
        roles = ["data", "title_second_tone", "block"][-len(segments):] if len(segments) == 3 else ["data", "block"]
        rows = []
        for it in items:
            vals = [as_number(v, "chart G4") for v in it.get("values", [])]
            if len(vals) != len(segments):
                raise ValueError("chart G4: one value per segment")
            rows.append(vals)
        dato = self.style("dato")
        tmax = max(sum(r) for r in rows) or 1.0
        label_w = min(w * 0.4, max(text_width_px(str(i.get("label", "")), dato) for i in items) + 16)
        area = w - label_w
        legend_h = dato.line_px + 12
        n = len(items)
        height = legend_h + n * G3_BAR_PX + (n - 1) * G3_GAP_PX

        def draw(canvas: Canvas, x0: float, y0: float):
            self._legend(canvas, x0 + label_w, y0, list(zip(segments, roles)))
            for i, vals in enumerate(rows):
                y = y0 + legend_h + i * (G3_BAR_PX + G3_GAP_PX)
                self.put_text(canvas, x0, y + (G3_BAR_PX - dato.line_px) / 2, label_w - 16,
                              items[i].get("label", ""), dato, "title", nowrap=True)
                x = x0 + label_w
                for k, v in enumerate(vals):
                    sw = v / tmax * area
                    draw_w = sw - (G4_CUT_PX if k < len(vals) - 1 else 0)
                    if draw_w > 0.5:
                        canvas.shape(x, y, draw_w, G3_BAR_PX, fill=self.c(roles[k]),
                                     name="OSA segmento")
                    x += sw

        return height, draw

    def _chart_g5(self, block, w):
        """G5 · donut con callouts: hasta 5 segmentos; destacado (una navy)."""
        items = self._chart_items(block, "G5")
        values = [as_number(i["value"], "chart G5") for i in items]
        total = sum(values) or 1.0
        if any(v / total < 0.05 for v in values):
            raise ValueError("chart G5: los segmentos menores al 5% se agrupan en 'Otros'")
        colors = self._bar_colors(dict(block, variant="highlight"), len(items))
        d, ring = G5_DIAMETER_PX, G5_RING_PX
        cifra = self.style("cifra").with_size(32)  # 64 × 0,5
        body = self.style("cuerpo")
        side_w = (w - d) / 2 - 24
        if side_w < 120:
            raise ValueError("chart G5 needs a wider chart (width ≥ 9 columns)")
        mids, starts = [], []
        acc = 0.0
        for v in values:
            starts.append(acc)
            mids.append(acc + v / 2)
            acc += v
        label_hs = [cifra.line_px + 4 + self.text_h(i.get("label", ""), body, side_w) for i in items]
        height = max(d, sum(label_hs) + 16 * len(items))

        def draw(canvas: Canvas, x0: float, y0: float):
            cx, cy = x0 + w / 2, y0 + height / 2
            for i, v in enumerate(values):
                a1 = 270 + starts[i] / total * 360
                a2 = a1 + v / total * 360
                canvas.shape(cx - d / 2, cy - d / 2, d, d, fill=self.c(colors[i]), geom="blockArc",
                             adj={"adj1": round((a1 % 360) * 60000), "adj2": round((a2 % 360) * 60000),
                                  "adj3": round(ring / d * 100000)}, name="OSA segmento")
            for i in range(len(values)):
                ang = math.radians(270 + starts[i] / total * 360)
                p1 = (cx + (d / 2 - ring) * math.cos(ang), cy + (d / 2 - ring) * math.sin(ang))
                p2 = (cx + d / 2 * math.cos(ang), cy + d / 2 * math.sin(ang))
                canvas.line(*p1, *p2, self.c("page"), width_px=G4_CUT_PX, name="OSA corte")
            # Callouts: los de la mitad derecha a la derecha, el resto a la izquierda.
            sides: dict[str, list[int]] = {"r": [], "l": []}
            for i, m in enumerate(mids):
                ang = math.radians(270 + m / total * 360)
                sides["r" if math.cos(ang) >= 0 else "l"].append(i)
            for side, idxs in sides.items():
                idxs.sort(key=lambda i: math.sin(math.radians(270 + mids[i] / total * 360)))
                need = sum(label_hs[i] for i in idxs) + 16 * max(0, len(idxs) - 1)
                y = cy - need / 2
                for i in idxs:
                    ang = math.radians(270 + mids[i] / total * 360)
                    ax, ay = cx + (d / 2 + 4) * math.cos(ang), cy + (d / 2 + 4) * math.sin(ang)
                    ly = y + cifra.line_px / 2
                    if side == "r":
                        lx = cx + d / 2 + 24
                        canvas.line(ax, ay, lx - 4, ly, self.c("title"), width_px=1, name="OSA callout")
                        tx, align = lx, "left"
                    else:
                        lx = cx - d / 2 - 24
                        canvas.line(ax, ay, lx + 4, ly, self.c("title"), width_px=1, name="OSA callout")
                        tx, align = lx - side_w, "right"
                    self.put_text(canvas, tx, y, side_w, items[i].get("display", fmt_number(items[i]["value"])),
                                  cifra, "title", align=align, nowrap=True)
                    if items[i].get("label"):
                        self.put_text(canvas, tx, y + cifra.line_px + 4, side_w, items[i]["label"],
                                      body, "body", align=align)
                    y += label_hs[i] + 16

        return height, draw

    def _chart_g7(self, block, w):
        """G7 · línea de tiempo: hasta 5 períodos en progresión, pills de
        período en 3 niveles sobre la línea con degradado, cifra serie Light."""
        items = self._chart_items(block, "G7")
        n = len(items)
        levels = ["card", "data", "block"]
        fills = [levels[min(2, round(i * 2 / (n - 1)))] if n > 1 else "block" for i in range(n)]
        self.count_navy("período final de la línea de tiempo")
        label = self.style("label")
        serie = self.style("cifra_serie")
        body = self.style("cuerpo")
        col = (w - (n - 1) * self.geo["gutter"]) / n
        desc_h = max(self.text_h(i.get("label", ""), body, col) for i in items)
        pill_h = self.pill_h
        height = pill_h + G7_PILL_GAP_PX + serie.line_px + 8 + desc_h
        from engine import get_gradient_stops

        stops = get_gradient_stops(self.config, "degradado-linea-proceso")

        def draw(canvas: Canvas, x0: float, y0: float):
            canvas.shape(x0, y0 + pill_h / 2 - 1, w, 2, gradient=stops, name="OSA línea de tiempo")
            for i, item in enumerate(items):
                x = x0 + i * (col + self.geo["gutter"])
                text = str(item["period"])
                pw = text_width_px(text, label) + 2 * self.pill_pad
                on = "on_block" if fills[i] == "block" else "title"
                canvas.shape(x, y0, pw, pill_h, fill=self.c(fills[i]), radius_px=pill_h / 2,
                             paragraphs=[paragraph_xml([TextSpan(text, style=label, color=self.c(on))],
                                                       line_px=label.line_px, align="center")],
                             v_anchor="ctr", name="OSA pill")
                y = y0 + pill_h + G7_PILL_GAP_PX
                value = item.get("display", fmt_number(item["value"])) if "value" in item else ""
                if PENDING_DATA in str(value):
                    raise ValueError("chart G7: una cifra sin confirmar no va a tamaño cifra")
                self.put_text(canvas, x, y, col, value, serie, "title", nowrap=True)
                if item.get("label"):
                    self.put_text(canvas, x, y + serie.line_px + 8, col, item["label"], body, "secondary")

        return height, draw

    # ------------------------------------------------------------------
    # Diagramas D1–D6 (09_Iconos_y_diagramas.md)
    # ------------------------------------------------------------------

    def block_diagram(self, block: dict[str, Any]):
        kind = str(block.get("kind", "")).upper()
        handler = getattr(self, f"_diagram_{kind.lower()}", None)
        if handler is None:
            raise ValueError("diagram.kind must be D1, D2, D3, D4, D5 or D6")
        if self.crystal_planned:
            raise ValueError("diagram: nunca junto a un cristal en la misma página (09, Rol)")
        k = self.kit()
        w = self.geo["content_w"]
        inner_w = w - 2 * k["panel_pad"]
        body_h, drawer = handler(block, inner_w, k)
        dato = self.style("dato")
        note_h = (dato.line_px + 12) if block.get("note") else 0
        height = 2 * k["panel_pad"] + body_h + note_h

        def draw(canvas: Canvas, top: float):
            # Panel: solo superficie, sin borde (base sobre la página blanca).
            canvas.shape(0, top, w, height, fill=self.c("base"), radius_px=k["panel_radius"],
                         name="OSA panel")
            drawer(canvas, k["panel_pad"], top + k["panel_pad"])
            if block.get("note"):
                align = "left" if kind in {"D5", "D6"} else "right"
                self.put_text(canvas, k["panel_pad"], top + height - k["panel_pad"] - dato.line_px,
                              inner_w, block["note"], dato, "secondary", align=align, nowrap=True,
                              background=self.c("base"), name="OSA ilustrativo")

        self._flow_canvas(block, height, draw, center=bool(block.get("center", self.last_block)))

    # -- piezas del kit -------------------------------------------------

    def _field_h(self, value: str, w: float) -> float:
        dato, body = self.style("dato"), self.style("cuerpo")
        return 6 + dato.line_px + 2 + self.text_h(value, body, w) + 6

    def _entity_h(self, fields: list[dict[str, Any]], w: float, k) -> float:
        tt = self.style("titulo_tarjeta")
        pad = k["col_gap"] // 2
        return (8 + tt.line_px + 8) + sum(self._field_h(str(f.get("value", "")), w - 2 * pad)
                                          for f in fields)

    def _entity(self, canvas: Canvas, x, y, w, h, title, fields, k, *, focus=False):
        """Tarjeta de entidad: cabecera con el título del objeto y filas de
        campos (nombre en tipo de oración, secundario; valor navy)."""
        tt, dato, body = self.style("titulo_tarjeta"), self.style("dato"), self.style("cuerpo")
        pad = k["col_gap"] // 2
        stroke = self.c("title") if focus else self.c("line")
        canvas.shape(x, y, w, h, fill=self.c("page"), stroke=stroke, stroke_px=2 if focus else 1,
                     radius_px=k["entity_radius"], name="OSA entidad")
        self.put_text(canvas, x + pad, y + 8, w - 2 * pad, title, tt, "title", nowrap=True)
        yy = y + 8 + tt.line_px + 8
        for f in fields:
            canvas.rect(x + (2 if focus else 1), yy, w - (4 if focus else 2), 1, self.c("line"),
                        name="OSA separador")
            self.put_text(canvas, x + pad, yy + 6, w - 2 * pad, str(f.get("name", "")), dato,
                          "secondary", nowrap=True)
            value = str(f.get("value", ""))
            vy = yy + 6 + dato.line_px + 2
            if f.get("failed"):
                # Campo en falla: chip de contorno punteado eje-2, texto secundario.
                cw = text_width_px(value, dato) + 16
                canvas.shape(x + pad, vy, cw, body.line_px, stroke=self.c("title_second_tone"),
                             stroke_px=1, dash_px=k["dash"], radius_px=body.line_px / 2,
                             paragraphs=[paragraph_xml([TextSpan(value, style=dato,
                                                                 color=self.c("secondary"))],
                                                       line_px=dato.line_px, align="center")],
                             v_anchor="ctr", name="OSA campo descartado")
            else:
                self.put_text(canvas, x + pad, vy, w - 2 * pad, value, body, "title")
            yy += self._field_h(value, w - 2 * pad)

    def _node(self, canvas: Canvas, cx, cy, state: str, k):
        d = k["node"]
        x, y = cx - d / 2, cy - d / 2
        if state not in NODE_STATES:
            raise ValueError(f"diagram node state must be one of {sorted(NODE_STATES)}")
        if state == "current":
            canvas.ellipse(x, y, d, d, fill=self.c("data"), name="OSA nodo en proceso")
        elif state == "result":
            self.count_navy("nodo resultado")
            canvas.ellipse(x, y, d, d, fill=self.c("block"), name="OSA nodo resultado")
        elif state == "done":
            canvas.ellipse(x, y, d, d, fill=self.c("page"), stroke=self.c("title"), stroke_px=1,
                           name="OSA nodo completado")
            # Check: el trazo del ícono 26 (un solo check en el sistema).
            s = d * 0.45 / 24
            p = [(5, 12.5), (9.5, 17), (19, 7.5)]
            pts = [(cx + (px - 12) * s * 2, cy + (py - 12) * s * 2) for px, py in p]
            canvas.line(*pts[0], *pts[1], self.c("title"), width_px=1.25, name="OSA check")
            canvas.line(*pts[1], *pts[2], self.c("title"), width_px=1.25, name="OSA check")
        else:
            canvas.ellipse(x, y, d, d, fill=self.c("page"), stroke=self.c("line"), stroke_px=1,
                           name="OSA nodo pendiente")

    def _terminal(self, canvas: Canvas, cx, cy, k, color="title"):
        t = k["terminal"]
        canvas.shape(cx - t / 2, cy - t / 2, t, t, fill=self.c(color), name="OSA terminal")

    def _items(self, block, kind, limit):
        items = block.get("items") or []
        if not items:
            raise ValueError(f"diagram {kind}: items is empty")
        if len(items) > limit:
            raise ValueError(f"diagram {kind}: hasta {limit} elementos (09)")
        return items

    # -- D1 · Hub -------------------------------------------------------

    def _diagram_d1(self, block, w, k):
        fronts = self._items(block, "D1", DIAGRAM_MAX["D1"])
        core = block.get("core") or {}
        if not core.get("title"):
            raise ValueError("diagram D1 needs core.title")
        left = [f for f in fronts if f.get("side", "left") == "left"]
        right = [f for f in fronts if f.get("side") == "right"]
        if len(left) > 3 or len(right) > 3:
            raise ValueError("diagram D1: 3 frentes por lado como máximo")
        label = self.style("label")
        gap_c = max(20, round(w * 0.04))
        side_w = round(w * 0.30)
        core_w = w - 2 * side_w - 2 * gap_c
        stack_gap = 12

        def heights(lst):
            return [self._entity_h(f.get("fields") or [], side_w, k) for f in lst]

        lh, rh = heights(left), heights(right)
        stack = max(sum(lh) + stack_gap * max(0, len(lh) - 1), sum(rh) + stack_gap * max(0, len(rh) - 1))
        core_h = self._entity_h(core.get("fields") or [], core_w, k)
        labels_h = label.line_px + 8
        height = labels_h + max(stack, core_h)
        labels = block.get("labels") or ["Frentes", "Operación", "Frentes"]

        def draw(canvas: Canvas, x0, y0):
            cx = x0 + side_w + gap_c
            rx = cx + core_w + gap_c
            for text, x in zip(labels, (x0, cx, rx)):
                self.put_text(canvas, x, y0, side_w, text, label, "title", nowrap=True,
                              background=self.c("base"))
            top = y0 + labels_h
            body_h = height - labels_h
            core_y = top + (body_h - core_h) / 2
            tt = self.style("titulo_tarjeta")
            core_anchor = core_y + 8 + tt.line_px / 2
            for lst, hs, x, trunk_x, edge in ((left, lh, x0, x0 + side_w + gap_c / 2, x0 + side_w),
                                              (right, rh, rx, rx - gap_c / 2, rx)):
                if not lst:
                    continue
                total = sum(hs) + stack_gap * (len(hs) - 1)
                y = top + (body_h - total) / 2
                ys = []
                for f, h in zip(lst, hs):
                    self._entity(canvas, x, y, side_w, h, f["title"], f.get("fields") or [], k)
                    ys.append(y + 8 + tt.line_px / 2)
                    y += h + stack_gap
                st = k["stroke"]
                for ay in ys:
                    canvas.rect(min(edge, trunk_x), ay - st / 2, abs(trunk_x - edge), st,
                                self.c("title"), name="OSA conector")
                    self._terminal(canvas, edge + (k["terminal"] / 2 if lst is left else -k["terminal"] / 2), ay, k)
                lo, hi = min(ys + [core_anchor]), max(ys + [core_anchor])
                canvas.rect(trunk_x - st / 2, lo, st, hi - lo, self.c("title"), name="OSA troncal")
                core_edge = cx if lst is left else cx + core_w
                canvas.rect(min(trunk_x, core_edge), core_anchor - st / 2, abs(core_edge - trunk_x), st,
                            self.c("title"), name="OSA conector")
                self._terminal(canvas, core_edge + (-k["terminal"] / 2 if lst is left else k["terminal"] / 2),
                               core_anchor, k)
            self._entity(canvas, cx, core_y, core_w, core_h, core["title"], core.get("fields") or [],
                         k, focus=True)

        return height, draw

    # -- D2 · Proceso ---------------------------------------------------

    def _diagram_d2(self, block, w, k):
        items = self._items(block, "D2", DIAGRAM_MAX["D2"])
        n = len(items)
        gap = self.geo["gutter"]
        cw = (w - (n - 1) * gap) / n
        states = [str(i.get("state", "pending")) for i in items]
        dato, label = self.style("dato"), self.style("label")
        card_h = max(self._entity_h(i.get("fields") or [], cw, k) for i in items)
        marker_h = dato.line_px + 4 + 6
        node = k["node"]
        link = 20
        height = marker_h + node + link + card_h
        for it in items:
            word = max((text_width_px(t, self.style("titulo_tarjeta")) for t in str(it["title"]).split()),
                       default=0)
            if word > cw - k["col_gap"]:
                raise ValueError(f"diagram D2: '{it['title']}' no entra en la tarjeta; menos etapas")

        def draw(canvas: Canvas, x0, y0):
            ny = y0 + marker_h + node / 2
            centers = [x0 + i * (cw + gap) + cw / 2 for i in range(n)]
            st = k["stroke"]
            for i in range(n - 1):
                active = states[i + 1] in {"done", "current", "result"}
                canvas.rect(centers[i] + node / 2, ny - st / 2, centers[i + 1] - centers[i] - node,
                            st, self.c("title" if active else "line"), name="OSA tramo")
            if "current" in states:
                ci = states.index("current")
                if ci > 0:
                    hx = (centers[ci - 1] + centers[ci]) / 2
                    canvas.rect(hx - 0.5, ny - 6, 1, 12, self.c("title"), name="OSA hoy")
                    self.put_text(canvas, hx - 30, y0, 60, block.get("today_label", "Hoy"), dato,
                                  "title", align="center", nowrap=True, background=self.c("base"))
            for i, it in enumerate(items):
                cx = centers[i]
                self._node(canvas, cx, ny, states[i], k)
                self.put_text(canvas, cx + node / 2 + 4, ny + 2, 30, str(it.get("number", f"{i + 1:02d}")),
                              label, "title", nowrap=True, background=self.c("base"))
                color = "line" if states[i] == "pending" else "title"
                canvas.rect(cx - st / 2, ny + node / 2, st, link, self.c(color), name="OSA conector")
                cy = ny + node / 2 + link
                self._terminal(canvas, cx, cy - k["terminal"] / 2, k, color)
                self._entity(canvas, x0 + i * (cw + gap), cy, cw, card_h, it["title"],
                             it.get("fields") or [], k)

        return height, draw

    # -- D3 · Ciclo -----------------------------------------------------

    def _diagram_d3(self, block, w, k):
        stages = [str(s) for s in (block.get("stages") or [])]
        processes = block.get("items") or []
        max_stages, max_proc = DIAGRAM_MAX["D3"]
        if not stages or not processes:
            raise ValueError("diagram D3 needs stages and items")
        if len(stages) > max_stages or len(processes) > max_proc:
            raise ValueError("diagram D3: 4 etapas y 3 procesos como máximo (09)")
        label, body, dato = self.style("label"), self.style("cuerpo"), self.style("dato")
        name_w = round(w * 0.3)
        col = (w - name_w) / len(stages)
        row_h = max(64, body.line_px + dato.line_px + 24)
        head_h = label.line_px + 16
        height = head_h + len(processes) * row_h

        def draw(canvas: Canvas, x0, y0):
            for j, s in enumerate(stages):
                self.put_text(canvas, x0 + name_w + j * col, y0, col, s, label, "title",
                              align="center", nowrap=True, background=self.c("base"))
            st = k["stroke"]
            for r, proc in enumerate(processes):
                states = [str(s) for s in proc.get("states", [])]
                if len(states) != len(stages):
                    raise ValueError("diagram D3: one state per stage")
                top = y0 + head_h + r * row_h
                if r:
                    canvas.rect(x0, top, w, 1, self.c("line"), name="OSA separador")
                cy = top + row_h / 2
                block_h = body.line_px + dato.line_px
                self.put_text(canvas, x0, cy - block_h / 2, name_w - 12, proc["name"], body, "title",
                              nowrap=True, background=self.c("base"))
                if proc.get("status"):
                    self.put_text(canvas, x0, cy - block_h / 2 + body.line_px, name_w - 12,
                                  proc["status"], dato, "secondary", nowrap=True,
                                  background=self.c("base"))
                centers = [x0 + name_w + (j + 0.5) * col for j in range(len(stages))]
                for j in range(len(stages) - 1):
                    active = states[j + 1] in {"done", "current", "result"}
                    canvas.rect(centers[j] + k["node"] / 2, cy - st / 2,
                                centers[j + 1] - centers[j] - k["node"], st,
                                self.c("title" if active else "line"), name="OSA tramo")
                for j, sname in enumerate(states):
                    self._node(canvas, centers[j], cy, sname, k)

        return height, draw

    # -- D4 · Embudo ----------------------------------------------------

    def _diagram_d4(self, block, w, k):
        items = self._items(block, "D4", DIAGRAM_MAX["D4"])
        values = [as_number(i["value"], "diagram D4") for i in items]
        label, dato = self.style("label"), self.style("dato")
        cifra = self.style("cifra").with_size(CHART_VALUE_PX)
        vmax = max(values) or 1.0
        name_w = round(w * 0.24)
        texts = [i.get("display", fmt_number(i["value"])) for i in items]
        val_w = max(text_width_px(t, cifra) for t in texts) + 4
        ann = block.get("annotation") or {}
        bar_area = w - name_w - val_w - 12
        if ann:
            bar_area = (w - name_w) * 0.62
        bar_h, row_h = 24, 48
        head_h = (label.line_px + 16) if block.get("title") else 0
        height = head_h + len(items) * row_h
        radius = self.token_px("radius", "a4-interno")
        hi = block.get("highlight")
        if hi is not None:
            self.count_navy("caída del embudo")

        def draw(canvas: Canvas, x0, y0):
            if block.get("title"):
                self.put_text(canvas, x0, y0, w, block["title"], label, "title", nowrap=True,
                              background=self.c("base"))
            for i, v in enumerate(values):
                top = y0 + head_h + i * row_h
                if i:
                    canvas.rect(x0, top, w, 1, self.c("line"), name="OSA separador")
                cy = top + row_h / 2
                self.put_text(canvas, x0, cy - dato.line_px / 2, name_w - 12, items[i].get("label", ""),
                              dato, "secondary", nowrap=True, background=self.c("base"))
                bw = max(1.0, v / vmax * bar_area)
                role = "block" if hi is not None and int(hi) == i else "data"
                canvas.shape(x0 + name_w, cy - bar_h / 2, bw, bar_h, fill=self.c(role),
                             radius_px=radius, name="OSA barra")
                vx = x0 + name_w + bw + 8
                self.put_text(canvas, vx, cy - cifra.line_px / 2, val_w, texts[i], cifra, "title",
                              nowrap=True, background=self.c("base"))
                if ann and int(ann.get("index", -1)) == i:
                    ax = vx + val_w + 6
                    t = k["terminal"]
                    self._terminal(canvas, ax + t / 2, cy, k)
                    canvas.line(ax + t, cy, ax + t + 24, cy, self.c("title_second_tone"),
                                width_px=k["stroke"], dash_px=k["dash"], name="OSA derivación")
                    self._terminal(canvas, ax + t + 24 + t / 2, cy, k)
                    tx = ax + 2 * t + 30
                    tw = x0 + w - tx
                    th = self.text_h(ann["text"], dato, tw)
                    self.put_text(canvas, tx, cy - th / 2, tw, ann["text"], dato, "title",
                                  background=self.c("base"))

        return height, draw

    # -- D5 · Matriz 2×2 ------------------------------------------------

    def _diagram_d5(self, block, w, k):
        chips = self._items(block, "D5", DIAGRAM_MAX["D5"])
        dato, body = self.style("dato"), self.style("cuerpo")
        axes = block.get("axes") or {}
        x_ends = axes.get("x") or ["[eje] bajo", "[eje] alto"]
        y_ends = axes.get("y") or ["[eje] bajo", "[eje] alto"]
        quadrants = block.get("quadrants") or ["[cuadrante]"] * 4
        if sum(1 for c in chips if c.get("selected")) > 1:
            raise ValueError("diagram D5: un solo chip elegido")
        side = max(text_width_px(t, dato) for t in x_ends) + 16
        plot_h = 260
        height = dato.line_px + 8 + plot_h + 8 + dato.line_px
        chip_h = k["chip_h"]

        def draw(canvas: Canvas, x0, y0):
            bg = self.c("base")
            top = y0 + dato.line_px + 8
            left, right = x0 + side, x0 + w - side
            cx, cy = (left + right) / 2, top + plot_h / 2
            canvas.rect(left, cy, right - left, 1, self.c("line"), name="OSA eje")
            canvas.rect(cx, top, 1, plot_h, self.c("line"), name="OSA eje")
            self.put_text(canvas, x0, cy - dato.line_px / 2, side - 8, x_ends[0], dato, "secondary",
                          nowrap=True, background=bg)
            self.put_text(canvas, right + 8, cy - dato.line_px / 2, side - 8, x_ends[1], dato,
                          "secondary", align="right", nowrap=True, background=bg)
            self.put_text(canvas, cx - 60, y0, 120, y_ends[1], dato, "secondary", align="center",
                          nowrap=True, background=bg)
            self.put_text(canvas, cx - 60, top + plot_h + 8, 120, y_ends[0], dato, "secondary",
                          align="center", nowrap=True, background=bg)
            qw = (right - left) / 2 - 8
            corners = [(left, top, "left"), (cx + 8, top, "right"),
                       (left, top + plot_h - dato.line_px, "left"),
                       (cx + 8, top + plot_h - dato.line_px, "right")]
            for text, (qx, qy, align) in zip(quadrants, corners):
                self.put_text(canvas, qx, qy, qw, text, dato, "secondary", align=align, nowrap=True,
                              background=bg)
            for c in chips:
                text = str(c["text"])
                cw = text_width_px(text, body) + 2 * 12
                px = left + float(c.get("x", 0.5)) * (right - left) - cw / 2
                py = top + (1 - float(c.get("y", 0.5))) * plot_h - chip_h / 2
                fill = self.c("data") if c.get("selected") else self.c("page")
                stroke = None if c.get("selected") else self.c("line")
                canvas.shape(px, py, cw, chip_h, fill=fill, stroke=stroke, radius_px=chip_h / 2,
                             name="OSA chip")
                self.put_text(canvas, px, py + (chip_h - body.line_px) / 2, cw, text, body, "title",
                              align="center", nowrap=True, background=fill)

        return height, draw

    # -- D6 · Cronograma ------------------------------------------------

    def _diagram_d6(self, block, w, k):
        phases = block.get("items") or []
        weeks = int(block.get("weeks", 0))
        max_phases, max_weeks = DIAGRAM_MAX["D6"]
        if not phases or not 1 <= weeks <= max_weeks or len(phases) > max_phases:
            raise ValueError("diagram D6: hasta 8 fases y 12 semanas (weeks: N)")
        dato, body = self.style("dato"), self.style("cuerpo")
        name_w = round(w * 0.2)
        ww = (w - name_w) / weeks
        chip_h = 20
        row_h = 48
        bar_h = 14
        head_h = chip_h + 12
        today = block.get("today")
        foot_h = (dato.line_px + 4) if today is not None else 0
        height = head_h + len(phases) * row_h + foot_h

        def draw(canvas: Canvas, x0, y0):
            bg = self.c("base")
            gx0 = x0 + name_w
            for i in range(weeks):
                text = f"S{i + 1}"
                cw = text_width_px(text, dato) + 12
                cx = gx0 + (i + 0.5) * ww
                canvas.shape(cx - cw / 2, y0, cw, chip_h, fill=self.c("page"), stroke=self.c("line"),
                             radius_px=chip_h / 2,
                             paragraphs=[paragraph_xml([TextSpan(text, style=dato, color=self.c("title"))],
                                                       line_px=dato.line_px, align="center")],
                             v_anchor="ctr", name="OSA chip semana")
            gtop, gbottom = y0 + head_h, y0 + head_h + len(phases) * row_h
            for i in range(weeks + 1):
                canvas.rect(gx0 + i * ww, gtop, 1, gbottom - gtop, self.c("line"), name="OSA guía")
            ends = []
            for r, ph in enumerate(phases):
                start, end = int(ph["start"]), int(ph["end"])
                if not 1 <= start <= end <= weeks:
                    raise ValueError("diagram D6: start/end are week numbers within weeks")
                top = gtop + r * row_h
                by = top + 8
                self.put_text(canvas, x0, by + bar_h / 2 - body.line_px / 2, name_w - 12, ph["name"],
                              body, "title", nowrap=True, background=bg)
                bx = gx0 + (start - 1) * ww + 3
                bw = (end - start + 1) * ww - 6
                canvas.shape(bx, by, bw, bar_h, fill=self.c("data"), radius_px=4, name="OSA fase")
                ex = bx + bw
                self._terminal(canvas, ex, by + bar_h / 2, k)
                if ph.get("deliverable"):
                    self.put_text(canvas, ex - 160, by + bar_h + 4, 160, ph["deliverable"], dato,
                                  "secondary", align="right", nowrap=True, background=bg)
                ends.append((ex, by + bar_h / 2, bx))
            for (ex, ey, _), (_, ny, nbx) in zip(ends, ends[1:]):
                if nbx >= ex - 6:
                    color = self.c("title_second_tone")
                    canvas.line(ex, ey + k["terminal"] / 2, ex, ny, color, width_px=1,
                                dash_px=k["dash"], name="OSA dependencia")
                    if nbx > ex + 1:
                        canvas.line(ex, ny, nbx, ny, color, width_px=1, dash_px=k["dash"],
                                    name="OSA dependencia")
            if today is not None:
                tx = gx0 + float(today) * ww
                canvas.rect(tx - 1, gtop, 2, gbottom - gtop, self.c("title"), name="OSA hoy")
                self.put_text(canvas, tx - 30, gbottom + 4, 60, block.get("today_label", "Hoy"), dato,
                              "title", align="center", nowrap=True, background=bg)

        return height, draw
