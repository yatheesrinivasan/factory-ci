# Golden Path for C/C++: submission summary

**Candidate:** Yathee Srinivasan · **Assignment:** Technical Assignment v2.0, *Design and Implement a Reusable Developer Golden Path* · BGSW Vehicle Motion

| Repository | Role |
|---|---|
| [`factory-ci`](https://github.com/yatheesrinivasan/factory-ci) | **Platform.** Reusable pipeline, composite actions, toolchain image, BVT, all Part B design docs |
| [`cpp-golden-path-template`](https://github.com/yatheesrinivasan/cpp-golden-path-template) | **Golden Path template** (GitHub template repo) and first consumer |
| [`cpp-sample-consumer`](https://github.com/yatheesrinivasan/cpp-sample-consumer) | **Second consumer** with a different build configuration (Part C) |

## The idea in one picture

```text
 product repo (team owns)                     factory-ci (platform owns, versioned vX.Y.Z / vX)
 ┌──────────────────────────────┐   uses: @v1  ┌──────────────────────────────────────────────────┐
 │ src/ include/ tests/         │ ───────────► │ cpp-cmake-pipeline.yml  (reusable workflow)       │
 │ CMakePresets.json  ◄─ same commands locally │   resolve config ─► build&test × presets ─┐      │
 │ factory.yaml  (WHAT to build)│   and in CI  │                  └► static analysis ──────┴► CI result
 │ ci.yml        (10 lines)     │              │ actions/common/*   parse-config · test-report · build-info
 │ .devcontainer ─► toolchain image ◄─────────►│ actions/cpp-cmake/* configure-build · test · static-analysis
 └──────────────────────────────┘              └──────────────────────────────────────────────────┘
```

## Requirement → where it is

Template = [cpp-golden-path-template](https://github.com/yatheesrinivasan/cpp-golden-path-template) · Consumer = [cpp-sample-consumer](https://github.com/yatheesrinivasan/cpp-sample-consumer) · other links point into this repository (factory-ci).

| Requirement | Where |
|---|---|
| A1 Template: layout, component, CMake, unit tests, README | Template: C11 ring buffer, 7 GoogleTest tests, [`CMakePresets.json`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/CMakePresets.json), [`scripts/init_project.py`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/scripts/init_project.py) |
| A2 CI on PR + push to main, build, tests fail job, visible results, artifact | Template [`ci.yml`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/.github/workflows/ci.yml) → [`cpp-cmake-pipeline.yml`](../../.github/workflows/cpp-cmake-pipeline.yml). Job summary tables, annotations, artifacts `<project>-<preset>`. Failing test: [PR #1](https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1) |
| A3 Reusable building block, inputs/outputs, versioning | Reusable workflow + 6 composite actions, documented in the [factory-ci README](../../README.md) and module READMEs. SemVer tags + moving major ([`release.yml`](../../.github/workflows/release.yml), [CHANGELOG](../../CHANGELOG.md)), [BVT](../../.github/workflows/bvt.yml) |
| A4 Onboarding docs | [Template README](https://github.com/yatheesrinivasan/cpp-golden-path-template#readme) §0–6 + troubleshooting. Manual steps eliminated vs remaining prerequisites in §6 |
| B1 Architecture + scale to 100 repos | [docs/architecture.md](../architecture.md) (+ PNGs in [docs/images/](../images/)) |
| B2 Two ADRs | [ADR-0001](../adr/0001-reusable-ci-design-and-versioning.md), [ADR-0002](../adr/0002-central-template-vs-project-flexibility.md) |
| B3 Evolution & governance, metrics | [docs/governance.md](../governance.md) |
| B4 Embedded extension | [docs/embedded-extension.md](../embedded-extension.md) (+ illustrative `cross-arm-cortex-m4` preset/toolchain file in the template) |
| C DevContainer | Template [`.devcontainer/devcontainer.json`](https://github.com/yatheesrinivasan/cpp-golden-path-template/blob/main/.devcontainer/devcontainer.json) uses the **same pinned image** as CI |
| C Second repo consuming the component | [cpp-sample-consumer](https://github.com/yatheesrinivasan/cpp-sample-consumer) |
| C Static analysis, extra checks | cppcheck module with PR annotations. Opt-in sanitizer preset. Config validation |
| CI evidence | [evidence/ci-runs.md](evidence/ci-runs.md) (GitHub Actions run links) + [evidence/local-validation.md](evidence/local-validation.md) (full local run) |

## What works and how it was validated

- **Local developer path:** `cmake --workflow --preset dev` configures, builds and runs 7/7 tests in the toolchain image (GCC 13.3, Clang 18.1, CMake 3.28).
- **CI steps:**
  - Executed locally with the identical commands for `ci-gcc-debug`, `ci-clang-release` and the opt-in `ci-gcc-asan`: all green, cppcheck clean, artifacts + `build-info.json` produced per preset.
  - A deliberately broken assertion yields CTest exit 8, a ❌ test table and an error annotation. The pipeline exits non-zero, so the job fails.
- **Second consumer:** C++17 CLI, two presets on the runner host, 4/4 tests including a CLI smoke test, size report, traceability manifest.
- **Init script:** renaming to `motor_ctrl` builds and passes 7/7.
- **Platform:**
  - 11 unit tests for the Python modules (config validation, JUnit summary, build-info).
  - actionlint (with shellcheck) clean on all workflows.
  - All Mermaid diagrams render.
- **GitHub Actions** (links in `evidence/ci-runs.md`):
  - BVT with two canaries (runner host + toolchain container)
  - template CI green, plus failing-test PR #1 red as intended
  - consumer CI green
- **Real CI found a container-only bug in v1.0.0.** Scripts were referenced via `${{ github.action_path }}`, which is a host path inside container jobs. It was fixed as patch **v1.0.1**, and the template on `@v1` received it without any change. A container-mode canary was added to the BVT to prevent a regression. This is the platform's release model working as designed.

## What is incomplete or conceptual

- Part B4 (cross-compilation, Conan, Make/MTC adapter, Cantata/ECU-TEST, HIL, signed provenance) is **design only**, as the brief allows. The cross preset and toolchain file are illustrative and not built in CI.
- Not implemented:
  - coverage gate
  - CodeQL
  - SBOM / attestations
  - metrics collection job

  The rollout path for each is in `governance.md`.
- Self-hosted runners are supported through the `runner_labels` input but not exercised.

## Key assumptions and trade-offs

- **GitHub Actions + CMake presets + Docker** were chosen because they match the target ecosystem. All of it is free, public tooling, with no Bosch data or infrastructure.
- **Logic referenced, not copied** (ADR-0001). The cost is the `factory_ref` input, needed because a reusable workflow cannot know its own ref; it is documented and kept in sync by Renovate.
- **Declarative `factory.yaml` with strict schema** (ADR-0002). This favours consistency and fast, clear errors over unlimited flexibility; hooks and extra jobs are the escape hatches.
- **Toolchain image pinned by full version** in both DevContainer and CI. This favours reproducibility (and later tool qualification) over automatic upgrades.
- **cppcheck** stands in for a MISRA checker, and **GoogleTest** for Cantata. The CTest/JUnit contract keeps them swappable.

## Time spent

Approximately **TODO-HOURS hours**: implementation ~TODO h, documentation & design ~TODO h, validation ~TODO h.

## Use of AI assistance

TODO-AI: describe honestly how AI assistance was used.
