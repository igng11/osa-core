from __future__ import annotations

import math
from pathlib import Path
import textwrap
from xml.sax.saxutils import escape

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.image.image import Image
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Emu, Mm, Pt

from engine import add_text


_CARD_HORIZONTAL_PADDING_PT = 16
_CARD_VERTICAL_PADDING_PT = 14
_CARD_TITLE_SIZE_PT = 16
_CARD_BODY_SIZE_PT = 11
_CARD_TITLE_LINE_HEIGHT = 1.15
_CARD_BODY_LINE_HEIGHT = 1.35
_CARD_TITLE_AFTER_PT = 4
_CARD_FLOW_GAP_PT = 8
_CARD_SAFE_AREA_AFTER_PT = 0
_PILL_SAFE_AREA_AFTER_PT = 6
_PILL_LAYOUT_GAP_BEFORE_PT = 12
_PILL_HORIZONTAL_PADDING_PT = 30
_PILL_VERTICAL_PADDING_PT = 13.5
_CARD_HEIGHT_SAFETY_PT = 2
_FLOATING_VISUAL_HOST_HEIGHT_PT = 1
_VML_DEFAULT_STROKE_WEIGHT_PT = 1


def _wrapped_line_count(text: str, width_pt: float, font_size_pt: float) -> int:
    """Return a conservative line count for Word's variable-width text wrapping."""
    if width_pt <= 0:
        raise ValueError("Card text width must be positive")

    characters_per_line = max(1, int(width_pt / (font_size_pt * 0.72)))
    logical_lines = str(text).splitlines() or [""]
    line_count = 0

    for logical_line in logical_lines:
        wrapped = textwrap.wrap(
            logical_line,
            width=characters_per_line,
            break_long_words=True,
            break_on_hyphens=True,
            replace_whitespace=False,
            drop_whitespace=True,
        )
        line_count += max(1, len(wrapped))

    return line_count


def _card_height_for_content(
    *, title: str, body: str, width_pt: float, minimum_height_pt: float
) -> float:
    """Calculate an explicit flow height while preserving the requested minimum."""
    text_width = width_pt - (2 * _CARD_HORIZONTAL_PADDING_PT)
    title_lines = _wrapped_line_count(title, text_width, _CARD_TITLE_SIZE_PT)
    body_lines = _wrapped_line_count(body, text_width, _CARD_BODY_SIZE_PT)
    content_height = (
        2 * _CARD_VERTICAL_PADDING_PT
        + title_lines * _CARD_TITLE_SIZE_PT * _CARD_TITLE_LINE_HEIGHT
        + _CARD_TITLE_AFTER_PT
        + body_lines * _CARD_BODY_SIZE_PT * _CARD_BODY_LINE_HEIGHT
        + _CARD_HEIGHT_SAFETY_PT
    )
    return max(float(minimum_height_pt), math.ceil(content_height * 2) / 2)


def _pill_height_for_content(*, title: str, body: str, width_pt: float) -> float:
    """Calculate a pill height from visible text plus its design padding."""
    text_width = width_pt - (2 * _PILL_HORIZONTAL_PADDING_PT)
    title = str(title).strip()
    body = str(body).strip()
    title_lines = (
        _wrapped_line_count(title, text_width, _CARD_TITLE_SIZE_PT)
        if title
        else 0
    )
    body_lines = (
        _wrapped_line_count(body, text_width, _CARD_BODY_SIZE_PT)
        if body
        else 0
    )
    text_height = (
        title_lines * _CARD_TITLE_SIZE_PT * _CARD_TITLE_LINE_HEIGHT
        + body_lines * _CARD_BODY_SIZE_PT * _CARD_BODY_LINE_HEIGHT
    )
    if title_lines and body_lines:
        text_height += _CARD_TITLE_AFTER_PT
    visual_height = (2 * _PILL_VERTICAL_PADDING_PT) + text_height
    return math.ceil(visual_height * 2) / 2


def _vml_color(value: str) -> str:
    """Convert supported CSS-like colors to a VML-compatible solid HEX value."""
    value = value.strip()
    if value.startswith("#") and len(value) == 7:
        return value.upper()
    if value.lower().startswith("rgba(") and value.endswith(")"):
        channels = [part.strip() for part in value[5:-1].split(",")]
        if len(channels) == 4:
            red, green, blue = (int(channel) for channel in channels[:3])
            alpha = float(channels[3])
            if all(0 <= channel <= 255 for channel in (red, green, blue)) and 0 <= alpha <= 1:
                blended = tuple(round(channel * alpha + 255 * (1 - alpha)) for channel in (red, green, blue))
                return "#" + "".join(f"{channel:02X}" for channel in blended)
    raise ValueError(f"Unsupported VML color: {value}")


def add_logo(container, image_path: Path, width_mm: float = 42):
    if not image_path.exists():
        raise FileNotFoundError(f"Logo not found: {image_path}")

    p = container.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run()
    run.add_picture(str(image_path), width=Mm(width_mm))
    return p


def _set_exact_paragraph_height(paragraph, height_pt: float) -> None:
    if height_pt <= 0:
        raise ValueError("Flow reservation height must be positive")

    paragraph_properties = paragraph._p.get_or_add_pPr()
    spacing = paragraph_properties.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        paragraph_properties.append(spacing)

    spacing.set(qn("w:before"), "0")
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), str(round(height_pt * 20)))
    spacing.set(qn("w:lineRule"), "exact")


def add_floating_block(
    container,
    shape_xml: str,
    *,
    visual_height_pt: float,
    visual_offset_y_pt: float,
    layout_gap_before_pt: float,
    safe_area_after_pt: float,
    layout_gap_after_pt: float,
):
    """Add a visual VML shape plus a separate normal-flow height reservation."""
    visual_height_pt = float(visual_height_pt)
    visual_offset_y_pt = float(visual_offset_y_pt)
    layout_gap_before_pt = float(layout_gap_before_pt)
    safe_area_after_pt = float(safe_area_after_pt)
    layout_gap_after_pt = float(layout_gap_after_pt)
    if visual_height_pt <= 0:
        raise ValueError("Floating block visual height must be positive")
    if visual_offset_y_pt < 0:
        raise ValueError("Floating block visual offset cannot be negative")
    if layout_gap_before_pt < 0:
        raise ValueError("Floating block layout gap before cannot be negative")
    if safe_area_after_pt < 0:
        raise ValueError("Floating block safe area cannot be negative")
    if layout_gap_after_pt < 0:
        raise ValueError("Floating block layout gap cannot be negative")

    reservation_height_pt = (
        visual_offset_y_pt
        + visual_height_pt
        + safe_area_after_pt
        + layout_gap_after_pt
    )
    if reservation_height_pt <= 0:
        raise ValueError("Floating block reservation height must be positive")

    visual_host = container.add_paragraph()
    _set_exact_paragraph_height(
        visual_host,
        _FLOATING_VISUAL_HOST_HEIGHT_PT,
    )
    visual_host.paragraph_format.space_before = Pt(layout_gap_before_pt)
    visual_host.paragraph_format.keep_with_next = True
    visual_host._p.append(parse_xml(shape_xml))

    flow_reservation = container.add_paragraph()
    _set_exact_paragraph_height(
        flow_reservation,
        reservation_height_pt,
    )

    return visual_host, flow_reservation


def add_rounded_card(
    container,
    *,
    title: str,
    body: str,
    width_pt: float,
    height_pt: float,
    radius_percent: int,
    fill: str,
    stroke: str,
    title_family: str,
    body_family: str,
    title_color: str,
    body_color: str,
):
    width_pt = float(width_pt)
    height_pt = float(height_pt)
    if width_pt <= 2 * _CARD_HORIZONTAL_PADDING_PT:
        raise ValueError("Card width is too small for its horizontal padding")
    if height_pt <= 0:
        raise ValueError("Card minimum height must be positive")

    is_pill = radius_percent >= 50
    if is_pill:
        flow_height_pt = _pill_height_for_content(
            title=str(title),
            body=str(body),
            width_pt=width_pt,
        )
        horizontal_padding_pt = _PILL_HORIZONTAL_PADDING_PT
        vertical_padding_pt = _PILL_VERTICAL_PADDING_PT
    else:
        flow_height_pt = _card_height_for_content(
            title=str(title),
            body=str(body),
            width_pt=width_pt,
            minimum_height_pt=height_pt,
        )
        horizontal_padding_pt = _CARD_HORIZONTAL_PADDING_PT
        vertical_padding_pt = _CARD_VERTICAL_PADDING_PT
    safe_title = escape(str(title))
    safe_body = escape(str(body))
    safe_title_family = escape(str(title_family), {'"': "&quot;"})
    safe_body_family = escape(str(body_family), {'"': "&quot;"})
    fill = _vml_color(fill)
    stroke = _vml_color(stroke)
    title_color = _vml_color(title_color).lstrip("#")
    body_color = _vml_color(body_color).lstrip("#")
    has_visible_body = bool(str(body).strip())
    title_after_twips = 80 if has_visible_body else 0
    body_paragraph_xml = f'''
              <w:p>
                <w:pPr>
                  <w:spacing w:before="0" w:after="0" w:line="324" w:lineRule="auto"/>
                </w:pPr>
                <w:r>
                  <w:rPr>
                    <w:rFonts w:ascii="{safe_body_family}" w:hAnsi="{safe_body_family}"/>
                    <w:sz w:val="22"/>
                    <w:color w:val="{body_color}"/>
                  </w:rPr>
                  <w:t>{safe_body}</w:t>
                </w:r>
              </w:p>
    ''' if has_visible_body or not is_pill else ""

    shape_xml = f'''
    <w:r {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml">
      <w:pict>
        <v:roundrect
          style="width:{width_pt:g}pt;height:{flow_height_pt:g}pt"
          arcsize="{radius_percent}%"
          fillcolor="{fill}"
          strokecolor="{stroke}">
          <v:textbox
            inset="{horizontal_padding_pt:g}pt,{vertical_padding_pt:g}pt,{horizontal_padding_pt:g}pt,{vertical_padding_pt:g}pt"
            style="mso-fit-shape-to-text:t">
            <w:txbxContent>
              <w:p>
                <w:pPr>
                  <w:spacing w:before="0" w:after="{title_after_twips}" w:line="276" w:lineRule="auto"/>
                </w:pPr>
                <w:r>
                  <w:rPr>
                    <w:rFonts w:ascii="{safe_title_family}" w:hAnsi="{safe_title_family}"/>
                    <w:sz w:val="32"/>
                    <w:color w:val="{title_color}"/>
                  </w:rPr>
                  <w:t>{safe_title}</w:t>
                </w:r>
              </w:p>
{body_paragraph_xml}
            </w:txbxContent>
          </v:textbox>
        </v:roundrect>
      </w:pict>
    </w:r>
    '''

    visual_host, _ = add_floating_block(
        container,
        shape_xml,
        visual_height_pt=(
            flow_height_pt + (_VML_DEFAULT_STROKE_WEIGHT_PT / 2)
        ),
        visual_offset_y_pt=_FLOATING_VISUAL_HOST_HEIGHT_PT,
        layout_gap_before_pt=(
            _PILL_LAYOUT_GAP_BEFORE_PT if is_pill else 0
        ),
        safe_area_after_pt=(
            _PILL_SAFE_AREA_AFTER_PT if is_pill else _CARD_SAFE_AREA_AFTER_PT
        ),
        layout_gap_after_pt=_CARD_FLOW_GAP_PT,
    )
    return visual_host


def add_heading(
    container,
    text: str,
    *,
    family: str,
    color: str,
    size: float = 28,
    line_height: float = 1.05,
    tracking_em: float = 0.0,
):
    """Legacy heading. The tracking is a style parameter (tokens.json via
    engine.load_type_styles), never a fixed value."""
    return add_text(
        container,
        text,
        family=family,
        size=size,
        color=color,
        line_height=line_height,
        # OSA titulares: Regular 400, nunca bold (01_Sistema.md).
        bold=False,
        spacing_pt=(size * tracking_em) if tracking_em else None,
        after=10,
    )


def add_body(
    container,
    text: str,
    *,
    family: str,
    color: str,
    size: float = 11,
    line_height: float = 1.65,
):
    return add_text(
        container,
        text,
        family=family,
        size=size,
        color=color,
        line_height=line_height,
        after=12,
    )

def set_page_background_color(section, color: str):
    """
    Sets a solid page background using a full-page VML rectangle.
    Kept behind document content.
    """
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls

    color = _vml_color(color)
    header = section.header
    header.is_linked_to_previous = False

    p = header.paragraphs[0]

    shape_xml = f'''
    <w:r {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml">
      <w:pict>
        <v:rect
          style="position:absolute;
                 left:0;
                 top:0;
                 width:595.3pt;
                 height:841.9pt;
                 z-index:-251654144;
                 mso-position-horizontal:absolute;
                 mso-position-horizontal-relative:page;
                 mso-position-vertical:absolute;
                 mso-position-vertical-relative:page"
          fillcolor="{color}"
          stroked="f">
          <v:fill color="{color}"/>
          <v:wrap type="none"/>
        </v:rect>
      </w:pict>
    </w:r>
    '''

    p._p.append(parse_xml(shape_xml))


def _convert_inline_to_page_anchor(inline, *, x_offset: int, y_offset: int):
    """Convert a picture inline into a valid behind-text page anchor."""
    required_children = {
        "extent": inline.find(qn("wp:extent")),
        "docPr": inline.find(qn("wp:docPr")),
        "cNvGraphicFramePr": inline.find(qn("wp:cNvGraphicFramePr")),
        "graphic": inline.find(qn("a:graphic")),
    }
    missing = [name for name, child in required_children.items() if child is None]
    if missing:
        raise ValueError(f"Picture inline is missing required OOXML: {', '.join(missing)}")

    anchor = OxmlElement("wp:anchor")
    for name, value in (
        ("distT", "0"),
        ("distB", "0"),
        ("distL", "0"),
        ("distR", "0"),
        ("simplePos", "0"),
        ("relativeHeight", "0"),
        ("behindDoc", "1"),
        ("locked", "0"),
        ("layoutInCell", "0"),
        ("allowOverlap", "1"),
    ):
        anchor.set(name, value)

    simple_pos = OxmlElement("wp:simplePos")
    simple_pos.set("x", "0")
    simple_pos.set("y", "0")
    anchor.append(simple_pos)

    position_h = OxmlElement("wp:positionH")
    position_h.set("relativeFrom", "page")
    horizontal_offset = OxmlElement("wp:posOffset")
    horizontal_offset.text = str(x_offset)
    position_h.append(horizontal_offset)
    anchor.append(position_h)

    position_v = OxmlElement("wp:positionV")
    position_v.set("relativeFrom", "page")
    vertical_offset = OxmlElement("wp:posOffset")
    vertical_offset.text = str(y_offset)
    position_v.append(vertical_offset)
    anchor.append(position_v)

    anchor.append(required_children["extent"])

    effect_extent = OxmlElement("wp:effectExtent")
    for side in ("l", "t", "r", "b"):
        effect_extent.set(side, "0")
    anchor.append(effect_extent)
    anchor.append(OxmlElement("wp:wrapNone"))
    anchor.append(required_children["docPr"])
    anchor.append(required_children["cNvGraphicFramePr"])
    anchor.append(required_children["graphic"])

    inline.getparent().replace(inline, anchor)
    return anchor


def set_page_background_image(section, image_path: Path):
    """Place an unmodified image full-bleed with centered cover cropping."""
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Background asset not found: {image_path}")

    page_width = int(section.page_width)
    page_height = int(section.page_height)
    if page_width <= 0 or page_height <= 0:
        raise ValueError("Section page geometry must be set before its background")

    image = Image.from_file(str(image_path))
    image_ratio = image.px_width / image.px_height
    page_ratio = page_width / page_height

    header = section.header
    header.is_linked_to_previous = False

    p = header.paragraphs[0]

    # Clear previous header contents.
    for child in list(p._p):
        p._p.remove(child)

    p.paragraph_format.space_before = 0
    p.paragraph_format.space_after = 0

    run = p.add_run()
    if image_ratio >= page_ratio:
        picture = run.add_picture(str(image_path), height=Emu(page_height))
    else:
        picture = run.add_picture(str(image_path), width=Emu(page_width))

    inline = picture._inline
    rendered_width = int(inline.extent.cx)
    rendered_height = int(inline.extent.cy)
    x_offset = (page_width - rendered_width) // 2
    y_offset = (page_height - rendered_height) // 2

    _convert_inline_to_page_anchor(
        inline,
        x_offset=x_offset,
        y_offset=y_offset,
    )

    return p


# ===========================================================================
# A4 v2: texto con la escala del paquete y formas DrawingML posicionadas
# ===========================================================================
#
# Todo se mide en px (96 dpi, como el paquete) y se convierte al escribir:
# pt = px × 0,75 para texto y EMU = px × 9525 para formas. Los colores llegan
# ya resueltos desde tokens.json (HEX sin '#'); este módulo no conoce valores
# de marca.

import re as _re

from engine import (  # noqa: E402  (bloque agregado al final del módulo)
    TypeStyle,
    px_to_emu,
    px_to_pt,
)

_NS_DECLS = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"'
)
_WPS_URI = "http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
_PIC_URI = "http://schemas.openxmlformats.org/drawingml/2006/picture"

PENDING_DATA = "[dato]"
_RICH_PATTERN = _re.compile(r"(\[dato\]|\*\*.+?\*\*)")


def _attr(value: str) -> str:
    return escape(str(value), {'"': "&quot;"})


def _hex(value: str) -> str:
    return value.strip().lstrip("#").upper()


def twips(pt: float) -> int:
    return int(round(pt * 20))


class TextSpan:
    """A run of text with its own style override (Medium emphasis, [dato])."""

    def __init__(self, text: str, *, style: TypeStyle, color: str, shade: str | None = None):
        self.text = text
        self.style = style
        self.color = color
        self.shade = shade


def run_props_xml(style: TypeStyle, color: str, shade: str | None = None) -> str:
    family = _attr(style.family)
    half_points = round(style.size_pt * 2)
    parts = [
        f'<w:rFonts w:ascii="{family}" w:hAnsi="{family}" w:cs="{family}" w:eastAsia="{family}"/>',
        # Nunca negrita: el peso sale de la familia (Light / Regular / Medium).
        "<w:b w:val=\"0\"/><w:bCs w:val=\"0\"/>",
    ]
    if style.caps:
        parts.append("<w:caps/>")
    parts.append(f'<w:color w:val="{_hex(color)}"/>')
    spacing = twips(px_to_pt(style.tracking_px))
    if spacing:
        parts.append(f'<w:spacing w:val="{spacing}"/>')
    parts.append(f'<w:sz w:val="{half_points}"/><w:szCs w:val="{half_points}"/>')
    if shade:
        parts.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{_hex(shade)}"/>')
    return "<w:rPr>" + "".join(parts) + "</w:rPr>"


def run_xml(text: str, style: TypeStyle, color: str, shade: str | None = None) -> str:
    return (
        "<w:r>"
        + run_props_xml(style, color, shade)
        + f'<w:t xml:space="preserve">{escape(text)}</w:t>'
        + "</w:r>"
    )


def rich_spans(
    text: str,
    *,
    style: TypeStyle,
    color: str,
    pending_fill: str | None,
    emphasis: TypeStyle | None = None,
) -> list[TextSpan]:
    """Split ``text`` into spans: ``[dato]`` gets the pending fill and
    ``**texto**`` goes in Medium (the only emphasis, 14_Documentos_A4.md)."""
    spans: list[TextSpan] = []
    for piece in _RICH_PATTERN.split(str(text)):
        if not piece:
            continue
        if piece == PENDING_DATA:
            spans.append(TextSpan(piece, style=style, color=color, shade=pending_fill))
        elif piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            spans.append(TextSpan(piece[2:-2], style=emphasis or style, color=color))
        else:
            spans.append(TextSpan(piece, style=style, color=color))
    return spans


def paragraph_xml(
    spans: list[TextSpan],
    *,
    line_px: float,
    before_px: float = 0,
    after_px: float = 0,
    align: str = "left",
    right_indent_px: float = 0,
    keep_next: bool = False,
    tabs: list[tuple[str, float]] | None = None,
    extra_runs: str = "",
) -> str:
    ppr = []
    if keep_next:
        ppr.append("<w:keepNext/>")
    if tabs:
        ppr.append(
            "<w:tabs>"
            + "".join(
                f'<w:tab w:val="{kind}" w:pos="{twips(px_to_pt(pos))}"/>'
                for kind, pos in tabs
            )
            + "</w:tabs>"
        )
    ppr.append(
        f'<w:spacing w:before="{twips(px_to_pt(before_px))}" '
        f'w:after="{twips(px_to_pt(after_px))}" '
        f'w:line="{twips(px_to_pt(line_px))}" w:lineRule="exact"/>'
    )
    if right_indent_px:
        ppr.append(f'<w:ind w:left="0" w:right="{twips(px_to_pt(right_indent_px))}"/>')
    ppr.append(f'<w:jc w:val="{align}"/>')
    # Marca de párrafo con el mismo estilo que el primer tramo: el alto de una
    # línea vacía no depende de los defaults del documento.
    mark = ""
    if spans:
        mark = run_props_xml(spans[0].style, spans[0].color)
    runs = "".join(run_xml(s.text, s.style, s.color, s.shade) for s in spans)
    return (
        f"<w:p {_NS_DECLS}><w:pPr>{''.join(ppr)}{mark}</w:pPr>{runs}{extra_runs}</w:p>"
    )


def append_paragraph_xml(container, xml: str):
    """Append a w:p built as XML to a python-docx container (body, header,
    footer), keeping the section properties last."""
    paragraph = container.add_paragraph()
    new = parse_xml(xml)
    paragraph._p.getparent().replace(paragraph._p, new)
    return new


# --------------------------------------------------------------------------
# Anclas DrawingML
# --------------------------------------------------------------------------


class ShapeIds:
    """Unique wp:docPr ids and z-order for one document."""

    def __init__(self):
        self._next = 1000

    def take(self) -> int:
        self._next += 1
        return self._next


def _anchor_xml(
    graphic: str,
    *,
    ids: ShapeIds,
    x_px: float,
    y_px: float,
    w_px: float,
    h_px: float,
    rel_h: str,
    rel_v: str,
    name: str,
    behind: bool = False,
) -> str:
    shape_id = ids.take()
    return (
        f"<w:r {_NS_DECLS}><w:drawing>"
        f'<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" '
        f'relativeHeight="{shape_id}" behindDoc="{1 if behind else 0}" locked="0" '
        f'layoutInCell="1" allowOverlap="1">'
        f'<wp:simplePos x="0" y="0"/>'
        f'<wp:positionH relativeFrom="{rel_h}"><wp:posOffset>{px_to_emu(x_px)}</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="{rel_v}"><wp:posOffset>{px_to_emu(y_px)}</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{px_to_emu(w_px)}" cy="{px_to_emu(h_px)}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f"<wp:wrapNone/>"
        f'<wp:docPr id="{shape_id}" name="{_attr(name)} {shape_id}"/>'
        f"<wp:cNvGraphicFramePr/>"
        f"<a:graphic>{graphic}</a:graphic>"
        f"</wp:anchor></w:drawing></w:r>"
    )


def _fill_xml(fill: str | None, alpha: float | None = None) -> str:
    if fill is None:
        return "<a:noFill/>"
    alpha_xml = f'<a:alpha val="{round(alpha * 100000)}"/>' if alpha is not None else ""
    return f'<a:solidFill><a:srgbClr val="{_hex(fill)}">{alpha_xml}</a:srgbClr></a:solidFill>'


def _gradient_xml(stops: list[str]) -> str:
    gs = "".join(
        f'<a:gs pos="{round(i * 100000 / (len(stops) - 1))}"><a:srgbClr val="{_hex(c)}"/></a:gs>'
        for i, c in enumerate(stops)
    )
    return f'<a:gradFill rotWithShape="1"><a:gsLst>{gs}</a:gsLst><a:lin ang="0" scaled="1"/></a:gradFill>'


def _line_xml(stroke: str | None, stroke_px: float, dash_px: float | None = None,
              alpha: float | None = None) -> str:
    if stroke is None:
        return "<a:ln><a:noFill/></a:ln>"
    dash = ""
    if dash_px:
        # Punteado d/d en px, expresado en milésimas de % del grosor (custDash).
        ratio = round(float(dash_px) / max(float(stroke_px), 0.1) * 100000)
        dash = f'<a:custDash><a:ds d="{ratio}" sp="{ratio}"/></a:custDash>'
    alpha_xml = f'<a:alpha val="{round(alpha * 100000)}"/>' if alpha is not None else ""
    return (
        f'<a:ln w="{px_to_emu(stroke_px)}" cap="flat"><a:solidFill><a:srgbClr val="{_hex(stroke)}">'
        f"{alpha_xml}</a:srgbClr></a:solidFill>{dash}<a:miter lim=\"800000\"/></a:ln>"
    )


def _geometry_xml(w_px: float, h_px: float, radius_px: float, geom: str | None = None,
                  adj: dict[str, int] | None = None) -> str:
    if geom:
        gds = "".join(f'<a:gd name="{k}" fmla="val {int(v)}"/>' for k, v in (adj or {}).items())
        return f'<a:prstGeom prst="{geom}"><a:avLst>{gds}</a:avLst></a:prstGeom>'
    if radius_px <= 0:
        return '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
    short = max(1e-6, min(w_px, h_px))
    adj_val = min(50000, round(radius_px / short * 100000))
    return (
        '<a:prstGeom prst="roundRect"><a:avLst>'
        f'<a:gd name="adj" fmla="val {adj_val}"/></a:avLst></a:prstGeom>'
    )


class Canvas:
    """Primitives positioned in px against one origin, emitted as anchors.

    ``rel_h``/``rel_v`` are Word's relativeFrom values: ``margin`` +
    ``paragraph`` for blocks inside a flow reservation, ``page`` + ``page``
    for page furniture (header, cover).
    """

    def __init__(self, ids: ShapeIds, *, rel_h: str = "margin", rel_v: str = "paragraph"):
        self.ids = ids
        self.rel_h = rel_h
        self.rel_v = rel_v
        self.items: list[str] = []

    def _add(self, graphic, x, y, w, h, name, behind=False):
        self.items.append(
            _anchor_xml(
                graphic, ids=self.ids, x_px=x, y_px=y, w_px=w, h_px=h,
                rel_h=self.rel_h, rel_v=self.rel_v, name=name, behind=behind,
            )
        )

    def shape(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str | None = None,
        stroke: str | None = None,
        stroke_px: float = 1,
        radius_px: float = 0,
        alpha: float | None = None,
        gradient: list[str] | None = None,
        paragraphs: list[str] | None = None,
        insets_px: tuple[float, float, float, float] = (0, 0, 0, 0),
        v_anchor: str = "t",
        name: str = "OSA forma",
        geom: str | None = None,
        adj: dict[str, int] | None = None,
        dash_px: float | None = None,
        flip_h: bool = False,
        flip_v: bool = False,
    ):
        fill_xml = _gradient_xml(gradient) if gradient else _fill_xml(fill, alpha)
        txbx = ""
        if paragraphs:
            txbx = "<wps:txbx><w:txbxContent>" + "".join(paragraphs) + "</w:txbxContent></wps:txbx>"
        left, top, right, bottom = (px_to_emu(v) for v in insets_px)
        flips = (' flipH="1"' if flip_h else "") + (' flipV="1"' if flip_v else "")
        graphic = (
            f'<a:graphicData uri="{_WPS_URI}"><wps:wsp>'
            f"<wps:cNvSpPr/>"
            f"<wps:spPr>"
            f'<a:xfrm{flips}><a:off x="0" y="0"/><a:ext cx="{px_to_emu(w)}" cy="{px_to_emu(h)}"/></a:xfrm>'
            f"{_geometry_xml(w, h, radius_px, geom, adj)}{fill_xml}{_line_xml(stroke, stroke_px, dash_px)}"
            f"</wps:spPr>"
            f"{txbx}"
            f'<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="{left}" tIns="{top}" '
            f'rIns="{right}" bIns="{bottom}" anchor="{v_anchor}" anchorCtr="0" upright="1">'
            f"<a:noAutofit/></wps:bodyPr>"
            f"</wps:wsp></a:graphicData>"
        )
        self._add(graphic, x, y, w, h, name)

    def rect(self, x, y, w, h, color: str, *, name: str = "OSA trazo"):
        """Solid axis-aligned stroke drawn as a filled rectangle (crisper
        than a line shape for 1-3 px rules)."""
        self.shape(x, y, max(w, 0.01), max(h, 0.01), fill=color, name=name)

    def line(self, x1, y1, x2, y2, color: str, *, width_px: float = 1,
             dash_px: float | None = None, name: str = "OSA línea"):
        """Straight line from (x1, y1) to (x2, y2); dashed if ``dash_px``."""
        x, y = min(x1, x2), min(y1, y2)
        w, h = abs(x2 - x1), abs(y2 - y1)
        flip_v = (x2 >= x1) != (y2 >= y1)
        self.shape(x, y, w, h, stroke=color, stroke_px=width_px, geom="line",
                   dash_px=dash_px, flip_v=flip_v, name=name)

    def ellipse(self, x, y, w, h, *, fill=None, stroke=None, stroke_px=1, name="OSA nodo"):
        self.shape(x, y, w, h, fill=fill, stroke=stroke, stroke_px=stroke_px,
                   geom="ellipse", name=name)

    def text(self, x, y, w, h, paragraphs: list[str], *, v_anchor="t", name="OSA texto"):
        self.shape(x, y, w, h, paragraphs=paragraphs, v_anchor=v_anchor, name=name)

    def image(
        self,
        part,
        path: Path,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        flip_h: bool = False,
        behind: bool = False,
        name: str = "OSA imagen",
    ):
        r_id, _ = part.get_or_add_image(str(path))
        flip = ' flipH="1"' if flip_h else ""
        graphic = (
            f'<a:graphicData uri="{_PIC_URI}"><pic:pic>'
            f'<pic:nvPicPr><pic:cNvPr id="0" name="{_attr(Path(path).name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{r_id}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm{flip}><a:off x="0" y="0"/><a:ext cx="{px_to_emu(w)}" cy="{px_to_emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f"</pic:pic></a:graphicData>"
        )
        self._add(graphic, x, y, w, h, name, behind=behind)

    def runs_xml(self) -> str:
        return "".join(self.items)


def add_reserved_block(container, canvas: Canvas, *, height_px: float, keep_next: bool = False):
    """A paragraph of exact height ``height_px`` that hosts ``canvas``.

    The anchors are positioned against this paragraph (rel_v="paragraph"),
    so the visual block and the space it takes in the flow move together.
    """
    if height_px <= 0:
        raise ValueError("Reserved block height must be positive")
    keep = "<w:keepNext/>" if keep_next else ""
    xml = (
        f"<w:p {_NS_DECLS}><w:pPr>{keep}"
        f'<w:spacing w:before="0" w:after="0" w:line="{twips(px_to_pt(height_px))}" w:lineRule="exact"/>'
        f"<w:rPr><w:sz w:val=\"2\"/><w:szCs w:val=\"2\"/></w:rPr>"
        f"</w:pPr>{canvas.runs_xml()}</w:p>"
    )
    return append_paragraph_xml(container, xml)


def append_canvas_to_paragraph(p_element, canvas: Canvas) -> None:
    """Add page-anchored furniture to an existing paragraph (first of page)."""
    for item in canvas.items:
        p_element.append(parse_xml(item))
