# Submission summary: Developer Golden Path for C/C++

**Candidate:** Yathee Srinivasan · **Assignment:** Technical Assignment v2.0, *Design and Implement a Reusable Developer Golden Path* (BGSW, Vehicle Motion)

| Repository | Role |
|---|---|
| [factory-ci](https://github.com/yatheesrinivasan/factory-ci) | Reusable CI pipeline, its actions, toolchain image, design notes and ADRs |
| [cpp-golden-path-template](https://github.com/yatheesrinivasan/cpp-golden-path-template) | Template repository for new C/C++ components; first user of the pipeline |
| [cpp-sample-consumer](https://github.com/yatheesrinivasan/cpp-sample-consumer) | Second project with a different build configuration using the same pipeline |

**Idea in one sentence:** a project describes *what* to build in `factory.yaml` and calls the shared pipeline with one `uses:` line; the pipeline (versioned in factory-ci) defines *how*. Local builds and CI use the same CMake presets and the same container image.

## Where each requirement is

| Requirement | Where |
|---|---|
| A1 Template | [cpp-golden-path-template](https://github.com/yatheesrinivasan/cpp-golden-path-template): C11 ring buffer, 7 GoogleTest tests, [`CMakePresets.json`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/CMakePresets.json), README |
| A2 CI | Template [`ci.yml`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/.github/workflows/ci.yml) → [`cpp-cmake-pipeline.yml`](../../.github/workflows/cpp-cmake-pipeline.yml). Runs on PR and push to `main`, summary per preset, artifacts. Failing test: [PR #1](https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1) |
| A3 Reusable building block | Reusable workflow + composite actions in factory-ci. Inputs, `factory.yaml` and versioning are in the [README](../../README.md). Release by tag ([`release.yml`](../../.github/workflows/release.yml), [CHANGELOG](../../CHANGELOG.md)). Second consumer: [cpp-sample-consumer](https://github.com/yatheesrinivasan/cpp-sample-consumer) |
| A4 Onboarding | [Template README](https://github.com/yatheesrinivasan/cpp-golden-path-template#readme) |
| B1 Architecture and scale | [design.md §1](../design.md#1-architecture-b1) |
| B2 Two ADRs | [ADR-0001](../adr/0001-reusable-ci-design-and-versioning.md), [ADR-0002](../adr/0002-central-template-vs-project-flexibility.md) |
| B3 Evolution and governance | [design.md §2](../design.md#2-evolution-and-governance-b3) |
| B4 Embedded extension | [design.md §3](../design.md#3-embedded-automotive-extension-b4), plus the illustrative cross preset in the template |
| C (optional) | Dev container using the CI image, second consumer repo, cppcheck, opt-in sanitizer preset |
| CI evidence | [evidence/ci-runs.md](evidence/ci-runs.md), [evidence/local-validation.md](evidence/local-validation.md) |

## What works and how it was checked

- **Locally** (inside the toolchain image):
  - `cmake --workflow --preset dev` builds and passes 7/7 tests
  - the CI presets (GCC Debug, Clang Release, ASan) build and pass
  - cppcheck is clean
  - a broken assertion makes ctest exit non-zero
- **On GitHub Actions:**
  - template green in the container on two presets
  - PR #1 red because of the failing test
  - consumer green on the runner with two different presets
  - factory-ci self-test (lint, script tests, pipeline on a sample project on the runner and in the container) green
  - a new project created from the template ([motor-ctrl](https://github.com/yatheesrinivasan/motor-ctrl)) went from "Use this template" to a green CI run in **1 min 35 s**
  - adding one line to its `factory.yaml` produced a third build job (sanitizers) with no workflow change
  - the template builds with networking disabled inside the toolchain image (GoogleTest is preinstalled)
- **Real CI found a bug:** in container jobs `${{ github.action_path }}` points to a path that only exists on the runner. It was fixed in v1.0.1. The template (on `@v1`) picked up the fix with no change of its own, and the self-test now also runs in the container. v1.1.0 then simplified the internals without changing any inputs, and v1.2.0 added config type checks and a toolchain image whose builds work offline.

## Not done / conceptual

- B4 is a design only (cross builds, Conan, Make/MTC adapter, Cantata/ECU-TEST, HIL, signed provenance), as the brief allows.
- No coverage gate, CodeQL or metrics collection yet. How they would be introduced is described in design.md §2.
- Self-hosted runners are supported through `runner_labels` but were not used.

## Assumptions and trade-offs

- **GitHub Actions, CMake presets and Docker:** these match the tools named in the role; everything used is free and public.
- **Referenced, not copied:** fixes reach every repo, at the cost of a `factory_ref` input that exact pins must keep in sync (ADR-0001).
- **Small config file:** consistency and clear errors over unlimited flexibility; hooks and extra jobs cover special cases (ADR-0002).
- **Toolchain image pinned by full version:** reproducible builds over automatic upgrades.
- **Stand-ins:** cppcheck stands in for a MISRA checker, and GoogleTest for a qualified unit-test tool. The pipeline only depends on CTest and JUnit.

## Time spent

Approximately **TODO-HOURS hours**.

## Use of AI assistance

TODO-AI: describe honestly how AI assistance was used.
