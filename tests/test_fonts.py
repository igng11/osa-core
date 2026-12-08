from __future__ import annotations

from pathlib import Path
import json
import re
import unittest

import yaml
from fontTools.ttLib import TTFont

REPO_ROOT = Path(__file__).resolve().parents[1]
DESIGN_SYSTEM = REPO_ROOT / "design-system"
CONFIG_PATH = DESIGN_SYSTEM / "osa-config.yml"
FONTS_ROOT = DESIGN_SYSTEM / "fonts"


def load_config() -> dict:
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8-sig"))


def iter_font_file_entries(config: dict):
    for group_name, group in config["typography"].items():
        if isinstance(group, dict):
            for file_entry in group.get("files", []):
                yield group_name, group.get("family"), file_entry


def identity_font_weights(config: dict) -> set[int]:
    """Pesos que declara el paquete OSA (tokens.json#type.fonts)."""
    tokens_path = DESIGN_SYSTEM / config["identity"]["tokens"]
    tokens = json.loads(tokens_path.read_text(encoding="utf-8-sig"))
    return {int(f["weight"]) for f in tokens["type"]["fonts"]}


class FontFilesTest(unittest.TestCase):
    """Las TTF de salida cubren exactamente los pesos que declara el paquete."""

    def setUp(self):
        self.config = load_config()
        self.entries = list(iter_font_file_entries(self.config))

    def test_declared_weights_match_identity_package(self):
        declared = {int(e["weight"]) for _, _, e in self.entries}
        self.assertEqual(declared, identity_font_weights(self.config))

    def test_every_font_file_on_disk_is_declared(self):
        on_disk = {p.relative_to(DESIGN_SYSTEM).as_posix() for p in FONTS_ROOT.rglob("*.ttf")}
        declared = {e["path"] for _, _, e in self.entries}
        self.assertEqual(on_disk, declared)

    def test_files_are_truetype_with_matching_name_and_weight(self):
        # PPTX/DOCX/PDF necesitan TrueType (glyf), no CFF. El family name del
        # archivo es el que usa el engine para embeber cada peso por separado.
        for _, _, entry in self.entries:
            path = DESIGN_SYSTEM / entry["path"]
            with TTFont(str(path)) as tt:
                self.assertIn("glyf", tt, f"{path.name} no es TrueType (glyf)")
                self.assertNotIn("CFF ", tt, f"{path.name} sigue en CFF")
                family = tt["name"].getDebugName(16) or tt["name"].getDebugName(1)
                self.assertEqual(family, entry["menu_name"], f"{path.name}: family {family!r}")
                self.assertEqual(tt["OS/2"].usWeightClass, int(entry["weight"]), path.name)

    def test_no_bold_slot_is_used(self):
        # OSA nunca usa bold: cada peso es su propia familia.
        for _, _, entry in self.entries:
            self.assertFalse(entry.get("bold", False), entry["path"])
        names = [e["menu_name"] for _, _, e in self.entries]
        self.assertEqual(len(names), len(set(names)), "menu_name repetido entre pesos")


class ConfigReferencesTest(unittest.TestCase):
    """Rutas relativas, portables y existentes."""

    def test_paths_are_relative_and_portable(self):
        for _, _, entry in iter_font_file_entries(load_config()):
            path = entry["path"]
            self.assertNotRegex(path, r"^[A-Za-z]:[\\/]", f"ruta con unidad: {path}")
            self.assertFalse(path.startswith(("/", "\\")), f"ruta absoluta: {path}")
            self.assertNotIn("..", path)
            self.assertNotIn("\\", path)
            self.assertNotRegex(path, r"^https?://", f"ruta remota: {path}")
            self.assertTrue((DESIGN_SYSTEM / path).is_file(), f"no existe: {path}")


class NoGoogleFontsDependencyTest(unittest.TestCase):
    FORBIDDEN = re.compile(r"fonts\.googleapis\.com|fonts\.gstatic\.com", re.IGNORECASE)

    def test_config_and_engines_have_no_google_fonts_reference(self):
        self.assertNotRegex(CONFIG_PATH.read_text(encoding="utf-8-sig"), self.FORBIDDEN)
        for path in (REPO_ROOT / "engines" / "docx").glob("*.py"):
            self.assertNotRegex(path.read_text(encoding="utf-8-sig"), self.FORBIDDEN, path.name)


if __name__ == "__main__":
    unittest.main()
