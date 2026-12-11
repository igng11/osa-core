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


# ---------------------------------------------------------------------------
# Escala tipográfica A4 (tokens.json#type, grupo "Documento A4")
# ---------------------------------------------------------------------------
#
# Las medidas del paquete están en px a 96 dpi; Word trabaja en pt
# (pt = px × 0,75) y en EMU (1 px = 9525 EMU). Los valores de cada estilo
# (tamaño, interlineado, peso, tracking) se leen de tokens.json; el engine
# solo sabe qué token corresponde a cada estilo.

PT_PER_PX = 0.75
EMU_PER_PX = 9525

# Estilo del engine -> nombre del estilo en tokens.json#type.groups[].styles.
A4_TYPE_STYLES = {
    "display": "a4-display",
    "h1": "a4-h1",
    "h2": "a4-h2",
    "h3": "a4-h3",
    "titulo_tarjeta": "a4-titulo-tarjeta",
    "cuerpo": "a4-cuerpo",
    "label": "a4-label",
    "dato": "a4-dato-eje",
    "cifra": "a4-cifra",
    "cifra_serie": "a4-cifra-serie",
    "numero": "tarjeta-numero-a4",
}

# Estilos que el paquete define en MAYÚSCULAS (label). Se aplican con
# w:caps para que el texto fuente siga editable tal como se escribió.
_CAPS_STYLES = {"label"}


def px_to_pt(px: float) -> float:
    return float(px) * PT_PER_PX


def px_to_emu(px: float) -> int:
    return int(round(float(px) * EMU_PER_PX))


def parse_px(value: Any) -> float:
    """'72px' -> 72.0. Bare numbers are taken as px."""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text.endswith("px"):
        text = text[:-2]
    return float(text)


def parse_em(value: Any) -> float:
    """'-0.05em' -> -0.05; None/'' -> 0.0. Percentages ('8%') are accepted."""
    if value in (None, ""):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text.endswith("em"):
        return float(text[:-2])
    if text.endswith("%"):
        return float(text[:-1]) / 100
    raise ValueError(f"Tracking must be expressed in em: {value}")


class TypeStyle:
    """One style of the A4 scale, resolved to a font family per weight."""

    def __init__(
        self,
        *,
        key: str,
        token: str,
        size_px: float,
        line_height: float,
        weight: int,
        tracking_em: float,
        family: str,
        font_path: Path,
        caps: bool,
    ):
        self.key = key
        self.token = token
        self.size_px = float(size_px)
        self.line_height = float(line_height)
        self.weight = int(weight)
        self.tracking_em = float(tracking_em)
        self.family = family
        self.font_path = Path(font_path)
        self.caps = bool(caps)

    @property
    def size_pt(self) -> float:
        return px_to_pt(self.size_px)

    @property
    def line_px(self) -> float:
        return self.size_px * self.line_height

    @property
    def tracking_px(self) -> float:
        return self.size_px * self.tracking_em

    def with_size(self, size_px: float, line_height: float | None = None) -> "TypeStyle":
        return TypeStyle(
            key=self.key,
            token=self.token,
            size_px=size_px,
            line_height=self.line_height if line_height is None else line_height,
            weight=self.weight,
            tracking_em=self.tracking_em,
            family=self.family,
            font_path=self.font_path,
            caps=self.caps,
        )

    def with_weight(self, weight: int, config: dict[str, Any]) -> "TypeStyle":
        family, path = font_for_weight(config, weight)
        return TypeStyle(
            key=self.key,
            token=self.token,
            size_px=self.size_px,
            line_height=self.line_height,
            weight=weight,
            tracking_em=self.tracking_em,
            family=family,
            font_path=path,
            caps=self.caps,
        )

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return (
            f"TypeStyle({self.key}: {self.family} {self.size_px:g}px/"
            f"{self.line_height:g} {self.tracking_em:+g}em)"
        )


def get_font_files(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Font files declared in typography.sans.files (one family per weight)."""
    try:
        files = config["typography"]["sans"]["files"]
    except (KeyError, TypeError) as exc:
        raise KeyError("osa-config.yml is missing typography.sans.files") from exc
    if not files:
        raise ValueError("typography.sans.files is empty")
    return files


def font_for_weight(config: dict[str, Any], weight: int) -> tuple[str, Path]:
    """Return (family name, TTF path) for a weight. Never a bold slot."""
    for entry in get_font_files(config):
        if int(entry["weight"]) == int(weight):
            if entry.get("bold", False):
                raise ValueError("OSA never uses a bold slot: one family per weight")
            return entry["menu_name"], resolve_config_path(config, entry["path"])
    raise ValueError(f"No font file declared for weight {weight}")


def _token_type_styles(tokens: dict[str, Any]) -> dict[str, dict[str, Any]]:
    styles: dict[str, dict[str, Any]] = {}
    for group in tokens.get("type", {}).get("groups", []):
        for style in group.get("styles", []):
            if isinstance(style, dict) and "name" in style:
                styles[style["name"]] = dict(style)
    return styles


def load_type_styles(config: dict[str, Any]) -> dict[str, TypeStyle]:
    """A4 scale from tokens.json, with typography.style_overrides applied.

    ``style_overrides`` (osa-config.yml) only carries adjustments the design
    system already approved but has not published in tokens.json yet.
    """
    token_styles = _token_type_styles(load_identity_tokens(config))
    overrides = config.get("typography", {}).get("style_overrides", {}) or {}

    styles: dict[str, TypeStyle] = {}
    for key, token_name in A4_TYPE_STYLES.items():
        if token_name not in token_styles:
            raise KeyError(f"tokens.json has no type style '{token_name}'")
        raw = dict(token_styles[token_name])
        raw.update(overrides.get(token_name, {}) or {})
        weight = int(raw.get("fontWeight", 400))
        family, path = font_for_weight(config, weight)
        styles[key] = TypeStyle(
            key=key,
            token=token_name,
            size_px=parse_px(raw["fontSize"]),
            line_height=float(raw.get("lineHeight", 1.2)),
            weight=weight,
            tracking_em=parse_em(raw.get("letterSpacing")),
            family=family,
            font_path=path,
            caps=key in _CAPS_STYLES,
        )
    return styles


def get_token_group(config: dict[str, Any], group: str) -> dict[str, str]:
    """name -> value for a tokens.json group with a ``tokens`` list."""
    tokens = load_identity_tokens(config)
    return {
        t["name"]: t["value"]
        for t in tokens.get(group, {}).get("tokens", [])
        if isinstance(t, dict) and "name" in t and "value" in t
    }


def get_token_entry(config: dict[str, Any], group: str, name: str) -> dict[str, Any]:
    """Full token (value, usage...) of a tokens.json group with a ``tokens`` list."""
    tokens = load_identity_tokens(config)
    for t in tokens.get(group, {}).get("tokens", []):
        if isinstance(t, dict) and t.get("name") == name:
            return t
    raise KeyError(f"tokens.json#{group} has no token '{name}'")


def get_token_shares(config: dict[str, Any], group: str, name: str) -> list[float]:
    """Split published in a token note as 'NN/NN/NN' (e.g. the eje line
    '40/30/30'), as fractions. Falls back to the note of the slides token of
    the same family when the A4 one only says 'mismo reparto'."""
    import re

    entry = get_token_entry(config, group, name)
    match = re.search(r"(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", str(entry.get("usage", "")))
    if not match:
        match = re.findall(r"(\d+)\s*%", str(entry.get("usage", "")))
        parts = [float(m) for m in match]
    else:
        parts = [float(m) for m in match.groups()]
    if len(parts) < 2:
        raise ValueError(f"Token '{name}' does not publish a split (NN/NN/NN)")
    total = sum(parts)
    return [p / total for p in parts]


def get_token_px(config: dict[str, Any], group: str, name: str) -> float:
    values = get_token_group(config, group)
    if name not in values:
        raise KeyError(f"tokens.json#{group} has no token '{name}'")
    return parse_px(values[name])


def get_gradient_stops(config: dict[str, Any], name: str) -> list[str]:
    """HEX stops of a tokens.json#degradado linear-gradient, in order."""
    import re

    values = get_token_group(config, "degradado")
    if name not in values:
        raise KeyError(f"tokens.json#degradado has no token '{name}'")
    stops = re.findall(r"#[0-9A-Fa-f]{6}", values[name])
    if len(stops) < 2:
        raise ValueError(f"Gradient token '{name}' has fewer than two stops")
    return [clean_hex(s) for s in stops]


# ---------------------------------------------------------------------------
# Medición de texto (Pillow, con las mismas TTF que se embeben)
# ---------------------------------------------------------------------------

_FONT_CACHE: dict[str, Any] = {}
_MEASURE_SIZE = 200


def _pil_font(path: Path):
    from PIL import ImageFont

    key = str(path)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(key, _MEASURE_SIZE)
    return _FONT_CACHE[key]


def text_width_px(text: str, style: TypeStyle) -> float:
    """Advance width in px, tracking included (Word adds it per character)."""
    if not text:
        return 0.0
    if style.caps:
        text = text.upper()
    font = _pil_font(style.font_path)
    width = font.getlength(text) * style.size_px / _MEASURE_SIZE
    return width + style.tracking_px * len(text)


# Word and Pillow do not break lines identically; measuring against a
# slightly narrower box keeps the estimate on the safe side (never fewer
# lines than Word).
_WRAP_SAFETY = 0.97


def wrap_lines(text: str, style: TypeStyle, width_px: float) -> list[str]:
    """Greedy word wrap, as Word does, against ``width_px``."""
    if width_px <= 0:
        raise ValueError("Text width must be positive")
    limit = width_px * _WRAP_SAFETY
    lines: list[str] = []
    for logical in str(text).split("\n"):
        words = logical.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if text_width_px(candidate, style) <= limit:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def box_width_px(text: str, style: TypeStyle, width_px: float) -> float:
    """Width for a text box: ``width_px`` unless one word is longer than
    that, in which case Word would split the word; the box then grows just
    enough to keep the word whole (exact advance, see ``overflowing_word``)."""
    longest = max((word_width_px(w, style) for w in str(text).split()), default=0.0)
    return max(float(width_px), longest + 2)


def word_width_px(word: str, style: TypeStyle) -> float:
    """Advance of a single word without the tracking after its last letter
    (it is space after the word, not ink). A lone word is never wrapped by
    Word unless it is wider than the line, so it is measured exactly, without
    the safety factor used for multi-word wrapping."""
    word = str(word)
    if not word:
        return 0.0
    return text_width_px(word, style) - style.tracking_px


def overflowing_word(
    text: str, style: TypeStyle, width_px: float, allowance_px: float = 0.0
) -> str | None:
    """First word that does not fit whole in ``width_px`` + ``allowance_px``
    (None if all fit). ``allowance_px`` is the part of the padding a long
    word may take (see plan_builder.WORD_PADDING_SHARE)."""
    for word in str(text).split():
        if word_width_px(word, style) + 2 > float(width_px) + float(allowance_px):
            return word
    return None


def text_height_px(text: str, style: TypeStyle, width_px: float) -> float:
    return len(wrap_lines(text, style, width_px)) * style.line_px


# ---------------------------------------------------------------------------
# Incrustación de fuentes (ECMA-376 Parte 1, §17.8.1 y §17.8.3.3)
# ---------------------------------------------------------------------------


def _ttf_tables(data: bytes) -> dict[str, tuple[int, int]]:
    import struct

    num_tables = struct.unpack(">H", data[4:6])[0]
    tables = {}
    for i in range(num_tables):
        rec = data[12 + 16 * i : 28 + 16 * i]
        tag = rec[:4].decode("latin-1")
        _, offset, length = struct.unpack(">III", rec[4:16])
        tables[tag] = (offset, length)
    return tables


def read_ttf_info(path: Path) -> dict[str, Any]:
    """Family name (name table), PANOSE and signature of a TrueType file.

    Word matches embedded fonts by the family name of the name table
    (nameID 16, else nameID 1), so this is what the runs must use.
    """
    import struct

    data = Path(path).read_bytes()
    if data[:4] not in (b"\x00\x01\x00\x00", b"true"):
        raise ValueError(f"{Path(path).name} is not a TrueType font (glyf)")
    tables = _ttf_tables(data)
    if "glyf" not in tables:
        raise ValueError(f"{Path(path).name} has no glyf table")

    names: dict[int, str] = {}
    offset, _ = tables["name"]
    _, count, string_offset = struct.unpack(">HHH", data[offset : offset + 6])
    for i in range(count):
        rec = data[offset + 6 + 12 * i : offset + 18 + 12 * i]
        platform, encoding, _lang, name_id, length, str_off = struct.unpack(">HHHHHH", rec)
        if platform == 3 and encoding in (0, 1) and name_id in (1, 2, 16):
            start = offset + string_offset + str_off
            names.setdefault(name_id, data[start : start + length].decode("utf-16-be"))

    os2, _ = tables["OS/2"]
    fs_type = struct.unpack(">H", data[os2 + 8 : os2 + 10])[0]
    panose = data[os2 + 32 : os2 + 42].hex().upper()
    usb = struct.unpack(">IIII", data[os2 + 42 : os2 + 58])
    csb = struct.unpack(">II", data[os2 + 78 : os2 + 86])
    weight = struct.unpack(">H", data[os2 + 4 : os2 + 6])[0]

    return {
        "family": names.get(16) or names.get(1),
        "subfamily": names.get(2),
        "fs_type": fs_type,
        "weight": weight,
        "panose": panose,
        "usb": [f"{v:08X}" for v in usb],
        "csb": [f"{v:08X}" for v in csb],
    }


def obfuscate_font(data: bytes, font_key: str) -> bytes:
    """XOR the first 32 bytes with the GUID key in reverse byte order."""
    guid = font_key.strip("{}").replace("-", "")
    key = bytes.fromhex(guid)[::-1]
    if len(key) != 16:
        raise ValueError(f"Invalid font key: {font_key}")
    head = bytes(b ^ key[i % 16] for i, b in enumerate(data[:32]))
    return head + data[32:]


_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_FONT_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.obfuscatedFont"

# Orden de los hijos de w:settings que pueden preceder a embedTrueTypeFonts
# (CT_Settings, ECMA-376 §17.15.1.78).
_SETTINGS_BEFORE_EMBED = {
    "writeProtection", "view", "zoom", "removePersonalInformation",
    "removeDateAndTime", "doNotDisplayPageBoundaries", "displayBackgroundShape",
    "printPostScriptOverText", "printFractionalCharacterWidth", "printFormsData",
}


def embed_fonts(document, config: dict[str, Any]) -> list[dict[str, str]]:
    """Embed every TTF of typography.sans.files in the DOCX.

    Each weight is its own family (Inter Light / Inter / Inter Medium), so
    each one is embedded as ``w:embedRegular`` of its family. Fails if the
    name table does not carry the family name the runs use: Word would then
    silently fall back to another typeface.
    """
    import uuid

    from lxml import etree
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.opc.packuri import PackURI
    from docx.opc.part import Part

    font_table = next(
        (
            rel.target_part
            for rel in document.part.rels.values()
            if rel.reltype == RT.FONT_TABLE
        ),
        None,
    )
    if font_table is None:
        raise ValueError("The DOCX template has no fontTable part")

    root = etree.fromstring(font_table.blob)
    w = f"{{{_W_NS}}}"
    r = f"{{{_R_NS}}}"
    embedded = []

    for index, entry in enumerate(get_font_files(config), start=1):
        path = resolve_config_path(config, entry["path"])
        if not path.is_file():
            raise FileNotFoundError(f"Font file not found: {path}")
        info = read_ttf_info(path)
        family = entry["menu_name"]
        if info["family"] != family:
            raise ValueError(
                f"{path.name}: the name table says family '{info['family']}' "
                f"but osa-config declares '{family}'. Word would not use it."
            )
        if info["fs_type"] & 0x0002:
            raise ValueError(f"{path.name} does not allow embedding (fsType)")

        font_key = "{" + str(uuid.uuid4()).upper() + "}"
        partname = PackURI(f"/word/fonts/osa-font{index}.odttf")
        font_part = Part(
            partname,
            _FONT_CONTENT_TYPE,
            obfuscate_font(path.read_bytes(), font_key),
            document.part.package,
        )
        r_id = font_table.relate_to(font_part, RT.FONT)

        for old in root.findall(f"{w}font"):
            if old.get(f"{w}name") == family:
                root.remove(old)
        font = etree.SubElement(root, f"{w}font")
        font.set(f"{w}name", family)
        etree.SubElement(font, f"{w}panose1").set(f"{w}val", info["panose"])
        etree.SubElement(font, f"{w}charset").set(f"{w}val", "00")
        etree.SubElement(font, f"{w}family").set(f"{w}val", "swiss")
        etree.SubElement(font, f"{w}pitch").set(f"{w}val", "variable")
        sig = etree.SubElement(font, f"{w}sig")
        for i, value in enumerate(info["usb"]):
            sig.set(f"{w}usb{i}", value)
        for i, value in enumerate(info["csb"]):
            sig.set(f"{w}csb{i}", value)
        embed = etree.SubElement(font, f"{w}embedRegular")
        embed.set(f"{r}id", r_id)
        embed.set(f"{w}fontKey", font_key)
        embedded.append({"family": family, "part": str(partname), "key": font_key})

    font_table._blob = etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone=True
    )

    settings = document.settings.element
    if settings.find(qn("w:embedTrueTypeFonts")) is None:
        flag = OxmlElement("w:embedTrueTypeFonts")
        position = 0
        for i, child in enumerate(settings):
            local = child.tag.split("}")[-1]
            if local in _SETTINGS_BEFORE_EMBED:
                position = i + 1
        settings.insert(position, flag)

    return embedded


def set_document_defaults(document, config: dict[str, Any], body: TypeStyle) -> None:
    """docDefaults in Inter (cuerpo) with no inherited spacing."""
    styles = document.styles.element
    doc_defaults = styles.find(qn("w:docDefaults"))
    rpr = doc_defaults.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    fonts = rpr.find(qn("w:rFonts"))
    for attr in list(fonts.attrib):
        del fonts.attrib[attr]
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), body.family)
    half_points = str(round(body.size_pt * 2))
    rpr.find(qn("w:sz")).set(qn("w:val"), half_points)
    rpr.find(qn("w:szCs")).set(qn("w:val"), half_points)
    lang = rpr.find(qn("w:lang"))
    if lang is not None:
        lang.set(qn("w:val"), "es-AR")
    ppr = doc_defaults.find(qn("w:pPrDefault")).find(qn("w:pPr"))
    spacing = ppr.find(qn("w:spacing"))
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), "240")
    spacing.set(qn("w:lineRule"), "auto")
