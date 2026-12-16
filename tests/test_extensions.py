import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
import invdestool as idt


class LocalAdapters(unittest.TestCase):
    def test_catalog_and_plans(self):
        cards = idt.list_extensions()
        self.assertEqual(len(cards), 31)
        self.assertEqual(len({c["family"] for c in cards}), 30)
        for card in cards:
            key = card["id"]
            with self.subTest(model=key):
                script = Path(idt.__file__).parent / "_samplers" / (card["runner"] + ".py")
                compile(script.read_text(), str(script), "exec")
                inputs = dict(tfmat={"material_id": "mp-2657"}, crystext={"space_group": 136})
                p = idt.generate(
                    key,
                    "Ti2O4" if card["task"] == "CSP" else None,
                    conditions=inputs.get(key),
                    dry_run=True,
                    num_samples=3,
                    seed=1020,
                )
                self.assertEqual(p["planned_attempts"], 3)
                self.assertEqual(p["seed"], 1020)
                self.assertEqual(idt.model_info(key)["id"], key)
                if card["task"] == "CSP":
                    self.assertEqual(p["cases"][0]["atomic_numbers_input"], [8, 8, 8, 8, 22, 22])

    def test_inputs(self):
        for k, formula, kw in [
            ("tfmat", "Si", {}),
            ("crystext", "Si", {"conditions": {"space_group": 231}}),
            ("diffcrysgen", "Si", {}),
            ("adit", None, {"num_atoms": 3}),
            ("unigenx", None, {}),
            ("orbitol", None, {"num_samples": 0}),
        ]:
            with self.assertRaises(idt.ConfigurationError):
                idt.generate(k, formula, dry_run=True, **kw)

    def test_manual(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = dict(source_path=tmp, model_path=tmp, data_path=tmp)
            self.assertFalse(idt.generate("diffcrysgen", dry_run=True, **spec)["missing"])
            with self.assertRaises(idt.ConfigurationError):
                idt.generate("diffcrysgen", gpu=0, data_path=tmp)

    def test_failure(self):
        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.run", side_effect=OSError("fixture")):
            out = Path(tmp) / "result"
            with self.assertRaises(idt.InferenceError):
                idt.generate(
                    "diffcrysgen", gpu=0, model_path=tmp, source_path=tmp, num_samples=2, output_dir=out
                )
            self.assertEqual(len(json.loads((out / "attempts.json").read_text())), 2)

    def test_native_records(self):
        real_run = subprocess.run

        def mock_runner(cmd, **kw):
            if cmd[2].endswith("collect.py"):
                return real_run(cmd, **kw)
            self.assertEqual(kw["env"]["IDT_COUNT"], "2")
            self.assertEqual(kw["env"]["IDT_SEED"], "1020")
            dest = Path(cmd[-1])
            dest.mkdir()
            (dest / "slices.jsonl").write_text(
                (json.dumps(dict(status="slices_pending_decode", raw="Si")) + "\n") * 2
            )

        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.run", side_effect=mock_runner):
            result = idt.generate(
                "mattergpt", gpu=0, model_path=tmp, num_samples=2, seed=1020, output_dir=Path(tmp) / "out"
            )
            self.assertEqual(len(result.attempts), 2)
            self.assertEqual(result.structures, [])

    def test_offline_assets(self):
        for card in idt.list_extensions():
            plan=idt.download_extension(card["id"],dry_run=True)
            self.assertTrue(plan["sources"])
            for f in plan["files"]:
                self.assertRegex(f["sha256"],r"^[a-f0-9]{64}$")
                self.assertGreater(f["bytes"],0)
                self.assertFalse(Path(f["path"]).is_absolute())
                self.assertNotIn("..",Path(f["path"]).parts)
        with patch("invdestool.download.fetch_file") as fetch:
            idt.download_extension("unigenx",model_path="/tmp/uni-check")
            self.assertEqual(fetch.call_args.args[1],Path("/tmp/uni-check/csp_mp20.pt"))
            self.assertTrue(idt.generate('adit',download=True,dry_run=True)['download']['files'])
            fetch.assert_called_once()
