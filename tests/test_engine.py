from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

import yaml
from docx import Document
from docx.oxml.ns import qn

REPO_ROOT = Path(__file__).resolve().parents[1]
ENGINE_DIR = REPO_ROOT / "engines" / "docx"
sys.path.insert(0, str(ENGINE_DIR))

from components import (
    _CARD_FLOW_GAP_PT,
    _CARD_SAFE_AREA_AFTER_PT,
    _CARD_TITLE_LINE_HEIGHT,
    _CARD_TITLE_SIZE_PT,
    _FLOATING_VISUAL_HOST_HEIGHT_PT,
    _PILL_HORIZONTAL_PADDING_PT,
    _PILL_LAYOUT_GAP_BEFORE_PT,
    _PILL_SAFE_AREA_AFTER_PT,
    _PILL_VERTICAL_PADDING_PT,
    _VML_DEFAULT_STROKE_WEIGHT_PT,
)
from plan_builder import OsaPlanBuilder


CONFIG = REPO_ROOT / "design-system" / "osa-config.yml"
PROJECT = REPO_ROOT
PLAN = Path(__file__).resolve().parent / "fixtures" / "document-plan.yml"


def load_config() -> dict:
    with CONFIG.open("r", encoding="utf-8-sig") as f:
        return yaml.safe_load(f)


def token_values() -> dict:
    """Token name -> HEX, read from the identity package (never hardcoded)."""
    config = load_config()
    tokens_path = CONFIG.parent / config["identity"]["tokens"]
    with tokens_path.open("r", encoding="utf-8-sig") as f:
        tokens = json.load(f)
    return {t["name"]: t["value"] for t in tokens["color"]["tokens"]}


def role_value(role: str) -> str:
    """Semantic role -> HEX via identity.color_roles + tokens.json."""
    token_name = load_config()["identity"]["color_roles"][role]
    return token_values()[token_name]


def hex6(value: str) -> str:
    return value.lstrip("#").upper()


def make_builder(plan: dict) -> OsaPlanBuilder:
    builder = OsaPlanBuilder(PROJECT, PLAN, CONFIG)
    builder.plan = deepcopy(plan)
    return builder


def white_page(*blocks: dict) -> dict:
    return {
        "background": {"type": "color", "value": "page"},
        "blocks": list(blocks),
    }


def three_page_plan() -> dict:
    return {
        "document": {"size": "A4", "orientation": "portrait"},
        "pages": [
            white_page(
                {"type": "heading", "text": "Página 1"},
                {"type": "body", "text": "Prueba de contenido OSA."},
            ),
            white_page(
                {"type": "heading", "text": "Página 2"},
                {
                    "type": "card",
                    "title": "Card segura & válida",
                    "body": "Caracteres XML: <, > y &.",
                },
            ),
            white_page(
                {"type": "heading", "text": "Página 3"},
                {"type": "body", "text": "Fin de la prueba."},
            ),
        ],
    }


class OsaPlanBuilderTests(unittest.TestCase):
    def test_a4_white_is_valid(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page({"type": "heading", "text": "A4 blanco"})],
            }
        )

        section = builder.build().sections[0]
        self.assertEqual(round(section.page_width.mm, 1), 210.0)
        self.assertEqual(round(section.page_height.mm, 1), 297.0)

    def test_fixture_plan_builds_with_contract(self):
        builder = OsaPlanBuilder(PROJECT, PLAN, CONFIG)
        document = builder.build()
        self.assertEqual(len(document.sections), 2)

    def test_non_page_solid_background_is_rejected(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    {"background": {"type": "color", "value": "navy"}, "blocks": []}
                ],
            }
        )
        with self.assertRaisesRegex(ValueError, "navy.*forbidden"):
            builder.build()

    def test_image_background_is_rejected(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    {
                        "background": {"type": "asset", "value": "logo.sello_navy_png"},
                        "blocks": [],
                    }
                ],
            }
        )
        with self.assertRaisesRegex(ValueError, "Unsupported background type: asset"):
            builder.build()

    def test_page_background_color_comes_from_tokens(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page()],
            }
        )
        header = builder.build().sections[0].header
        rects = header._element.xpath(
            ".//*[local-name()='rect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )
        self.assertEqual(len(rects), 1)
        self.assertEqual(hex6(rects[0].get("fillcolor")), hex6(role_value("page")))

    def test_unknown_or_literal_colors_are_rejected(self):
        for color in ("black", "#1E2B35", "accent"):
            with self.subTest(color=color):
                builder = make_builder(
                    {
                        "document": {"size": "A4", "orientation": "portrait"},
                        "pages": [
                            white_page({"type": "heading", "text": "X", "color": color})
                        ],
                    }
                )
                with self.assertRaisesRegex(ValueError, "Unknown OSA color"):
                    builder.build()

    def test_roles_and_token_names_resolve_from_tokens_json(self):
        tokens = token_values()
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {"type": "heading", "text": "Tono 1"},
                        {"type": "heading", "text": "Tono 2", "color": "title_second_tone"},
                        {"type": "body", "text": "Cuerpo"},
                        {"type": "body", "text": "Secundario", "color": "secondary"},
                        {"type": "body", "text": "Token", "color": "celeste"},
                    )
                ],
            }
        )
        document = builder.build()
        colors = {
            p.text: hex6(str(p.runs[0].font.color.rgb)) for p in document.paragraphs
        }
        self.assertEqual(colors["Tono 1"], hex6(role_value("title")))
        self.assertEqual(colors["Tono 2"], hex6(role_value("title_second_tone")))
        self.assertEqual(colors["Cuerpo"], hex6(role_value("body")))
        self.assertEqual(colors["Secundario"], hex6(role_value("secondary")))
        self.assertEqual(colors["Token"], hex6(tokens["celeste"]))

    def test_headings_are_never_bold(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page({"type": "heading", "text": "Titular"})],
            }
        )
        paragraph = builder.build().paragraphs[0]
        self.assertFalse(paragraph.runs[0].bold)

    def test_default_logo_is_sello_navy_png(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page({"type": "logo"})],
            }
        )
        document = builder.build()
        blips = document._element.xpath(".//a:blip")
        self.assertEqual(len(blips), 1)
        embedded = document.part.related_parts[blips[0].get(qn("r:embed"))]
        source = CONFIG.parent / load_config()["assets"]["logo"]["sello_navy_png"]
        self.assertEqual(embedded.blob, source.read_bytes())
        extent = document._element.xpath(".//wp:inline/wp:extent")[0]
        self.assertAlmostEqual(int(extent.get("cx")) / 36000, 12.7, places=1)

    def test_deck_geometry_is_rejected(self):
        geometries = (
            {"canvas": [1920, 1080], "aspect_ratio": "16:9"},
            {"size": "1920x1080"},
            {"deck": {"canvas": [1920, 1080]}},
        )
        for geometry in geometries:
            with self.subTest(geometry=geometry):
                builder = make_builder({"document": geometry, "pages": [white_page()]})
                with self.assertRaisesRegex(ValueError, "Deck geometry is forbidden"):
                    builder.build()

    def test_rounded_card_grows_to_fit_long_content(self):
        long_placeholder = (
            "[NEEDS CONTENT: descripción extensa, alcance detallado, entregables, "
            "responsabilidades, condiciones y resultado esperado todavía pendientes "
            "de validación con el cliente y el partner]"
        )
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {
                            "type": "card",
                            "title": "Card con contenido variable",
                            "body": long_placeholder,
                            "width_pt": 470,
                            "height_pt": 62,
                            "radius_percent": 12,
                        }
                    )
                ],
            }
        )
        document = builder.build()

        textboxes = document._element.xpath(
            ".//*[local-name()='textbox' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )
        self.assertEqual(len(textboxes), 1)
        textbox = textboxes[0]
        self.assertIn("mso-fit-shape-to-text:t", textbox.get("style"))
        self.assertEqual(textbox.get("inset"), "16pt,14pt,16pt,14pt")

        rounded_shape = document._element.xpath(
            ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )[0]
        height_match = re.search(r"height:([0-9.]+)pt", rounded_shape.get("style"))
        self.assertIsNotNone(height_match)
        self.assertGreater(float(height_match.group(1)), 62)
        self.assertEqual(rounded_shape.get("arcsize"), "12%")

        visible_text = "".join(node.text or "" for node in textbox.iter(qn("w:t")))
        self.assertIn(long_placeholder, visible_text)
        self.assertEqual(
            [node.get(qn("w:val")) for node in textbox.iter(qn("w:sz"))],
            ["32", "22"],
        )

    def test_variable_height_cards_reserve_sequential_flow_space(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {
                            "type": "card",
                            "title": "Breve",
                            "body": "Una línea.",
                            "width_pt": 470,
                            "height_pt": 62,
                        },
                        {
                            "type": "card",
                            "title": "Contenido medio",
                            "body": " ".join(["placeholder variable"] * 10),
                            "width_pt": 470,
                            "height_pt": 62,
                        },
                        {
                            "type": "card",
                            "title": "Contenido extenso",
                            "body": " ".join(["placeholder largo y verificable"] * 24),
                            "width_pt": 470,
                            "height_pt": 62,
                        },
                        {
                            "type": "body",
                            "text": "Contenido posterior al grupo de cards",
                        },
                    )
                ],
            }
        )
        document = builder.build()
        body_paragraphs = [
            child for child in document._element.body if child.tag == qn("w:p")
        ]
        card_paragraphs = [
            paragraph
            for paragraph in body_paragraphs
            if paragraph.xpath(
                ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
            )
        ]
        self.assertEqual(len(card_paragraphs), 3)

        heights = []
        for paragraph in card_paragraphs:
            shape = paragraph.xpath(
                ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
            )[0]
            style = shape.get("style")
            self.assertNotIn("position:absolute", style)
            match = re.search(r"height:([0-9.]+)pt", style)
            self.assertIsNotNone(match)
            height = float(match.group(1))
            heights.append(height)

            paragraph_index = body_paragraphs.index(paragraph)
            flow_reservation = body_paragraphs[paragraph_index + 1]
            self.assertFalse(list(flow_reservation.iter(qn("w:t"))))
            spacing = flow_reservation.find(qn("w:pPr")).find(qn("w:spacing"))
            self.assertEqual(spacing.get(qn("w:lineRule")), "exact")
            self.assertGreaterEqual(
                int(spacing.get(qn("w:line"))),
                round(height * 20) + 160,
            )
            self.assertEqual(spacing.get(qn("w:before")), "0")
            self.assertEqual(spacing.get(qn("w:after")), "0")

        self.assertLess(heights[0], heights[1])
        self.assertLess(heights[1], heights[2])

        following_paragraph = next(
            paragraph
            for paragraph in body_paragraphs
            if "Contenido posterior al grupo de cards"
            in "".join(node.text or "" for node in paragraph.iter(qn("w:t")))
        )
        self.assertGreater(
            body_paragraphs.index(following_paragraph),
            body_paragraphs.index(card_paragraphs[-1]) + 1,
        )

    def test_one_line_cta_height_is_text_plus_vertical_padding(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {
                            "type": "card",
                            "title": "Siguiente paso",
                            "body": " ",
                            "width_pt": 330,
                            "height_pt": 140,
                            "radius_percent": 50,
                        }
                    )
                ],
            }
        )
        document = builder.build()
        shape = document._element.xpath(
            ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )[0]
        height = float(
            re.search(r"height:([0-9.]+)pt", shape.get("style")).group(1)
        )
        expected_height = (
            2 * _PILL_VERTICAL_PADDING_PT
            + _CARD_TITLE_SIZE_PT * _CARD_TITLE_LINE_HEIGHT
        )
        self.assertAlmostEqual(height, expected_height, delta=0.5)
        self.assertLess(height, 140)

        textbox = shape.xpath(
            ".//*[local-name()='textbox' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )[0]
        self.assertEqual(
            textbox.get("inset"),
            f"{_PILL_HORIZONTAL_PADDING_PT:g}pt,"
            f"{_PILL_VERTICAL_PADDING_PT:g}pt,"
            f"{_PILL_HORIZONTAL_PADDING_PT:g}pt,"
            f"{_PILL_VERTICAL_PADDING_PT:g}pt",
        )
        self.assertEqual(
            len(
                textbox.xpath(
                    ".//*[local-name()='p' and namespace-uri()='http://schemas.openxmlformats.org/wordprocessingml/2006/main']"
                )
            ),
            1,
        )

    def test_two_line_cta_reserves_height_before_body_and_logo(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {
                            "type": "card",
                            "title": "Coordinemos la próxima conversación →",
                            "body": " ",
                            "width_pt": 330,
                            "height_pt": 54,
                            "radius_percent": 50,
                            "fill": "block",
                            "title_color": "on_block",
                            "body_color": "on_block",
                        },
                        {
                            "type": "body",
                            "text": "Body inmediatamente posterior al CTA",
                        },
                        {"type": "logo", "asset": "sello_navy_png", "width_mm": 12.7},
                    )
                ],
            }
        )
        document = builder.build()
        paragraphs = [
            child for child in document._element.body if child.tag == qn("w:p")
        ]
        cta_host = next(
            paragraph
            for paragraph in paragraphs
            if paragraph.xpath(
                ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
            )
        )
        cta_index = paragraphs.index(cta_host)
        flow_reservation = paragraphs[cta_index + 1]
        body_paragraph = paragraphs[cta_index + 2]
        logo_paragraph = paragraphs[cta_index + 3]

        shape = cta_host.xpath(
            ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )[0]
        height = float(
            re.search(r"height:([0-9.]+)pt", shape.get("style")).group(1)
        )
        expected_height = (
            2 * _PILL_VERTICAL_PADDING_PT
            + 2 * _CARD_TITLE_SIZE_PT * _CARD_TITLE_LINE_HEIGHT
        )
        self.assertAlmostEqual(height, expected_height, delta=0.5)

        spacing = flow_reservation.find(qn("w:pPr")).find(qn("w:spacing"))
        reserved_height_twips = int(spacing.get(qn("w:line")))
        self.assertEqual(spacing.get(qn("w:lineRule")), "exact")
        reserved_height = reserved_height_twips / 20
        visual_height = height + (_VML_DEFAULT_STROKE_WEIGHT_PT / 2)
        visual_bottom = _FLOATING_VISUAL_HOST_HEIGHT_PT + visual_height
        body_top = reserved_height
        separation = body_top - visual_bottom

        self.assertGreater(separation, 0)
        self.assertGreater(_PILL_SAFE_AREA_AFTER_PT, _CARD_SAFE_AREA_AFTER_PT)
        self.assertGreaterEqual(
            separation,
            _PILL_SAFE_AREA_AFTER_PT + _CARD_FLOW_GAP_PT,
        )
        self.assertAlmostEqual(
            separation,
            _PILL_SAFE_AREA_AFTER_PT + _CARD_FLOW_GAP_PT,
            places=1,
        )
        self.assertFalse(list(flow_reservation.iter(qn("w:t"))))

        body_text = "".join(
            node.text or "" for node in body_paragraph.iter(qn("w:t"))
        )
        self.assertEqual(body_text, "Body inmediatamente posterior al CTA")
        self.assertTrue(list(logo_paragraph.iter(qn("w:drawing"))))

    def test_two_line_cta_height_is_content_driven_not_fixed_minimum(self):
        def build_height(minimum_height: float) -> float:
            builder = make_builder(
                {
                    "document": {"size": "A4", "orientation": "portrait"},
                    "pages": [
                        white_page(
                            {
                                "type": "card",
                                "title": "Coordinemos la próxima conversación →",
                                "body": " ",
                                "width_pt": 330,
                                "height_pt": minimum_height,
                                "radius_percent": 50,
                            }
                        )
                    ],
                }
            )
            shape = builder.build()._element.xpath(
                ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
            )[0]
            return float(
                re.search(r"height:([0-9.]+)pt", shape.get("style")).group(1)
            )

        regular_minimum = build_height(54)
        excessive_minimum = build_height(140)
        self.assertEqual(regular_minimum, excessive_minimum)
        self.assertLess(excessive_minimum, 80)

    def test_card_cta_body_have_positive_gaps_before_and_after(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [
                    white_page(
                        {
                            "type": "card",
                            "title": "Card anterior",
                            "body": "Contenido de la card.",
                            "width_pt": 470,
                            "height_pt": 62,
                            "radius_percent": 12,
                        },
                        {
                            "type": "card",
                            "title": "Coordinemos la próxima conversación →",
                            "body": " ",
                            "width_pt": 330,
                            "height_pt": 54,
                            "radius_percent": 50,
                        },
                        {"type": "body", "text": "Body posterior al CTA"},
                    )
                ],
            }
        )
        document = builder.build()
        paragraphs = [
            child for child in document._element.body if child.tag == qn("w:p")
        ]
        shape_hosts = [
            paragraph
            for paragraph in paragraphs
            if paragraph.xpath(
                ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
            )
        ]
        self.assertEqual(len(shape_hosts), 2)
        cta_host = shape_hosts[1]
        cta_index = paragraphs.index(cta_host)
        cta_spacing = cta_host.find(qn("w:pPr")).find(qn("w:spacing"))
        gap_before = int(cta_spacing.get(qn("w:before"))) / 20
        self.assertAlmostEqual(gap_before, _PILL_LAYOUT_GAP_BEFORE_PT, places=1)
        self.assertGreater(gap_before, 0)

        shape = cta_host.xpath(
            ".//*[local-name()='roundrect' and namespace-uri()='urn:schemas-microsoft-com:vml']"
        )[0]
        height = float(
            re.search(r"height:([0-9.]+)pt", shape.get("style")).group(1)
        )
        flow_reservation = paragraphs[cta_index + 1]
        reservation_spacing = flow_reservation.find(qn("w:pPr")).find(
            qn("w:spacing")
        )
        reserved_height = int(reservation_spacing.get(qn("w:line"))) / 20
        visual_bottom = (
            _FLOATING_VISUAL_HOST_HEIGHT_PT
            + height
            + (_VML_DEFAULT_STROKE_WEIGHT_PT / 2)
        )
        gap_after = reserved_height - visual_bottom
        self.assertAlmostEqual(
            gap_after,
            _PILL_SAFE_AREA_AFTER_PT + _CARD_FLOW_GAP_PT,
            places=1,
        )
        self.assertGreater(gap_after, 0)
        body_text = "".join(
            node.text or "" for node in paragraphs[cta_index + 2].iter(qn("w:t"))
        )
        self.assertEqual(body_text, "Body posterior al CTA")

    def test_missing_asset_file_is_rejected(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page({"type": "logo", "asset": "logo.sello_navy_png"})],
            }
        )
        builder.config["assets"]["logo"]["sello_navy_png"] = (
            "osa-revops/assets/Logo/does-not-exist.png"
        )
        with self.assertRaisesRegex(FileNotFoundError, "Logo not found"):
            builder.build()

    def test_unknown_asset_reference_is_rejected(self):
        builder = make_builder(
            {
                "document": {"size": "A4", "orientation": "portrait"},
                "pages": [white_page({"type": "logo", "asset": "logo.no_existe"})],
            }
        )
        with self.assertRaisesRegex(ValueError, "Unknown OSA asset"):
            builder.build()

    def test_three_page_a4_portrait_docx(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "osa-docx-a4-portrait-3-pages.docx"
            builder = make_builder(three_page_plan())
            builder.build()
            builder.save(output)

            reopened = Document(output)
            self.assertEqual(len(reopened.sections), 3)
            for section in reopened.sections:
                self.assertEqual(round(section.page_width.mm, 1), 210.0)
                self.assertEqual(round(section.page_height.mm, 1), 297.0)
                section_type = section._sectPr.find(qn("w:type"))
                if section_type is not None:
                    self.assertEqual(section_type.get(qn("w:val")), "nextPage")



# ---------------------------------------------------------------------------
# Contrato A4 v2: fuentes embebidas, escala, header/pie, módulos
# ---------------------------------------------------------------------------

import zipfile

from lxml import etree

from engine import load_osa_config, load_type_styles, obfuscate_font, read_ttf_info

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS = {
    "w": W_NS,
    "a": A_NS,
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
}
EMU_PER_PX = 9525


def tokens_json() -> dict:
    config = load_config()
    with (CONFIG.parent / config["identity"]["tokens"]).open(encoding="utf-8-sig") as f:
        return json.load(f)


def token_style(name: str) -> dict:
    for group in tokens_json()["type"]["groups"]:
        for style in group["styles"]:
            if style["name"] == name:
                merged = dict(style)
                overrides = load_config()["typography"].get("style_overrides", {}) or {}
                merged.update(overrides.get(name, {}) or {})
                return merged
    raise KeyError(name)


def expected_tracking_twips(token: str) -> int:
    style = token_style(token)
    size_pt = float(style["fontSize"].rstrip("px")) * 0.75
    em = float(str(style.get("letterSpacing", "0em")).rstrip("em") or 0)
    return round(size_pt * em * 20)


def family_for_weight(weight: int) -> str:
    for entry in load_config()["typography"]["sans"]["files"]:
        if int(entry["weight"]) == weight:
            return entry["menu_name"]
    raise KeyError(weight)


def v2_plan(*pages: dict) -> dict:
    return {"document": {"size": "A4", "orientation": "portrait"}, "pages": list(pages)}


def full_v2_plan() -> dict:
    return v2_plan(
        {
            "kind": "cover",
            "crystal": {"asset": "cristales.diagonal_claro", "bleed": "left"},
            "blocks": [
                {"type": "title", "text": "Tono uno", "second_tone": "tono dos"},
                {"type": "prepared_for", "text": "Preparado para [dato]", "date": "[dato]"},
            ],
        },
        {
            "kind": "content",
            "section": "Diagnóstico",
            "blocks": [
                {"type": "title", "style": "h1", "text": "Titular", "second_tone": "segundo"},
                {"type": "body", "text": "Texto con [dato] y **énfasis**."},
                {"type": "cards", "variant": "parallel", "columns": 2, "items": [
                    {"title": "Uno", "body": "Texto [dato]"},
                    {"title": "Dos", "body": "Texto"},
                ]},
                {"type": "heading", "style": "h3", "text": "Subtítulo"},
                {"type": "figures", "items": [
                    {"value": "41%", "label": "descriptor"},
                    {"value": "23%", "label": "descriptor", "highlight": True},
                ]},
            ],
        },
        {
            "kind": "content",
            "section": "Propuesta",
            "blocks": [
                {"type": "title", "style": "h2", "text": "Proceso"},
                {"type": "process", "items": [
                    {"title": "A", "body": "a", "deliverable": "x"},
                    {"title": "B", "body": "b", "deliverable": "y"},
                    {"title": "C", "body": "c", "deliverable": "z"},
                    {"title": "D", "body": "d", "deliverable": "w"},
                ]},
                {"type": "cards", "variant": "sequence", "numbered": True, "items": [
                    {"title": "1", "body": "a"}, {"title": "2", "body": "b"},
                    {"title": "3", "body": "c"}, {"title": "4", "body": "d"},
                ]},
            ],
        },
        {
            "kind": "closing",
            "section": "Contacto",
            "crystal": {"asset": "cristales.uno_celeste_claro"},
            "blocks": [
                {"type": "title", "text": "Cierre", "second_tone": "segundo tono"},
                {"type": "body", "style": "lead", "width": 6, "color": "secondary", "text": "Bajada."},
                {"type": "contacts", "items": [{"name": "[dato]", "email": "[dato]", "phone": "[dato]"}],
                 "web": "osarevops.com"},
            ],
        },
    )


def all_parts_xml(document) -> list:
    """document.xml plus every header and footer, as lxml roots."""
    roots = [document.element]
    for section in document.sections:
        roots.append(section.header._element)
        roots.append(section.footer._element)
    return roots


def text_of(element) -> str:
    return "".join(t.text or "" for t in element.iter(qn("w:t")))


def run_text(run) -> str:
    """Text of a run's own w:t children (not of text boxes inside it)."""
    return "".join(t.text or "" for t in run.findall(qn("w:t")))


def xp(element, expr: str) -> list:
    return etree._Element.xpath(element, expr, namespaces=NS)


class FontEmbeddingTests(unittest.TestCase):
    def build_and_save(self, directory: str) -> Path:
        output = Path(directory) / "fonts.docx"
        builder = make_builder(three_page_plan())
        builder.build()
        builder.save(output)
        return output

    def test_every_weight_is_embedded_obfuscated(self):
        config = load_config()
        with TemporaryDirectory() as directory:
            output = self.build_and_save(directory)
            with zipfile.ZipFile(output) as z:
                names = z.namelist()
                content_types = z.read("[Content_Types].xml").decode("utf-8")
                settings = etree.fromstring(z.read("word/settings.xml"))
                font_table = etree.fromstring(z.read("word/fontTable.xml"))
                rels = etree.fromstring(z.read("word/_rels/fontTable.xml.rels"))
                targets = {
                    rel.get("Id"): "word/" + rel.get("Target")
                    for rel in rels
                    if rel.get("Type").endswith("/font")
                }
                self.assertIn("application/vnd.openxmlformats-officedocument.obfuscatedFont", content_types)
                self.assertIsNotNone(settings.find(f"{{{W_NS}}}embedTrueTypeFonts"))

                declared = config["typography"]["sans"]["files"]
                self.assertEqual(len([n for n in names if n.endswith(".odttf")]), len(declared))
                for entry in declared:
                    fonts = [
                        f for f in font_table.findall(f"{{{W_NS}}}font")
                        if f.get(f"{{{W_NS}}}name") == entry["menu_name"]
                    ]
                    self.assertEqual(len(fonts), 1, entry["menu_name"])
                    embed = fonts[0].find(f"{{{W_NS}}}embedRegular")
                    self.assertIsNotNone(embed, entry["menu_name"])
                    for slot in ("embedBold", "embedItalic", "embedBoldItalic"):
                        self.assertIsNone(fonts[0].find(f"{{{W_NS}}}{slot}"))
                    key = embed.get(f"{{{W_NS}}}fontKey")
                    stored = z.read(targets[embed.get(f"{{{NS['r']}}}id")])
                    original = (CONFIG.parent / entry["path"]).read_bytes()
                    self.assertNotEqual(stored[:32], original[:32])
                    # XOR is its own inverse: de-obfuscating gives the TTF back.
                    self.assertEqual(obfuscate_font(stored, key), original)

    def test_run_families_match_ttf_name_table(self):
        with TemporaryDirectory() as directory:
            builder = make_builder(full_v2_plan())
            document = builder.build()
            embedded = set()
            for entry in load_config()["typography"]["sans"]["files"]:
                info = read_ttf_info(CONFIG.parent / entry["path"])
                self.assertEqual(info["family"], entry["menu_name"])
                embedded.add(info["family"])
            used = set()
            for root in all_parts_xml(document):
                for fonts in root.iter(qn("w:rFonts")):
                    value = fonts.get(qn("w:ascii"))
                    if value:
                        used.add(value)
            self.assertTrue(used)
            self.assertLessEqual(used, embedded)

    def test_family_mismatch_is_rejected(self):
        builder = make_builder(three_page_plan())
        builder.config["typography"]["sans"]["files"][0]["menu_name"] = "Inter Fantasma"
        with self.assertRaisesRegex(ValueError, "name table"):
            builder.build()


class TypeScaleTests(unittest.TestCase):
    def test_tracking_comes_from_tokens_and_approved_overrides(self):
        # El tracking de titulares ya está publicado en tokens.json: sin overrides.
        self.assertEqual(load_config()["typography"]["style_overrides"] or {}, {})
        self.assertEqual(token_style("a4-display")["letterSpacing"], "-0.03em")
        self.assertEqual(token_style("a4-h1")["letterSpacing"], "-0.025em")
        self.assertEqual(token_style("a4-h2")["letterSpacing"], "-0.022em")
        styles = load_type_styles(load_osa_config(CONFIG))
        self.assertAlmostEqual(styles["display"].tracking_em, -0.03)
        self.assertAlmostEqual(styles["h1"].tracking_em, -0.025)
        self.assertAlmostEqual(styles["h2"].tracking_em, -0.022)
        self.assertAlmostEqual(styles["h3"].tracking_em, -0.015)
        self.assertAlmostEqual(styles["titulo_tarjeta"].tracking_em, -0.01)
        self.assertAlmostEqual(styles["label"].tracking_em, 0.08)

    def test_runs_carry_size_and_tracking_per_style(self):
        builder = make_builder(v2_plan({"kind": "content", "blocks": [
            {"type": "title", "style": "display", "text": "D"},
            {"type": "title", "style": "h1", "text": "H1"},
            {"type": "title", "style": "h2", "text": "H2"},
            {"type": "heading", "style": "h3", "text": "H3"},
            {"type": "body", "text": "Cuerpo"},
        ]}))
        document = builder.build()
        by_text = {p.text: p for p in document.paragraphs if p.text}
        for text, token in (("D", "a4-display"), ("H1", "a4-h1"), ("H2", "a4-h2"),
                            ("H3", "a4-h3"), ("Cuerpo", "a4-cuerpo")):
            with self.subTest(style=token):
                run = by_text[text].runs[0]
                style = token_style(token)
                self.assertAlmostEqual(run.font.size.pt, float(style["fontSize"].rstrip("px")) * 0.75)
                spacing = run._r.rPr.find(qn("w:spacing"))
                expected = expected_tracking_twips(token)
                if expected:
                    self.assertEqual(int(spacing.get(qn("w:val"))), expected)
                else:
                    self.assertIsNone(spacing)
                line = by_text[text].paragraph_format.line_spacing.pt
                self.assertAlmostEqual(
                    line, float(style["fontSize"].rstrip("px")) * 0.75 * style["lineHeight"], delta=0.05
                )

    def test_weights_come_from_families_never_bold(self):
        document = make_builder(full_v2_plan()).build()
        families = set()
        for root in all_parts_xml(document):
            for b in root.iter(qn("w:b")):
                self.assertIn(b.get(qn("w:val")), ("0", "false"), "bold found")
            for rpr in root.iter(qn("w:rPr")):
                fonts = rpr.find(qn("w:rFonts"))
                if fonts is not None and fonts.get(qn("w:ascii")):
                    families.add(fonts.get(qn("w:ascii")))
        self.assertIn(family_for_weight(500), families)   # labels / números
        self.assertIn(family_for_weight(300), families)   # cifras
        self.assertIn(family_for_weight(400), families)

    def test_labels_are_caps_and_navy(self):
        document = make_builder(full_v2_plan()).build()
        header = document.sections[1].header._element
        label_runs = [r for r in header.iter(qn("w:r")) if run_text(r) == "Diagnóstico"]
        self.assertEqual(len(label_runs), 1)
        rpr = label_runs[0].find(qn("w:rPr"))
        self.assertIsNotNone(rpr.find(qn("w:caps")))
        self.assertEqual(rpr.find(qn("w:color")).get(qn("w:val")), hex6(role_value("title")))
        self.assertEqual(rpr.find(qn("w:rFonts")).get(qn("w:ascii")), family_for_weight(500))


class PendingDataTests(unittest.TestCase):
    def test_dato_is_marked_with_pending_fill(self):
        document = make_builder(v2_plan({"kind": "content", "blocks": [
            {"type": "body", "text": "Inicio: [dato]. Fin: [dato]."},
        ]})).build()
        runs = document.paragraphs[0].runs
        self.assertEqual(document.paragraphs[0].text, "Inicio: [dato]. Fin: [dato].")
        marked = [r for r in runs if r.text == "[dato]"]
        self.assertEqual(len(marked), 2)
        for run in marked:
            shd = run._r.rPr.find(qn("w:shd"))
            self.assertEqual(shd.get(qn("w:fill")), hex6(role_value("pending")))
        for run in runs:
            if run.text != "[dato]":
                self.assertIsNone(run._r.rPr.find(qn("w:shd")))

    def test_dato_on_pending_colored_card_stays_visible(self):
        document = make_builder(v2_plan({"kind": "content", "blocks": [
            {"type": "cards", "items": [{"title": "T", "body": "[dato]"}]},
        ]})).build()
        fills = [
            shd.get(qn("w:fill"))
            for r in document.element.iter(qn("w:r"))
            if run_text(r) == "[dato]"
            for shd in r.iter(qn("w:shd"))
        ]
        self.assertEqual(fills, [hex6(role_value("page"))])


class PageFurnitureTests(unittest.TestCase):
    def setUp(self):
        self.builder = make_builder(full_v2_plan())
        self.document = self.builder.build()

    def instr(self, element) -> str:
        return " ".join((t.text or "").strip() for t in element.iter(qn("w:instrText")))

    def test_internal_pages_have_pill_sello_and_page_number(self):
        sello_px = float(tokens_json()["sello"]["tokens"][[t["name"] for t in tokens_json()["sello"]["tokens"]].index("sello-a4")]["value"].rstrip("px"))
        for index, label in ((1, "Diagnóstico"), (2, "Propuesta")):
            section = self.document.sections[index]
            header = section.header._element
            self.assertIn(label, text_of(header))
            extents = xp(header, ".//wp:anchor[.//a:blip]/wp:extent")
            self.assertEqual(len(extents), 1, "one sello per page")
            self.assertAlmostEqual(int(extents[0].get("cx")) / EMU_PER_PX, sello_px, places=1)
            anchor = extents[0].getparent()
            x = int(anchor.find("wp:positionH/wp:posOffset", NS).text) / EMU_PER_PX
            page_w = int(section.page_width) / EMU_PER_PX
            right = int(section.right_margin) / EMU_PER_PX
            self.assertAlmostEqual(x + sello_px, page_w - right, places=0)
            footer = section.footer._element
            self.assertEqual(self.instr(footer), "PAGE NUMPAGES")
            self.assertIn("de", text_of(footer))
            # El sello ya no va en el flujo.
            self.assertFalse(xp(self.document.element.body, ".//wp:inline"))

    def test_cover_has_no_page_number_and_closing_does(self):
        # Solo la portada (y el one-pager) van sin número; el cierre es interno.
        self.assertEqual(self.instr(self.document.sections[0].footer._element), "")
        closing = self.document.sections[3]
        self.assertEqual(self.instr(closing.footer._element), "PAGE NUMPAGES")
        self.assertIn("Contacto", text_of(closing.header._element))

    def test_cover_sello_eje_line_and_bottom_group(self):
        sellos = {t["name"]: float(t["value"].rstrip("px")) for t in tokens_json()["sello"]["tokens"]}
        body = self.document.element.body
        page_anchors = xp(body, ".//wp:anchor[wp:positionV/@relativeFrom='page']")
        blips = [a for a in page_anchors if xp(a, ".//a:blip")]
        sello = [a for a in blips if a.find("wp:docPr", NS).get("name").startswith("OSA sello")]
        self.assertEqual(len(sello), 1)
        self.assertAlmostEqual(int(sello[0].find("wp:extent", NS).get("cx")) / EMU_PER_PX,
                               sellos["sello-a4-portada"], places=1)
        eje = [a for a in page_anchors if a.find("wp:docPr", NS).get("name").startswith("OSA línea del eje")]
        self.assertEqual(len(eje), 6)  # portada y cierre, tres tramos cada una
        fills = [xp(a, ".//a:srgbClr/@val")[0] for a in eje[:3]]
        self.assertEqual(fills, [hex6(role_value(r)) for r in ("block", "title_second_tone", "data")])
        prepared = [a for a in page_anchors if "preparado" in a.find("wp:docPr", NS).get("name")]
        self.assertEqual(len(prepared), 1)
        y = int(prepared[0].find("wp:positionV/wp:posOffset", NS).text)
        h = int(prepared[0].find("wp:extent", NS).get("cy"))
        section = self.document.sections[0]
        bottom_edge = int(section.page_height) - int(section.bottom_margin)
        self.assertLessEqual(abs((y + h - 2 * EMU_PER_PX) - bottom_edge), EMU_PER_PX)

    def test_crystal_never_exceeds_file_size(self):
        from docx.image.image import Image

        builder = make_builder(v2_plan({"kind": "cover", "crystal": {
            "asset": "cristales.par_claro", "width_px": 5000}, "blocks": [
            {"type": "title", "text": "T"}]}))
        document = builder.build()
        anchor = [a for a in xp(document.element.body, ".//wp:anchor")
                  if "cristal" in a.find("wp:docPr", NS).get("name")][0]
        source = CONFIG.parent / load_config()["assets"]["cristales"]["par_claro"]
        image = Image.from_file(str(source))
        self.assertLessEqual(int(anchor.find("wp:extent", NS).get("cx")), image.px_width * EMU_PER_PX)
        self.assertTrue(builder.warnings)


class A4ModuleTests(unittest.TestCase):
    def test_two_tone_title_is_two_paragraphs_without_gap(self):
        first, second = "Plan de ingresos", "listo para escalar"
        document = make_builder(v2_plan({"kind": "cover", "crystal": "cristales.diagonal_claro",
                                         "blocks": [{"type": "title", "text": first,
                                                     "second_tone": second}]})).build()
        paragraphs = [p for p in document.paragraphs if p.text in (first, second)]
        self.assertEqual([p.text for p in paragraphs], [first, second])
        self.assertEqual(hex6(str(paragraphs[0].runs[0].font.color.rgb)), hex6(role_value("title")))
        self.assertEqual(hex6(str(paragraphs[1].runs[0].font.color.rgb)),
                         hex6(role_value("title_second_tone")))
        self.assertEqual(paragraphs[1].paragraph_format.space_before.pt, 0)
        self.assertEqual(paragraphs[0].paragraph_format.space_after.pt, 0)

    def test_running_text_uses_eight_columns_by_default(self):
        builder = make_builder(v2_plan({"kind": "content", "blocks": [
            {"type": "body", "text": "Ocho columnas"},
            {"type": "body", "text": "Ancho completo", "width": "full"},
        ]}))
        document = builder.build()
        by_text = {p.text: p for p in document.paragraphs}
        g = builder.geo
        expected = g["content_w"] - float(
            next(t["value"] for t in tokens_json()["spacing"]["tokens"]
                 if t["name"] == "a4-texto-corrido").rstrip("px"))
        self.assertAlmostEqual(by_text["Ocho columnas"].paragraph_format.right_indent.pt,
                               expected * 0.75, delta=0.1)
        self.assertIn(by_text["Ancho completo"].paragraph_format.right_indent, (None, 0))

    def shapes(self, document, name):
        return [a for a in xp(document.element.body, ".//wp:anchor")
                if a.find("wp:docPr", NS).get("name").startswith(name)]

    def test_card_rows_share_height_and_sequence_progression(self):
        document = make_builder(full_v2_plan()).build()
        cards = self.shapes(document, "OSA tarjeta")
        self.assertEqual(len(cards), 6)
        parallel, sequence = cards[:2], cards[2:]
        self.assertEqual({c.find("wp:extent", NS).get("cy") for c in parallel}.__len__(), 1)
        self.assertEqual({c.find("wp:extent", NS).get("cy") for c in sequence}.__len__(), 1)
        for card in parallel:
            self.assertEqual(xp(card, ".//wps:spPr/a:solidFill/a:srgbClr/@val"),
                             [hex6(role_value("card"))])
            self.assertTrue(xp(card, ".//wps:spPr/a:ln/a:noFill"))
        fills = [xp(c, ".//wps:spPr/a:solidFill/a:srgbClr/@val")[0] for c in sequence]
        self.assertEqual(fills, [hex6(role_value(r)) for r in ("page", "card", "data", "block")])
        # Borde solo en la tarjeta blanca.
        bordered = [bool(xp(c, ".//wps:spPr/a:ln/a:solidFill")) for c in sequence]
        self.assertEqual(bordered, [True, False, False, False])
        radius = float(next(t["value"] for t in tokens_json()["radius"]["tokens"]
                            if t["name"] == "a4-bloque").rstrip("px"))
        card = parallel[0]
        w = int(card.find("wp:extent", NS).get("cx")) / EMU_PER_PX
        h = int(card.find("wp:extent", NS).get("cy")) / EMU_PER_PX
        adj = int(xp(card, ".//a:gd/@fmla")[0].split()[-1])
        self.assertAlmostEqual(adj / 100000 * min(w, h), radius, delta=0.1)

    def test_process_has_line_pills_and_aligned_deliverables(self):
        document = make_builder(full_v2_plan()).build()
        line = self.shapes(document, "OSA línea de proceso")
        self.assertEqual(len(line), 1)
        self.assertTrue(xp(line[0], ".//a:gradFill"))
        self.assertEqual(int(line[0].find("wp:extent", NS).get("cy")), 2 * EMU_PER_PX)
        pills = [p for p in self.shapes(document, "OSA pill")]
        self.assertEqual(len(pills), 4)
        for pill in pills:
            self.assertEqual(int(pill.find("wp:extent", NS).get("cy")), 24 * EMU_PER_PX)
        footers = [a for a in xp(document.element.body, ".//wp:anchor")
                   if "Entregable" in text_of(a)]
        self.assertEqual(len(footers), 4)
        self.assertEqual(len({f.find("wp:positionV/wp:posOffset", NS).text for f in footers}), 1)

    def test_figures_use_light_and_highlight_in_navy(self):
        document = make_builder(full_v2_plan()).build()
        block = self.shapes(document, "OSA cifra destacada")
        self.assertEqual(len(block), 1)
        self.assertEqual(xp(block[0], ".//wps:spPr/a:solidFill/a:srgbClr/@val"),
                         [hex6(role_value("block"))])
        light = family_for_weight(300)
        values = [r for r in document.element.body.iter(qn("w:r"))
                  if r.find(qn("w:rPr")) is not None
                  and r.find(qn("w:rPr")).find(qn("w:rFonts")) is not None
                  and r.find(qn("w:rPr")).find(qn("w:rFonts")).get(qn("w:ascii")) == light]
        colors = {r.find(qn("w:rPr")).find(qn("w:color")).get(qn("w:val")) for r in values}
        self.assertEqual(colors, {hex6(role_value("title")), hex6(role_value("data"))})

    def test_unknown_page_kind_is_rejected(self):
        builder = make_builder(v2_plan({"kind": "poster", "blocks": []}))
        with self.assertRaisesRegex(ValueError, "Unsupported page kind"):
            builder.build()


if __name__ == "__main__":
    unittest.main()



def test_process_rejects_word_that_does_not_fit_and_accepts_2x2():
    """Una palabra que no entra entera en la columna (ni tomando hasta la
    mitad del padding) no achica el título: el plan se rechaza con la
    indicación de pasar a 2×2, y el 2×2 se arma."""
    import pytest
    stages = [
        {"stage": "Diagnóstico", "title": "Diagnóstico", "body": "Relevamos.", "deliverable": "mapa"},
        {"stage": "Diseño", "title": "Diseño", "body": "Definimos.", "deliverable": "playbook"},
        {"stage": "Reimplementaciones", "title": "Reimplementaciones", "body": "Configuramos.", "deliverable": "CRM"},
        {"stage": "Adopción", "title": "Adopción", "body": "Acompañamos.", "deliverable": "forecast"},
    ]

    def plan(block):
        return {"pages": [{"kind": "content", "section": "Propuesta", "blocks": [block]}]}

    with pytest.raises(ValueError, match="2×2"):
        make_builder(plan({"type": "process", "items": stages})).build()
    make_builder(plan({"type": "process", "columns": 2, "items": stages})).build()


# ---------------------------------------------------------------------------
# Respuestas del sistema de diseño (11/12/2026) y piezas nuevas
# ---------------------------------------------------------------------------

import pytest


def spacing_token(name: str) -> float:
    return float(next(t["value"] for t in tokens_json()["spacing"]["tokens"]
                      if t["name"] == name).rstrip("px"))


def anchors(document, name: str, root=None) -> list:
    root = document.element.body if root is None else root
    return [a for a in xp(root, ".//wp:anchor")
            if a.find("wp:docPr", NS).get("name").startswith(name)]


def ext(anchor) -> tuple[float, float]:
    e = anchor.find("wp:extent", NS)
    return int(e.get("cx")) / EMU_PER_PX, int(e.get("cy")) / EMU_PER_PX


def pos(anchor) -> tuple[float, float]:
    return (int(anchor.find("wp:positionH/wp:posOffset", NS).text) / EMU_PER_PX,
            int(anchor.find("wp:positionV/wp:posOffset", NS).text) / EMU_PER_PX)


def fill_of(anchor) -> str | None:
    vals = xp(anchor, "./wp:docPr/../a:graphic//wps:spPr/a:solidFill/a:srgbClr/@val")
    return vals[0] if vals else None


def stroke_of(anchor) -> str | None:
    vals = xp(anchor, ".//wps:spPr/a:ln/a:solidFill/a:srgbClr/@val")
    return vals[0] if vals else None


def content(*blocks, section="Sección") -> dict:
    return {"kind": "content", "section": section, "blocks": list(blocks)}


STAGES = [
    {"title": "Diagnóstico", "body": "a", "deliverable": "x"},
    {"title": "Diseño", "body": "b", "deliverable": "y"},
    {"title": "Implementación", "body": "c", "deliverable": "z"},
    {"title": "Adopción", "body": "d", "deliverable": "w"},
]


class DesignAnswersTests(unittest.TestCase):
    def test_layout_values_come_from_tokens(self):
        builder = make_builder(v2_plan(content({"type": "title", "text": "T"})))
        document = builder.build()
        section = document.sections[0]
        self.assertAlmostEqual(int(section.top_margin) / EMU_PER_PX,
                               spacing_token("a4-titular-desde"), places=1)
        self.assertEqual(builder.title_gap, spacing_token("a4-titular-a-contenido"))
        pill = anchors(document, "OSA pill", section.header._element)[0]
        self.assertAlmostEqual(ext(pill)[1], spacing_token("a4-pill-alto"), places=1)
        self.assertEqual(builder.pill_pad, spacing_token("a4-pill-padding"))
        self.assertEqual(builder.chip_px, spacing_token("a4-chip"))
        self.assertEqual(builder.process_pad, spacing_token("a4-p8-padding"))
        self.assertEqual(builder.running_text_w, spacing_token("a4-texto-corrido"))
        self.assertEqual(builder.style("cifra_serie").token, "a4-cifra-serie")

    def test_eje_line_height_and_split_come_from_token(self):
        document = make_builder(full_v2_plan()).build()
        eje = anchors(document, "OSA línea del eje")[:3]
        h = spacing_token("linea-eje-alto-a4")
        widths = [ext(a)[0] for a in eje]
        self.assertTrue(all(abs(ext(a)[1] - h) < 0.01 for a in eje))
        total = sum(widths)
        self.assertEqual([round(w / total * 100) for w in widths], [40, 30, 30])

    def test_p8_implementacion_fits_four_columns(self):
        builder = make_builder(v2_plan(content({"type": "process", "items": STAGES})))
        document = builder.build()
        cards = anchors(document, "OSA etapa")
        self.assertEqual(len(cards), 4)
        self.assertEqual(len({pos(c)[1] for c in cards}), 1)  # una sola fila

    def test_p8_sequence_mode_borders(self):
        document = make_builder(v2_plan(content({"type": "process", "items": STAGES}))).build()
        cards = anchors(document, "OSA etapa")
        self.assertEqual([stroke_of(c) for c in cards], [hex6(role_value("line")), None, None, None])
        self.assertEqual([fill_of(c) for c in cards],
                         [hex6(role_value(r)) for r in ("page", "card", "data", "block")])

    def test_p8_current_mode_all_navy_borders_and_current_filled(self):
        document = make_builder(v2_plan(content(
            {"type": "process", "mode": "current", "current": 1, "items": STAGES}))).build()
        cards = anchors(document, "OSA etapa")
        self.assertEqual([fill_of(c) for c in cards],
                         [hex6(role_value(r)) for r in ("page", "block", "page", "page")])
        for i, c in enumerate(cards):
            if i != 1:
                self.assertEqual(stroke_of(c), hex6(role_value("title")))
        pills = anchors(document, "OSA pill")
        pill_fills = [fill_of(p) for p in pills]
        self.assertEqual(pill_fills.count(hex6(role_value("block"))), 1)

    def test_sixty_percent_rule_on_every_p4_card(self):
        for numbered in (False, True):
            builder = make_builder(v2_plan(content({"type": "cards", "numbered": numbered, "items": [
                {"title": "Título de tarjeta", "body": "Un texto de varias palabras para medir el bloque."},
                {"title": "Otro", "body": "Corto."}]})))
            document = builder.build()
            card = anchors(document, "OSA tarjeta")[0]
            card_h = ext(card)[1]
            card_x = pos(card)[0]
            texts = [a for a in anchors(document, "OSA texto")
                     if card_x < pos(a)[0] < card_x + ext(card)[0]]
            title_body = sorted(texts, key=lambda a: pos(a)[1])[-2:]
            top = pos(title_body[0])[1]
            bottom = pos(title_body[1])[1] + ext(title_body[1])[1] - 2
            self.assertLessEqual(bottom - top, 0.6 * card_h + 0.5, f"numbered={numbered}")

    def test_unconfirmed_p6_figure_is_omitted(self):
        builder = make_builder(v2_plan(content({"type": "figures", "items": [
            {"value": "[dato]", "label": "descriptor", "highlight": True}]})))
        document = builder.build()
        self.assertFalse(anchors(document, "OSA cifra destacada"))
        self.assertNotIn("[dato]", text_of(document.element.body))
        self.assertTrue(any("sin confirmar" in w for w in builder.warnings))

    def test_dato_in_text_has_surrounding_size(self):
        document = make_builder(v2_plan(content(
            {"type": "body", "style": "lead", "text": "Inversión: [dato]."}))).build()
        runs = document.paragraphs[0].runs
        sizes = {r.font.size.pt for r in runs}
        self.assertEqual(len(sizes), 1)

    def test_closing_is_internal_with_h1_header_and_number(self):
        builder = make_builder(v2_plan(
            content({"type": "title", "text": "x"}),
            {"kind": "closing", "section": "Contacto", "blocks": [
                {"type": "title", "text": "Empecemos", "second_tone": "por un proceso concreto"},
                {"type": "contacts"}]}))
        document = builder.build()
        closing = document.sections[1]
        self.assertIn("Contacto", text_of(closing.header._element))
        self.assertIn("NUMPAGES", " ".join(t.text for t in closing.footer._element.iter(qn("w:instrText"))))
        para = next(p for p in document.paragraphs if p.text.startswith("Empecemos"))
        self.assertAlmostEqual(para.runs[0].font.size.pt,
                               float(token_style("a4-h1")["fontSize"].rstrip("px")) * 0.75)

    def test_two_tones_join_when_they_fit_in_one_line(self):
        document = make_builder(v2_plan(content(
            {"type": "title", "text": "Cronograma", "second_tone": "de ejemplo"}))).build()
        para = next(p for p in document.paragraphs if "Cronograma" in p.text)
        self.assertEqual(para.text, "Cronograma de ejemplo")
        colors = [hex6(str(r.font.color.rgb)) for r in para.runs]
        self.assertEqual(colors, [hex6(role_value("title")), hex6(role_value("title_second_tone"))])

    def test_contacts_default_from_config(self):
        cfg = load_config()["contact"]
        document = make_builder(v2_plan({"kind": "closing", "section": "C", "blocks": [
            {"type": "contacts"}]})).build()
        body = text_of(document.element.body)
        for key in ("name", "role", "email", "phone"):
            self.assertIn(str(cfg["default"][key]), body)
        self.assertIn(cfg["web"], body)

    def test_cover_crystal_up_to_two_thirds_of_width(self):
        builder = make_builder(v2_plan({"kind": "cover", "crystal": "cristales.diagonal_claro",
                                        "blocks": [{"type": "title", "text": "T"}]}))
        document = builder.build()
        crystal = anchors(document, "OSA cristal")[0]
        self.assertLessEqual(ext(crystal)[0], builder.geo["page_w"] * 2 / 3 + 0.5)

    def test_closing_crystal_between_third_and_half_and_64_from_text(self):
        from docx.image.image import Image

        builder = make_builder(v2_plan({"kind": "closing", "section": "C",
                                        "crystal": {"asset": "cristales.uno_celeste_claro"},
                                        "blocks": [{"type": "title", "text": "Empecemos"},
                                                   {"type": "body", "style": "lead", "width": 6,
                                                    "text": "Texto."}]}))
        document = builder.build()
        crystal = anchors(document, "OSA cristal")[0]
        page_h = builder.geo["page_h"]
        w, h = ext(crystal)
        self.assertGreaterEqual(h, page_h / 3 - 0.5)
        self.assertLessEqual(h, page_h / 2 + 0.5)
        x, _ = pos(crystal)
        self.assertGreaterEqual(x, builder.geo["left"] + builder.span(6) + 64 - 0.5)
        self.assertGreater(x + w, builder.geo["page_w"])  # sale por el borde derecho
        source = CONFIG.parent / load_config()["assets"]["cristales"]["uno_celeste_claro"]
        self.assertLessEqual(w, Image.from_file(str(source)).px_width)


class NewPiecesTests(unittest.TestCase):
    def test_table_grid_header_and_separators(self):
        builder = make_builder(v2_plan(content({"type": "table", "columns": [3, 5, 4],
                                                "header": ["Etapa", "Hallazgo", "Evidencia"],
                                                "rows": [["A", "B", "[dato]"], ["C", "D", "E"]]})))
        document = builder.build()
        tbl = document.element.body.find(qn("w:tbl"))
        self.assertIsNotNone(tbl)
        cols = [int(c.get(qn("w:w"))) / 20 / 0.75 for c in tbl.iter(qn("w:gridCol"))]
        g = builder.geo
        self.assertAlmostEqual(cols[0], builder.span(3) + g["gutter"], delta=0.2)
        self.assertAlmostEqual(cols[2], builder.span(4), delta=0.2)
        self.assertAlmostEqual(sum(cols), g["content_w"], delta=0.5)
        rows = tbl.findall(qn("w:tr"))
        self.assertEqual(len(rows), 3)
        head = rows[0]
        self.assertIsNotNone(head.find(f"{qn('w:trPr')}/{qn('w:tblHeader')}"))
        label_rpr = head.find(f".//{qn('w:rPr')}")
        self.assertIsNotNone(label_rpr.find(qn("w:caps")))
        for tr in rows:
            for tc in tr.findall(qn("w:tc")):
                bottom = tc.find(f"{qn('w:tcPr')}/{qn('w:tcBorders')}/{qn('w:bottom')}")
                self.assertEqual(bottom.get(qn("w:color")), hex6(role_value("line")))
                self.assertEqual(bottom.get(qn("w:sz")), "6")  # 1 px = 0,75 pt
                self.assertIsNone(tc.find(f"{qn('w:tcPr')}/{qn('w:shd')}"))
        top = rows[1].find(f".//{qn('w:tcMar')}/{qn('w:top')}")
        self.assertEqual(int(top.get(qn("w:w"))), round(10 * 0.75 * 20))
        with pytest.raises(ValueError, match="add up"):
            make_builder(v2_plan(content({"type": "table", "columns": [3, 5],
                                          "header": ["a", "b"], "rows": [["1", "2"]]}))).build()

    def test_index_rows_number_boxes_and_auto_pages(self):
        document = make_builder(v2_plan(
            content({"type": "index", "items": [{"title": "Diagnóstico"}, {"title": "Propuesta"}]},
                    section="Índice"),
            content({"type": "title", "text": "a"}, section="Diagnóstico"),
            content({"type": "title", "text": "b"}, section="Propuesta"))).build()
        boxes = anchors(document, "OSA índice número")
        self.assertEqual(len(boxes), 2)
        for b in boxes:
            self.assertEqual(ext(b), (32.0, 32.0))
            self.assertEqual(fill_of(b), hex6(role_value("page")))
            self.assertEqual(stroke_of(b), hex6(role_value("line")))
        ys = [pos(b)[1] for b in boxes]
        self.assertAlmostEqual(ys[1] - ys[0], 56, places=1)
        self.assertEqual(len(anchors(document, "OSA índice separador")), 1)
        body = text_of(document.element.body)
        self.assertIn("01", body)
        self.assertIn("2", body)
        self.assertIn("3", body)

    def test_divider_page(self):
        builder = make_builder(v2_plan(
            content({"type": "title", "text": "a"}),
            {"kind": "divider", "section": "Diagnóstico", "number": "02", "title": "Diagnóstico",
             "crystal": {"asset": "cristales.dispersos_claro"}}))
        document = builder.build()
        section = document.sections[1]
        self.assertIn("Diagnóstico", text_of(section.header._element))
        self.assertIn("NUMPAGES", " ".join(t.text for t in section.footer._element.iter(qn("w:instrText"))))
        number = anchors(document, "OSA divisor número")[0]
        title = anchors(document, "OSA divisor título")[0]
        self.assertAlmostEqual(pos(title)[1] - pos(number)[1],
                               builder.style("display").line_px + 32, places=1)
        crystal = anchors(document, "OSA cristal")[0]
        self.assertTrue(xp(crystal, ".//a:xfrm[@flipH='1']"))  # espejado
        self.assertGreater(pos(crystal)[0] + ext(crystal)[0], builder.geo["page_w"])
        self.assertTrue(any("12 páginas" in w for w in builder.warnings))

    def test_button_is_navy_pill_44_with_link(self):
        document = make_builder(v2_plan({"kind": "closing", "section": "C", "blocks": [
            {"type": "title", "text": "T"},
            {"type": "button", "text": "Agendá una reunión", "url": "https://example.com"}]})).build()
        button = anchors(document, "OSA botón")[0]
        self.assertEqual(ext(button)[1], 44)
        self.assertEqual(fill_of(button), hex6(role_value("block")))
        self.assertTrue(xp(button, ".//w:hyperlink"))
        color = xp(button, ".//w:r/w:rPr/w:color/@w:val")[0]
        self.assertEqual(color, hex6(role_value("on_block")))

    def chart(self, **block):
        block = {"type": "chart", "title": "Título, en %", **block}
        builder = make_builder(v2_plan(content(block)))
        return builder, builder.build()

    def test_g2_bars_series_and_highlight(self):
        items = [{"label": "A", "value": 62}, {"label": "B", "value": 41}, {"label": "C", "value": 23}]
        builder, document = self.chart(kind="G2", highlight=2, items=items, width=12)
        bars = anchors(document, "OSA barra")
        self.assertEqual([fill_of(b) for b in bars],
                         [hex6(role_value("data"))] * 2 + [hex6(role_value("block"))])
        col = builder.geo["content_w"] / 3
        self.assertAlmostEqual(ext(bars[0])[0], col * 0.56, places=1)
        self.assertTrue(all(xp(b, ".//a:prstGeom[@prst='round2SameRect']") for b in bars))
        title = anchors(document, "OSA gráfico título")[0]
        self.assertTrue(xp(title, ".//w:caps"))  # label suelto, sin pill
        self.assertFalse(anchors(document, "OSA pill"))
        with pytest.raises(ValueError, match="dato"):
            self.chart(kind="G2", items=[{"label": "A", "value": "[dato]"}])

    def test_other_charts_build(self):
        cases = [
            dict(kind="G1", categories=["a", "b", "c"], series=[
                {"name": "x", "values": [1, 2, 3], "projection_from": 1},
                {"name": "y", "role": "secondary", "values": [1, 1, 2]}]),
            dict(kind="G3", items=[{"label": "a", "value": 4}, {"label": "b", "value": 9}]),
            dict(kind="G4", segments=["a", "b", "c"], items=[{"label": "T1", "values": [1, 2, 3]}]),
            dict(kind="G5", highlight=0, items=[{"label": "a", "value": 60}, {"label": "b", "value": 40}]),
            dict(kind="G7", items=[{"period": "T1", "value": 1}, {"period": "T2", "value": 2}]),
        ]
        for case in cases:
            with self.subTest(kind=case["kind"]):
                _, document = self.chart(**case)
                self.assertTrue(anchors(document, "OSA gráfico título"))
        _, document = self.chart(**cases[0])
        dashed = [a for a in anchors(document, "OSA línea de dato") if xp(a, ".//a:custDash")]
        self.assertEqual(len(dashed), 1)
        self.assertTrue(anchors(document, "OSA leyenda"))

    def test_diagrams_build_on_base_panel(self):
        fields = [{"name": "Entregable", "value": "[dato]"}]
        cases = [
            dict(kind="D1", core={"title": "Núcleo", "fields": fields},
                 items=[{"title": "A", "fields": fields}, {"side": "right", "title": "B", "fields": fields}]),
            dict(kind="D2", items=[{"title": "A", "state": "done", "fields": fields},
                                   {"title": "B", "state": "current", "fields": fields},
                                   {"title": "C", "state": "pending", "fields": fields}]),
            dict(kind="D3", stages=["a", "b"], items=[{"name": "P", "states": ["done", "current"]}]),
            dict(kind="D4", items=[{"label": "a", "value": 60}, {"label": "b", "value": 20}],
                 highlight=1, annotation={"index": 1, "text": "nota"}),
            dict(kind="D5", items=[{"text": "A", "x": 0.2, "y": 0.8, "selected": True}]),
            dict(kind="D6", weeks=4, today=2, items=[{"name": "A", "start": 1, "end": 2},
                                                     {"name": "B", "start": 3, "end": 4}]),
        ]
        for case in cases:
            with self.subTest(kind=case["kind"]):
                document = make_builder(v2_plan(content(
                    {"type": "diagram", "note": "Estado ilustrativo", **case}))).build()
                panel = anchors(document, "OSA panel")[0]
                self.assertEqual(fill_of(panel), hex6(role_value("base")))
                self.assertIsNone(stroke_of(panel))
                self.assertTrue(anchors(document, "OSA ilustrativo"))
        document = make_builder(v2_plan(content({"type": "diagram", **cases[1]}))).build()
        self.assertTrue(anchors(document, "OSA nodo completado"))
        self.assertTrue(anchors(document, "OSA nodo en proceso"))
        self.assertTrue(anchors(document, "OSA nodo pendiente"))

    def test_diagram_never_with_crystal(self):
        with pytest.raises(ValueError, match="cristal"):
            make_builder(v2_plan({"kind": "closing", "section": "C",
                                  "crystal": "cristales.uno_celeste_claro", "blocks": [
                                      {"type": "diagram", "kind": "D5", "items": [{"text": "A"}]}]})).build()

    def test_proposal_rules_warn_about_index(self):
        plan = v2_plan(
            {"kind": "cover", "crystal": "cristales.diagonal_claro", "blocks": [{"type": "title", "text": "T"}]},
            content({"type": "index", "items": [{"title": "x", "page": 3}]}),
            {"kind": "closing", "section": "C", "blocks": [{"type": "title", "text": "x"}]})
        plan["document"]["format"] = "propuesta"
        builder = make_builder(plan)
        builder.build()
        self.assertTrue(any("sin índice" in w for w in builder.warnings))

    def test_more_than_one_navy_per_page_warns(self):
        builder = make_builder(v2_plan(content(
            {"type": "cards", "items": [{"title": "a", "highlight": True}, {"title": "b"}]},
            {"type": "button", "text": "CTA"})))
        builder.build()
        self.assertTrue(any("navy" in w for w in builder.warnings))
