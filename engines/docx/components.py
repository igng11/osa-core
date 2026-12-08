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
):
    return add_text(
        container,
        text,
        family=family,
        size=size,
        color=color,
        line_height=line_height,
        # OSA titulares: Regular 400, nunca bold (01_Sistema.md).
        bold=False,
        spacing_pt=-0.3,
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
