# Build info

Stage build artifacts and write `build-info.json` linking source, build configuration, artifacts and test evidence.

## Overview

This module produces the traceability manifest for one build leg. The manifest answers *"which source, built how, with which tools, produced this binary, and what did the tests say?"*

That chain is what functional-safety and ASPICE assessments require, and here it is produced automatically.

The manifest and the staged artifacts are uploaded together as the build artifact.

## Prerequisites

- `python3` and `git` on the runner or in the toolchain image.
- The project is checked out with `fetch-depth: 0` if `source.version` (from `git describe`) should include tags.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/common/build-info@v1.0.0
  if: always()
  with:
    project-name: ringbuf
    preset: ci-gcc-debug
    build-dir: build/ci-gcc-debug
    output-dir: .factory-out/ci-gcc-debug
    artifact-paths: '["build/{preset}/libringbuf.a"]'
```

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `project-name` | **Yes** | — | Project name |
| `preset` | **Yes** | — | CMake preset of this leg |
| `build-dir` | **Yes** | — | Build directory relative to `working-directory` |
| `output-dir` | **Yes** | — | Staging directory relative to the workspace |
| `working-directory` | No | `.` | Project directory |
| `config-file` | No | `factory.yaml` | Recorded by sha256 |
| `artifact-paths` | No | `[]` | JSON array of globs; `{preset}` expands to the current preset |
| `toolchain-image` | No | `""` | Image used for the build |
| `factory-ref` | No | `""` | Pipeline version that produced the build |

## Outputs

| Name | Description |
|---|---|
| `manifest` | Path to `build-info.json` |

## Manifest fields (`factory.build-info/v1`)

| Group | Fields |
|---|---|
| `source` | `repository`, `commit`, `ref`, `version` (`git describe`) |
| `build` | `preset`, `build_type`, `generator`, `c_compiler`, `cxx_compiler` (version strings), `toolchain_file`, `cmake`, `toolchain_image`, `config_sha256` |
| `pipeline` | `factory_ref`, `run_url`, `run_attempt`, `event`, `runner_os` |
| `tests` | `total`, `passed`, `failed`, `skipped` (from `junit.xml`) |
| `artifacts[]` | `path`, `sha256`, `bytes` |

## Behaviour on failure

The step runs with `if: always()` so failed builds still leave evidence. Missing artifacts simply produce an empty list.

## Notes & limitations

- The manifest is not signed. For release builds, add `actions/attest-build-provenance` (SLSA provenance) and store it in an immutable artifact repository (see docs/embedded-extension.md).
