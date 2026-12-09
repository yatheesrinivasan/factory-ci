import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = ROOT / "actions" / "common"
sys.path.insert(0, str(ACTIONS / "parse-factory-config"))
sys.path.insert(0, str(ACTIONS / "test-report"))

import junit_summary  # noqa: E402
import parse_config  # noqa: E402

JUNIT = """<testsuite>
  <testcase name="FifoOrder"/>
  <testcase name="Overflow"><failure message="Failed"/></testcase>
</testsuite>"""


def write(directory, name, text):
    path = Path(directory, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class ParseConfigTests(unittest.TestCase):
    def test_defaults_are_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg, errors = parse_config.load(write(tmp, "f.yaml", "project: {name: demo}\nbuild: {presets: [a, b]}\n"))
        self.assertEqual(errors, [])
        out = parse_config.outputs(cfg)
        self.assertEqual(json.loads(out["presets"]), ["a", "b"])
        self.assertEqual(out["test_enabled"], "true")
        self.assertEqual(out["toolchain_image"], "")

    def test_typos_and_missing_keys_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, errors = parse_config.load(write(tmp, "f.yaml", "test: {enabeld: true}\n"))
        text = "\n".join(errors)
        self.assertIn("test.enabeld: unknown key", text)
        self.assertIn("project.name: required", text)
        self.assertIn("build.presets", text)

    def test_paths_must_stay_inside_the_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, errors = parse_config.load(write(tmp, "f.yaml",
                "project: {name: x}\nbuild: {presets: [a]}\nartifacts: {paths: ['../secret']}\n"))
        self.assertTrue(any("relative" in e for e in errors))

    def test_wrong_types_and_ranges_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, errors = parse_config.load(write(tmp, "f.yaml",
                "project: {name: x}\nbuild: {presets: [a]}\n"
                "test: {enabled: 'yes', timeoutSeconds: 0}\nartifacts: {retentionDays: true}\n"))
        text = "\n".join(errors)
        self.assertIn("test.enabled: expected bool, got str", text)
        self.assertIn("test.timeoutSeconds: must be 1-3600", text)
        self.assertIn("artifacts.retentionDays: expected int, got bool", text)


class ReportingTests(unittest.TestCase):
    def test_junit_summary_counts_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            total, failed = junit_summary.summarize(write(tmp, "junit.xml", JUNIT))
        self.assertEqual((total, failed), (2, ["Overflow"]))

    def test_build_info_collects_only_this_preset(self):
        script = ACTIONS / "build-info" / "build_info.py"
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "build/ci/libdemo.a", "this preset")
            write(tmp, "build/other/libdemo.a", "another preset")
            write(tmp, "build/ci/junit.xml", JUNIT)
            env = {**os.environ, "GITHUB_WORKSPACE": tmp, "FI_PRESET": "ci", "FI_BUILD_DIR": "build/ci",
                   "FI_OUTPUT_DIR": "out", "FI_ARTIFACT_PATHS": '["build/{preset}/*.a"]'}
            subprocess.run([sys.executable, str(script)], env=env, check=True, capture_output=True)
            info = json.loads(Path(tmp, "out", "build-info.json").read_text(encoding="utf-8"))
        self.assertEqual([a["file"] for a in info["artifacts"]], ["libdemo.a"])
        self.assertEqual(info["tests"], {"total": 2, "failed": 1})


if __name__ == "__main__":
    unittest.main()
