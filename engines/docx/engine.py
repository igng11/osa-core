from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


def load_osa_config(config_source: Path) -> dict[str, Any]:
    """Load OSA configuration from an explicit file or a legacy root path."""
    config_source = Path(config_source).resolve()

    if config_source.is_file():
        config_path = config_source
    else:
        candidates = (
            config_source / "osa-config.yml",
            config_source / "design-system" / "osa-config.yml",
        )
        config_path = next((path for path in candidates if path.is_file()), candidates[-1])

    if not config_path.exists():
        raise FileNotFoundError(f"OSA config not found: {config_path}")

    with config_path.open("r", encoding="utf-8-sig") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError(f"OSA config must be a YAML mapping: {config_path}")

    # Paths inside osa-config.yml are relative to the folder that holds it
    # (design-system/). Kept on the mapping so the identity (tokens.json,
    # assets, fonts) can be resolved without copying values into the config.
    config["_base_dir"] = str(config_path.parent)

    return config


def get_base_dir(config: dict[str, Any]) -> Path:
    return Path(config["_base_dir"])


def resolve_config_path(config: dict[str, Any], rel_path: str) -> Path:
    return (get_base_dir(config) / rel_path).resolve()


def load_identity_tokens(config: dict[str, Any]) -> dict[str, Any]:
    """Load the OSA identity tokens.json declared in identity.tokens."""
    try:
        rel = config["identity"]["tokens"]
    except KeyError as exc:
        raise KeyError("osa-config.yml is missing identity.tokens") from exc

    path = resolve_config_path(config, rel)
    if not path.is_file():
        raise FileNotFoundError(f"OSA identity tokens not found: {path}")

    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def clean_hex(value: str) -> str:
    value = value.strip().lstrip("#")

    if len(value) != 6:
        raise ValueError(f"Expected 6-digit HEX color, got: {value}")

    return value.upper()


def rgb(hex_value: str) -> RGBColor:
    return RGBColor.from_string(clean_hex(hex_value))


def get_document_format(config: dict[str, Any]) -> dict[str, Any]:
    try:
        return config["formats"]["document"]
    except KeyError as exc:
        raise KeyError("osa-config.yml is missing formats.document") from exc


def apply_document_geometry(section, config: dict[str, Any]) -> None:
    fmt = get_document_format(config)

    size = fmt.get("default_size", "A4").upper()
    orientation = fmt.get("default_orientation", "portrait").lower()

    if size == "A4":
        width_mm, height_mm = 210, 297
    elif size == "LETTER":
        width_mm, height_mm = 215.9, 279.4
    else:
        raise ValueError(f"Unsupported document size: {size}")

    if orientation == "landscape":
        width_mm, height_mm = height_mm, width_mm
    elif orientation != "portrait":
        raise ValueError(f"Unsupported orientation: {orientation}")

    section.page_width = Mm(width_mm)
    section.page_height = Mm(height_mm)

    margins = fmt.get(
        "default_margins_mm",
        {"top": 18, "right": 18, "bottom": 18, "left": 18},
    )

    section.top_margin = Mm(margins["top"])
    section.right_margin = Mm(margins["right"])
    section.bottom_margin = Mm(margins["bottom"])
    section.left_margin = Mm(margins["left"])


def set_run_font(
    run,
    *,
    family: str,
    size_pt: float,
    color: str,
    bold: bool = False,
    italic: bool = False,
    spacing_pt: float | None = None,
):
    run.font.name = family

    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts

    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)

    fonts.set(qn("w:ascii"), family)
    fonts.set(qn("w:hAnsi"), family)
    fonts.set(qn("w:cs"), family)
    fonts.set(qn("w:eastAsia"), family)

    run.font.size = Pt(size_pt)
    run.font.color.rgb = rgb(color)
    run.bold = bold
    run.italic = italic

    if spacing_pt is not None:
        spacing = rpr.find(qn("w:spacing"))

        if spacing is None:
            spacing = OxmlElement("w:spacing")
            rpr.append(spacing)

        spacing.set(qn("w:val"), str(round(spacing_pt * 20)))


def set_paragraph(
    paragraph,
    *,
    before: float = 0,
    after: float = 0,
    line_height: float | None = None,
    font_size: float | None = None,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    keep_next: bool = False,
):
    pf = paragraph.paragraph_format

    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = keep_next
    paragraph.alignment = align

    if line_height is not None:
        if font_size is None:
            raise ValueError("font_size is required when line_height is used")

        pf.line_spacing = Pt(font_size * line_height)


def add_text(
    container,
    text: str,
    *,
    family: str,
    size: float,
    color: str,
    line_height: float,
    bold: bool = False,
    italic: bool = False,
    spacing_pt: float | None = None,
    before: float = 0,
    after: float = 0,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    keep_next: bool = False,
):
    p = container.add_paragraph()

    set_paragraph(
        p,
        before=before,
        after=after,
        line_height=line_height,
        font_size=size,
        align=align,
        keep_next=keep_next,
    )

    r = p.add_run(text)

    set_run_font(
        r,
        family=family,
        size_pt=size,
        color=color,
        bold=bold,
        italic=italic,
        spacing_pt=spacing_pt,
    )

    return p


def clear_paragraph(paragraph):
    for child in list(paragraph._p):
        paragraph._p.remove(child)


def get_typography(config: dict[str, Any]) -> dict[str, Any]:
    return config["typography"]


def get_colors(config: dict[str, Any]) -> dict[str, str]:
    """Return colors read from the identity package, never from the config.

    The result has every token by its own name (``navy``, ``linea``...) plus
    every semantic role declared in identity.color_roles (``title``,
    ``card``...) resolved to that token's value.
    """
    tokens = load_identity_tokens(config)
    by_name = {
        t["name"]: t["value"]
        for t in tokens.get("color", {}).get("tokens", [])
        if isinstance(t, dict) and "name" in t and "value" in t
    }

    colors = dict(by_name)
    for role, token_name in config.get("identity", {}).get("color_roles", {}).items():
        if token_name not in by_name:
            raise KeyError(
                f"identity.color_roles.{role} points to unknown token '{token_name}'"
            )
        colors[role] = by_name[token_name]

    return colors


def get_asset_path(config: dict[str, Any], ref: str) -> Path:
    """Resolve a ``category.key`` asset reference against config.assets."""
    parts = str(ref).split(".")
    if len(parts) != 2:
        raise ValueError(f"Asset reference must use category.key syntax: {ref}")
    category, key = parts
    try:
        rel = config["assets"][category][key]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Unknown OSA asset: {ref}") from exc
    return resolve_config_path(config, rel)
