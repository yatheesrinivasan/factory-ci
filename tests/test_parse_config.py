import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "actions" / "common" / "parse-factory-config"))

import parse_config  # noqa: E402

MINIMAL = {"project": {"name": "ringbuf"}, "build": {"presets": ["ci-gcc-debug"]}}


class ResolveTests(unittest.TestCase):
    def test_minimal_config_gets_defaults(self):
        cfg = parse_config.resolve(MINIMAL)
        self.assertTrue(cfg["test"]["enabled"])
        self.assertEqual(cfg["test"]["timeoutSeconds"], 300)
        self.assertFalse(cfg["staticAnalysis"]["enabled"])
        self.assertEqual(cfg["build"]["toolchainImage"], "")
        self.assertEqual(cfg["artifacts"]["retentionDays"], 14)

    def test_outputs_are_flat_strings(self):
        out = parse_config.to_outputs(parse_config.resolve(MINIMAL))
        self.assertEqual(out["presets"], '["ci-gcc-debug"]')
        self.assertEqual(out["test_enabled"], "true")
        self.assertEqual(out["artifact_paths"], "[]")
        self.assertTrue(all(isinstance(v, str) for v in out.values()))

    def test_missing_required_keys_are_all_reported(self):
        with self.assertRaises(parse_config.ConfigError) as ctx:
            parse_config.resolve({})
        joined = "\n".join(ctx.exception.errors)
        self.assertIn("project.name: required", joined)
        self.assertIn("build.presets: required", joined)

    def test_unknown_keys_are_rejected(self):
        bad = {**MINIMAL, "deploy": {}, "test": {"enabeld": True}}
        with self.assertRaises(parse_config.ConfigError) as ctx:
            parse_config.resolve(bad)
        joined = "\n".join(ctx.exception.errors)
        self.assertIn("deploy: unknown section", joined)
        self.assertIn("test.enabeld: unknown key", joined)

    def test_type_and_range_errors(self):
        bad = {
            **MINIMAL,
            "test": {"enabled": "yes", "timeoutSeconds": 0},
            "artifacts": {"retentionDays": True},
        }
        with self.assertRaises(parse_config.ConfigError) as ctx:
            parse_config.resolve(bad)
        joined = "\n".join(ctx.exception.errors)
        self.assertIn("test.enabled: expected bool", joined)
        self.assertIn("test.timeoutSeconds: must be between", joined)
        self.assertIn("artifacts.retentionDays: expected int", joined)

    def test_path_traversal_and_bad_presets_are_rejected(self):
        bad = {
            "project": {"name": "x"},
            "build": {"presets": ["ok", "bad preset", "ok"]},
            "artifacts": {"paths": ["../secrets/*"]},
            "staticAnalysis": {"paths": ["/etc"]},
        }
        with self.assertRaises(parse_config.ConfigError) as ctx:
            parse_config.resolve(bad)
        joined = "\n".join(ctx.exception.errors)
        self.assertIn("invalid preset name 'bad preset'", joined)
        self.assertIn("duplicate preset names", joined)
        self.assertIn("artifacts.paths: invalid relative glob", joined)
        self.assertIn("staticAnalysis.paths: invalid relative path", joined)

    def test_main_writes_github_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp, "factory.yaml")
            cfg.write_text("project: {name: demo}\nbuild: {presets: [a, b]}\n", encoding="utf-8")
            out, summ = Path(tmp, "out"), Path(tmp, "summary")
            env = {"GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(summ)}
            old = {k: os.environ.get(k) for k in env}
            os.environ.update(env)
            try:
                self.assertEqual(parse_config.main(["x", str(cfg)]), 0)
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            lines = dict(line.split("=", 1) for line in out.read_text().splitlines())
            self.assertEqual(json.loads(lines["presets"]), ["a", "b"])
            self.assertIn("Resolved configuration", summ.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
