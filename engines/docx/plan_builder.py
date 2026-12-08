from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from docx import Document
from docx.enum.section import WD_SECTION

from engine import (
    apply_document_geometry,
    get_asset_path,
    get_colors,
    get_typography,
    load_osa_config,
)
from components import (
    add_body,
    add_heading,
    add_logo,
    add_rounded_card,
    set_page_background_color,
)


class OsaPlanBuilder:
    def __init__(
        self,
        project_root: Path,
        plan_path: Path,
        config_path: Path | None = None,
    ):
        self.project_root = project_root.resolve()
        self.plan_path = plan_path.resolve()
        self.config_path = (
            config_path.resolve() if config_path is not None else self.project_root
        )

        self.config = load_osa_config(self.config_path)
        self.colors = get_colors(self.config)
        self.typography = get_typography(self.config)

        with self.plan_path.open("r", encoding="utf-8-sig") as f:
            self.plan = yaml.safe_load(f)

        if not isinstance(self.plan, dict):
            raise ValueError(f"Document plan must be a YAML mapping: {self.plan_path}")

        self.doc = Document()

        if self.doc.paragraphs:
            p = self.doc.paragraphs[0]
            p._element.getparent().remove(p._element)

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

        else:
            raise ValueError(f"Unsupported background type: {bg_type}")

    def add_block(self, block: dict[str, Any]):
        if not isinstance(block, dict):
            raise ValueError("Each document block must be a mapping")

        block_type = block["type"]

        if block_type == "heading":
            add_heading(
                self.doc,
                block["text"],
                family=self.display_family,
                color=self.resolve_color(block.get("color", "title")),
                size=block.get("size", 28),
                line_height=block.get("line_height", 1.05),
            )

        elif block_type == "body":
            add_body(
                self.doc,
                block["text"],
                family=self.body_family,
                color=self.resolve_color(block.get("color", "body")),
                size=block.get("size", 11),
                line_height=block.get("line_height", 1.65),
            )

        elif block_type == "logo":
            asset_ref = block.get("asset", "logo.sello_navy_png")
            if "." not in asset_ref:
                asset_ref = f"logo.{asset_ref}"

            add_logo(
                self.doc,
                get_asset_path(self.config, asset_ref),
                # Sello Ø48 px en portada A4 ≈ 12,7 mm (14_Documentos_A4.md).
                width_mm=block.get("width_mm", 12.7),
            )

        elif block_type == "card":
            add_rounded_card(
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

        else:
            raise ValueError(f"Unsupported block type: {block_type}")

    def build(self):
        pages = self.plan.get("pages", [])

        if not isinstance(pages, list) or not pages:
            raise ValueError("document-plan.yml has no pages")

        for index, page in enumerate(pages):
            if not isinstance(page, dict):
                raise ValueError("Each document page must be a mapping")

            section = self.create_page_section(index)

            self.apply_background(section, page.get("background"))

            for block in page.get("blocks", []):
                self.add_block(block)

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
