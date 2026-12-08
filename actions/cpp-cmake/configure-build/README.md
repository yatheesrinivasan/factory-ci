# CMake configure & build

Configure and build one CMake preset with Ninja, installing missing build tools on demand.

## Overview

This module wraps `cmake --preset <p>` and `cmake --build --preset <p>`, with collapsible log groups.

Presets are the contract between a developer's machine and CI. The exact command a developer runs locally is the command CI runs, so there is no hidden CI-only build logic.

## Prerequisites

- The project is checked out, with a `CMakePresets.json` (version ≥ 6, CMake ≥ 3.25).
- The preset uses `binaryDir: ${sourceDir}/build/${presetName}`.
- `cmake`, `ninja` and a compiler are present. Otherwise they are apt-installed, which needs `sudo` or root. Prefer baking them into the toolchain image.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/cpp-cmake/configure-build@v1.0.0
  id: build
  with:
    preset: ci-gcc-debug
```

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `preset` | **Yes** | — | Configure + build preset name |
| `working-directory` | No | `.` | Directory with `CMakePresets.json` |

## Outputs

| Name | Description |
|---|---|
| `build-dir` | `build/<preset>`, relative to `working-directory` |

## Behaviour on failure

A configure or compile error fails the step. A missing `build/<preset>` directory fails with a hint about `binaryDir`.

## Notes & limitations

Only Ninja-based presets are tested. For legacy Make/custom builds, see the adapter approach in docs/embedded-extension.md.
