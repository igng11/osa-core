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


if __name__ == "__main__":
    unittest.main()
