#!/usr/bin/env python3
"""Validate a Golden Path factory.yaml, apply defaults and emit GitHub Actions outputs.

Usable in two ways:
  * In CI (via action.yml): writes key=value pairs to $GITHUB_OUTPUT and a
    "Resolved configuration" table to $GITHUB_STEP_SUMMARY.
  * Locally:  python3 parse_config.py path/to/factory.yaml
    prints the resolved configuration, or the validation errors, before you push.
"""
from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

import yaml

SCHEMA_VERSION = 1

# key -> (expected type, default). A default of REQUIRED means the key must be set.
REQUIRED = object()
SCHEMA: dict[str, dict[str, tuple[type | tuple[type, ...], Any]]] = {
    "project": {
        "name": (str, REQUIRED),
    },
    "build": {
        "presets": (list, REQUIRED),
        "toolchainImage": (str, ""),
    },
    "test": {
        "enabled": (bool, True),
        "timeoutSeconds": (int, 300),
    },
    "staticAnalysis": {
        "enabled": (bool, False),
        "paths": (list, ["src"]),
        "includeDirs": (list, ["include"]),
        "std": (str, "c11"),
    },
    "artifacts": {
        "paths": (list, []),
        "retentionDays": (int, 14),
    },
}

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
PATH_RE = re.compile(r"^[A-Za-z0-9._/*+{}-]+$")
IMAGE_RE = re.compile(r"^[a-z0-9][a-z0-9._/:@-]*$")
STD_VALUES = {"c89", "c99", "c11", "c17", "c++11", "c++14", "c++17", "c++20"}


class ConfigError(Exception):
    """Raised with a list of human-readable validation errors."""

    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def resolve(raw: Any) -> dict[str, dict[str, Any]]:
    """Return the fully-defaulted config or raise ConfigError listing every problem."""
    errors: list[str] = []
    if not isinstance(raw, dict):
        raise ConfigError(["factory.yaml must be a mapping at the top level"])

    version = raw.get("version", SCHEMA_VERSION)
    if version != SCHEMA_VERSION:
        errors.append(f"version: unsupported schema version {version!r} (supported: {SCHEMA_VERSION})")

    for key in raw:
        if key != "version" and key not in SCHEMA:
            errors.append(f"{key}: unknown section (allowed: version, {', '.join(SCHEMA)})")

    resolved: dict[str, dict[str, Any]] = {}
    for section, fields in SCHEMA.items():
        given = raw.get(section) or {}
        if not isinstance(given, dict):
            errors.append(f"{section}: must be a mapping")
            given = {}
        for key in given:
            if key not in fields:
                errors.append(f"{section}.{key}: unknown key (allowed: {', '.join(fields)})")
        resolved[section] = {}
        for key, (expected, default) in fields.items():
            if key not in given:
                if default is REQUIRED:
                    errors.append(f"{section}.{key}: required")
                resolved[section][key] = None if default is REQUIRED else default
                continue
            value = given[key]
            # bool is a subclass of int; reject True/False where a number is expected.
            if not isinstance(value, expected) or (expected is int and isinstance(value, bool)):
                errors.append(f"{section}.{key}: expected {expected.__name__}, got {type(value).__name__}")
            resolved[section][key] = value

    _check_semantics(resolved, errors)
    if errors:
        raise ConfigError(errors)
    return resolved


def _check_semantics(cfg: dict[str, dict[str, Any]], errors: list[str]) -> None:
    name = cfg["project"]["name"]
    if isinstance(name, str) and not NAME_RE.match(name):
        errors.append("project.name: use letters, digits, '.', '_' or '-' only")

    presets = cfg["build"]["presets"]
    if isinstance(presets, list):
        if not presets:
            errors.append("build.presets: list at least one CMake preset")
        for p in presets:
            if not isinstance(p, str) or not NAME_RE.match(p):
                errors.append(f"build.presets: invalid preset name {p!r}")
        if len(set(map(str, presets))) != len(presets):
            errors.append("build.presets: duplicate preset names")

    image = cfg["build"]["toolchainImage"]
    if isinstance(image, str) and image and not IMAGE_RE.match(image):
        errors.append(f"build.toolchainImage: invalid image reference {image!r}")

    timeout = cfg["test"]["timeoutSeconds"]
    if isinstance(timeout, int) and not 1 <= timeout <= 3600:
        errors.append("test.timeoutSeconds: must be between 1 and 3600")

    for key in ("paths", "includeDirs"):
        for p in cfg["staticAnalysis"][key] or []:
            if not isinstance(p, str) or not PATH_RE.match(p) or p.startswith("/") or ".." in p:
                errors.append(f"staticAnalysis.{key}: invalid relative path {p!r}")
    std = cfg["staticAnalysis"]["std"]
    if isinstance(std, str) and std not in STD_VALUES:
        errors.append(f"staticAnalysis.std: {std!r} not one of {sorted(STD_VALUES)}")
    if cfg["staticAnalysis"]["enabled"] and not cfg["staticAnalysis"]["paths"]:
        errors.append("staticAnalysis.paths: required when staticAnalysis.enabled is true")

    for p in cfg["artifacts"]["paths"] or []:
        if not isinstance(p, str) or not PATH_RE.match(p) or p.startswith("/") or ".." in p:
            errors.append(f"artifacts.paths: invalid relative glob {p!r}")
    days = cfg["artifacts"]["retentionDays"]
    if isinstance(days, int) and not 1 <= days <= 90:
        errors.append("artifacts.retentionDays: must be between 1 and 90")


def to_outputs(cfg: dict[str, dict[str, Any]]) -> dict[str, str]:
    """Flatten the config into the string outputs consumed by the reusable workflow."""
    sa = cfg["staticAnalysis"]
    return {
        "project_name": cfg["project"]["name"],
        "presets": json.dumps(cfg["build"]["presets"], separators=(",", ":")),
        "toolchain_image": cfg["build"]["toolchainImage"],
        "test_enabled": str(cfg["test"]["enabled"]).lower(),
        "test_timeout": str(cfg["test"]["timeoutSeconds"]),
        "static_analysis_enabled": str(sa["enabled"]).lower(),
        "static_analysis_paths": " ".join(sa["paths"]),
        "static_analysis_includes": " ".join(sa["includeDirs"]),
        "static_analysis_std": sa["std"],
        "artifact_paths": json.dumps(cfg["artifacts"]["paths"], separators=(",", ":")),
        "retention_days": str(cfg["artifacts"]["retentionDays"]),
    }


def summary_markdown(path: str, outputs: dict[str, str]) -> str:
    rows = "\n".join(f"| `{k}` | `{v or '(empty)'}` |" for k, v in outputs.items())
    return f"## Resolved configuration (`{path}`)\n\n| Key | Value |\n|---|---|\n{rows}\n"


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else os.environ.get("FACTORY_CONFIG_FILE", "factory.yaml")
    in_ci = "GITHUB_OUTPUT" in os.environ
    if not os.path.isfile(path):
        msg = f"{path} not found. Every Golden Path project needs a factory.yaml (see the template repository)."
        print(f"::error title=factory.yaml::{msg}" if in_ci else f"ERROR: {msg}")
        return 1
    try:
        with open(path, encoding="utf-8") as fh:
            cfg = resolve(yaml.safe_load(fh) or {})
    except yaml.YAMLError as exc:
        print(f"::error file={path},title=factory.yaml::Invalid YAML: {exc}" if in_ci else f"ERROR: invalid YAML: {exc}")
        return 1
    except ConfigError as exc:
        for err in exc.errors:
            print(f"::error file={path},title=factory.yaml::{err}" if in_ci else f"ERROR: {err}")
        return 1

    outputs = to_outputs(cfg)
    if in_ci:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            for key, value in outputs.items():
                fh.write(f"{key}={value}\n")
        if "GITHUB_STEP_SUMMARY" in os.environ:
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
                fh.write(summary_markdown(path, outputs))
    for key, value in outputs.items():
        print(f"{key:26} {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
