# Parse factory config

Validate `factory.yaml`, apply platform defaults and expose one output per pipeline setting.

## Overview

This module is the first step of the gold pipeline. It turns the team's declarative `factory.yaml` into typed outputs that drive the rest of the run: the build matrix, the container image, and which stages are enabled.

It reports **every** validation error at once, as annotations on the file, so a typo like `staticAnalysys` fails fast with a clear message. Without validation it would silently do nothing. The same script runs locally as a CLI.

## Prerequisites

- The repository is checked out.
- The runner can install `PyYAML` from PyPI (or a mirror) via `actions/setup-python`.
- Job permissions: `contents: read`.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/common/parse-factory-config@v1.0.0
  id: cfg
  with:
    config-file: factory.yaml
```

Run it locally before pushing:

```bash
pip install PyYAML
python3 actions/common/parse-factory-config/parse_config.py path/to/factory.yaml
```

## `factory.yaml` reference (schema version 1)

| Key | Type | Default | Description |
|---|---|---|---|
| `version` | int | `1` | Schema version |
| `project.name` | string | **required** | Used in artifact names and the manifest |
| `build.presets` | list | **required** | CMake presets. **One CI matrix leg per entry** |
| `build.toolchainImage` | string | `""` | Container image for build/analysis jobs; `""` = runner host. Pin a full version |
| `test.enabled` | bool | `true` | Run `ctest --preset <preset>` |
| `test.timeoutSeconds` | int | `300` | Per-test timeout (1–3600) |
| `staticAnalysis.enabled` | bool | `false` | Run cppcheck as a separate job |
| `staticAnalysis.paths` | list | `[src]` | Source paths to analyse |
| `staticAnalysis.includeDirs` | list | `[include]` | Include directories |
| `staticAnalysis.std` | string | `c11` | One of `c89 c99 c11 c17 c++11 c++14 c++17 c++20` |
| `artifacts.paths` | list | `[]` | Globs relative to the project; `{preset}` = current leg |
| `artifacts.retentionDays` | int | `14` | Artifact retention (1–90) |

Unknown sections or keys are errors. Paths must be relative and must not contain `..`.

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `config-file` | No | `factory.yaml` | Path to the config, relative to the workspace |

## Outputs

These outputs mirror the table above: `project_name`, `presets` (compact JSON), `toolchain_image`, `test_enabled`, `test_timeout`, `static_analysis_enabled`, `static_analysis_paths`, `static_analysis_includes`, `static_analysis_std`, `artifact_paths` (compact JSON), `retention_days`.

## Behaviour on failure

A missing file, invalid YAML, or any schema error fails the step and annotates `factory.yaml`. On success, a "Resolved configuration" table is added to the job summary.

## Notes & limitations

- Schema changes that reject previously valid files are **major** releases of factory-ci.
