# Submission summary: Developer Golden Path for C/C++

**Candidate:** Yathee Srinivasan, **Assignment:** Technical Assignment v2.0, *Design and Implement a Reusable Developer Golden Path* (BGSW, Vehicle Motion)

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
| A2 CI | Template [`ci.yml`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/.github/workflows/ci.yml) -> [`cpp-cmake-pipeline.yml`](../../.github/workflows/cpp-cmake-pipeline.yml). Runs on PR and push to `main`, summary per preset, artifacts. Failing test: [PR #1](https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1) |
| A3 Reusable building block | Reusable workflow + composite actions in factory-ci. Inputs, `factory.yaml` and versioning are in the [README](../../README.md). Release by tag ([`release.yml`](../../.github/workflows/release.yml), [CHANGELOG](../../CHANGELOG.md)). Second consumer: [cpp-sample-consumer](https://github.com/yatheesrinivasan/cpp-sample-consumer) |
| A4 Onboarding | [Template README](https://github.com/yatheesrinivasan/cpp-golden-path-template#readme) |
| B1 Architecture and scale | [design.md, section 1](../design.md#1-architecture-b1) |
| B2 Two ADRs | [ADR-0001](../adr/0001-reusable-ci-design-and-versioning.md), [ADR-0002](../adr/0002-central-template-vs-project-flexibility.md) |
| B3 Evolution and governance | [design.md, section 2](../design.md#2-evolution-and-governance-b3) |
| B4 Embedded extension | [design.md, section 3](../design.md#3-embedded-automotive-extension-b4), plus the illustrative cross preset in the template |
| C (optional) | Dev container using the CI image, second consumer repo, cppcheck, opt-in sanitizer preset; value and maintenance cost [below](#optional-enhancements-value-and-maintenance-cost) |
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
  - requirement traceability: the template's 7 requirements show "7/7 verified by passing tests"; on PR #1 the table shows REQ-RB-003 failed
  - the weekly platform report lists every repo using the pipeline with its version, success rate, CI time p50/p90 and time to first green
- **Real CI found a bug:** in container jobs `${{ github.action_path }}` points to a path that only exists on the runner. It was fixed in v1.0.1. The template (on `@v1`) picked up the fix with no change of its own, and the self-test now also runs in the container. v1.1.0 then simplified the internals without changing any inputs, and v1.2.0 added config type checks and a toolchain image whose builds work offline.

## Optional enhancements: value and maintenance cost

| Enhancement | Value | Maintenance cost |
|---|---|---|
| **Dev container** using the CI toolchain image | Onboarding is "open the folder"; local results match CI; no compiler install on Windows laptops | Low: bump the image tag together with `factory.yaml` when the toolchain changes (a visible PR). Verified with the Dev Containers CLI: build + 7/7 tests in about 30 s |
| **Toolchain image** (pinned base, GoogleTest preinstalled) | Same compilers everywhere; builds work offline; compiler upgrades are versioned and reviewed | Medium: rebuild and test a new image version for security updates or compiler upgrades (a few times a year) |
| **Second consumer repository** | Proves reuse with a different configuration and the exact-pin versioning style | Low: Renovate PRs when the pipeline releases |
| **Static analysis** (cppcheck, PR annotations) | Catches common C/C++ mistakes on the changed line before review | Low: occasional suppressions or tool upgrades with the image; a qualified MISRA tool would replace it later |
| **Extra tests and feedback** (7 unit tests, CLI smoke test, opt-in ASan/UBSan preset, run summary, single `CI result` check, cancelling outdated runs) | Faster, clearer feedback; memory errors found early; one stable required check | Low: the tests evolve with the code; the presets are plain CMake |
| **Self-test of the platform** (sample project on the runner and in the container) and **traceability record** (`build-info.json`) | Platform changes are proven before release; every binary can be traced to commit, compiler, image and pipeline version | Low: one small sample project; the record format is versioned with the pipeline |
| **Requirement -> test traceability** (optional `requirements.yaml`) | Each requirement is linked to the tests that verify it, per build: the evidence ISO 26262 / ASPICE (SWE.4, SWE.6) reviews ask for, produced automatically | Low: one line per requirement, and the ID in the test name; about 30 lines in build-info |
| **Platform report** (weekly) | Shows which repos use which pipeline version (for deprecations) and the DX metrics from design.md section 2 as measured numbers | Low: about 80 lines of standard-library Python; read-only API calls |
| *Not done:* caching (ccache) and dependency/security scanning | Small for projects of this size | Would be added with real codebases: caching as a module, scanning report-only first (see design.md section 2) |

`renovate.json` is in the consumer repo, but takes effect only once the Renovate app is installed for the organisation.

## Not done / conceptual

- B4 is a design only (cross builds, Conan, Make/MTC adapter, Cantata/ECU-TEST, HIL, signed provenance), as the brief allows.
- No coverage gate, CodeQL or metrics collection yet. How they would be introduced is described in design.md section 2.
- Self-hosted runners are supported through `runner_labels` but were not used.

## Assumptions and trade-offs

- **GitHub Actions, CMake presets and Docker:** these match the tools named in the role; everything used is free and public.
- **Referenced, not copied:** fixes reach every repo, at the cost of a `factory_ref` input that exact pins must keep in sync (ADR-0001).
- **Small config file:** consistency and clear errors over unlimited flexibility; hooks and extra jobs cover special cases (ADR-0002).
- **Toolchain image pinned by full version:** reproducible builds over automatic upgrades.
- **Stand-ins:** cppcheck stands in for a MISRA checker, and GoogleTest for a qualified unit-test tool. The pipeline only depends on CTest and JUnit.

## Time spent

Approximately **8 hours** over three days.

## Use of AI assistance

The design decisions are mine: the overall approach (one config file per repo, a reusable pipeline, small composable actions, hooks, self-tests before each release, versioning, a shared toolchain image), the trade-offs in the ADRs, what to leave out, and which optional extras to build. They come from my experience running a shared CI platform at my current company. Also I used AI to bring up workflow syntax and documentation from my direction, and checked and debugged the workflows in CI.
