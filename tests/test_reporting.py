import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "actions" / "common" / "test-report"))

import junit_summary  # noqa: E402

JUNIT = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="Linux-c++" tests="3" failures="1" disabled="0" skipped="1" hostname="" time="0.1">
  <testcase name="RingBuffer.PushPop" classname="RingBuffer" time="0.01" status="run"/>
  <testcase name="RingBuffer.Overflow" classname="RingBuffer" time="0.02" status="fail">
    <failure message="Failed">Expected equality of these values</failure>
    <system-out>tests/test_ringbuf.cpp:42: Failure</system-out>
  </testcase>
  <testcase name="RingBuffer.Slow" classname="RingBuffer" time="0" status="notrun">
    <skipped message="Disabled"/>
  </testcase>
</testsuite>
"""


class JunitSummaryTests(unittest.TestCase):
    def _write(self, tmp: str) -> Path:
        p = Path(tmp, "junit.xml")
        p.write_text(JUNIT, encoding="utf-8")
        return p

    def test_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            rep = junit_summary.parse(str(self._write(tmp)))
        self.assertEqual((rep.total, rep.passed, rep.failed, rep.skipped), (3, 1, 1, 1))
        self.assertEqual(rep.failures[0][0], "RingBuffer.Overflow")
        self.assertIn("test_ringbuf.cpp:42", rep.failures[0][1])

    def test_markdown_marks_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = junit_summary.markdown(junit_summary.parse(str(self._write(tmp))), "Tests")
        self.assertTrue(md.startswith("## ❌ Tests"))
        self.assertIn("RingBuffer.Overflow", md)

    def test_missing_file_is_a_warning_not_a_crash(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(junit_summary.main(["x", "does-not-exist.xml"]), 0)
        self.assertIn("::warning", out.getvalue())


class BuildInfoTests(unittest.TestCase):
    def test_manifest_links_source_build_artifacts_and_tests(self):
        script = ROOT / "actions" / "common" / "build-info" / "build_info.py"
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            build = ws / "proj" / "build" / "ci"
            build.mkdir(parents=True)
            (build / "CMakeCache.txt").write_text("CMAKE_BUILD_TYPE:STRING=Debug\n", encoding="utf-8")
            (build / "junit.xml").write_text(JUNIT, encoding="utf-8")
            (build / "libdemo.a").write_bytes(b"archive")
            other = ws / "proj" / "build" / "other-preset"
            other.mkdir(parents=True)
            (other / "libdemo.a").write_bytes(b"must not be collected")
            (ws / "proj" / "factory.yaml").write_text("project: {name: demo}\n", encoding="utf-8")
            env = {
                **os.environ,
                "GITHUB_WORKSPACE": str(ws),
                "FI_WORKING_DIRECTORY": "proj",
                "FI_BUILD_DIR": "build/ci",
                "FI_OUTPUT_DIR": "out",
                "FI_PRESET": "ci",
                "FI_PROJECT_NAME": "demo",
                "FI_CONFIG_FILE": "proj/factory.yaml",
                "FI_ARTIFACT_PATHS": '["build/{preset}/lib*.a"]',
                "FI_FACTORY_REF": "v1.2.0",
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            subprocess.run([sys.executable, str(script)], env=env, check=True, capture_output=True)
            info = json.loads((ws / "out" / "build-info.json").read_text(encoding="utf-8"))
            self.assertTrue((ws / "out" / "artifacts" / "build" / "ci" / "libdemo.a").is_file())
            self.assertTrue((ws / "out" / "junit.xml").is_file())
        self.assertEqual(info["build"]["build_type"], "Debug")
        self.assertEqual(info["pipeline"]["factory_ref"], "v1.2.0")
        self.assertEqual(info["tests"], {"total": 3, "failed": 1, "skipped": 1, "passed": 1})
        self.assertEqual(len(info["artifacts"]), 1, "only the current preset's artifacts are collected")
        self.assertEqual(info["artifacts"][0]["path"], "build/ci/libdemo.a")
        self.assertEqual(len(info["artifacts"][0]["sha256"]), 64)
        self.assertEqual(len(info["build"]["config_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
