from __future__ import annotations

from pathlib import Path

from docx import Document

from engine import (
    apply_document_geometry,
    embed_fonts,
    get_asset_path,
    get_colors,
    get_typography,
    load_osa_config,
    load_type_styles,
)
from components import add_body, add_heading, add_logo, add_rounded_card


class OsaDocBuilder:
    def __init__(self, project_root: Path):
        self.project_root = project_root.resolve()
        self.config = load_osa_config(self.project_root)
        self.colors = get_colors(self.config)
        self.typography = get_typography(self.config)
        self.styles = load_type_styles(self.config)

        self.doc = Document()
        apply_document_geometry(self.doc.sections[0], self.config)

    @property
    def display_family(self) -> str:
        return self.typography["display"]["family"]

    @property
    def body_family(self) -> str:
        return self.typography["body"]["family"]

    def heading(self, text: str, style: str = "h2"):
        type_style = self.styles[style]
        return add_heading(
            self.doc,
            text,
            family=type_style.family,
            color=self.colors["title"],
            size=type_style.size_pt,
            line_height=type_style.line_height,
            tracking_em=type_style.tracking_em,
        )

    def body(self, text: str):
        type_style = self.styles["cuerpo"]
        return add_body(
            self.doc,
            text,
            family=type_style.family,
            color=self.colors["body"],
            size=type_style.size_pt,
            line_height=type_style.line_height,
        )

    def logo(self, asset_ref: str = "logo.sello_navy_png", width_mm: float = 12.7):
        return add_logo(
            self.doc,
            get_asset_path(self.config, asset_ref),
            width_mm=width_mm,
        )

    def card(self, title: str, body: str):
        return add_rounded_card(
            self.doc,
            title=title,
            body=body,
            width_pt=420,
            height_pt=120,
            radius_percent=12,
            fill=self.colors["card"],
            stroke=self.colors["line"],
            title_family=self.display_family,
            body_family=self.body_family,
            title_color=self.colors["title"],
            body_color=self.colors["body"],
        )

    def page_break(self):
        self.doc.add_page_break()

    def save(self, output: Path):
        output.parent.mkdir(parents=True, exist_ok=True)
        if not getattr(self, "_fonts_embedded", False):
            embed_fonts(self.doc, self.config)
            self._fonts_embedded = True
        self.doc.save(output)
        return output


if __name__ == "__main__":
    project = Path.cwd()

    builder = OsaDocBuilder(project)

    builder.logo()
    builder.heading("Documento OSA")
    builder.body(
        "Esta página fue construida por el motor reutilizable de OSA Doc."
    )
    builder.card(
        "Componente reutilizable",
        "La card, colores, tipografía y geometría provienen del sistema OSA."
    )

    output = (
        project
        / "docs"
        / "osa-docs"
        / "_builder-example"
        / "builder-example.docx"
    )

    builder.save(output)
    print(output)
