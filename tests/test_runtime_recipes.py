import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import invdestool as idt
from invdestool.cli import main
from invdestool.environments import export_environments
from invdestool.runtime_recipes import groups, inspect_runtime, doctor_extension


class Recipes(unittest.TestCase):
    def test_coverage(self):
        keys = [key for group in groups().values() for key in group["models"]]
        self.assertCountEqual(keys, [entry["id"] for entry in idt.list_extensions()])
        for key in keys:
            r = idt.model_info(key)["runtime"]
            self.assertIn(key, groups()[r["group"]]["models"])
            self.assertIn("pip install", " ".join(r["install"]))

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p/"fakepkg.py").write_text("raise RuntimeError('never import')")
            info = p/"fakepkg-1.0.dist-info"
            info.mkdir()
            (info/"METADATA").write_text("Name: fakepkg\nVersion: 1.0\n")
            result = inspect_runtime(["fakepkg==2.0", "idt_nonexistent"],sys.executable,td)
            self.assertEqual(result["version_conflicts"]["fakepkg"]["installed"], "1.0")
            self.assertEqual(result["missing_packages"], ["idt_nonexistent"])

    def test_export(self):
        with tempfile.TemporaryDirectory() as td:
            path = export_environments(Path(td)/"recipes")
            for card in idt.list_extensions():
                r = card["runtime"]
                self.assertTrue((path/(r["group"]+".constraints.txt")).is_file())
                self.assertEqual((path/(card["id"]+".requirements.txt")).read_text().splitlines(),
                                 r["pip_requirements"])

    def test_cli(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = main(["doctor","unigenx","--runtime","--python",sys.executable])
        result = json.loads(out.getvalue())
        self.assertEqual(status, 1)
        self.assertTrue(result["runtime_checked"])
        self.assertTrue(result["missing_assets"])

    def test_hash_failure(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"csp_mp20.pt"
            path.write_bytes(b"bad checkpoint")
            report = doctor_extension("unigenx",model_path=td,source_path=td,verify_hashes=True)
            self.assertEqual(report["corrupt_files"],[str(path)])
            self.assertFalse(report["ready"])

class TextDependencies(unittest.TestCase):
    def test_peft_recipes(self):
        for key in ("llamat_2_cif", "llamat_3_cif", "crystext"):
            runtime = idt.model_info(key)["runtime"]
            self.assertIn("peft==0.15.2", runtime["packages"])
            self.assertIn("peft==0.15.2", groups()[runtime["group"]]["pins"])
        self.assertFalse(any(x.startswith("peft") for x in idt.model_info("mattergpt")["runtime"]["packages"]))

    def test_no_eager_peft_import(self):
        import ast
        source = Path(idt.__file__).parent / "_samplers" / "text.py"
        for node in ast.parse(source.read_text()).body:
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual(node.module, "peft")
            if isinstance(node, ast.Import):
                self.assertNotIn("peft", [name.name for name in node.names])
