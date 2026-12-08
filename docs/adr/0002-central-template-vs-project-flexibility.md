# ADR-0002: Thin template + declarative `factory.yaml` + CMake presets, rather than a fat template or free-form pipelines

- **Status:** Accepted
- **Date:** 2026-12

## Context

New projects must start fast with a standard structure: one README and a green CI on the first PR. Teams still differ in compilers, build variants, analysis scope and artifacts. We must decide **what is centrally fixed vs. locally configurable**, and how a template stays useful after day one.

## Decision

1. The **template repository is thin**. It holds the project skeleton (`include/ src/ tests/`), `CMakeLists.txt`, `CMakePresets.json`, `factory.yaml`, a ~10-line `ci.yml`, a DevContainer and an `init_project.py` rename script. **No pipeline logic lives in the template.**
2. Project variability is expressed **declaratively** in `factory.yaml`: presets (one matrix leg each), toolchain image, test/analysis toggles, artifacts. A strict schema is validated with actionable errors. Anything beyond that goes in **hooks**, then **extra jobs** in the repo's own workflow.
3. **CMake presets are the local↔CI contract.** CI runs exactly `cmake --preset X`, `cmake --build --preset X` and `ctest --preset X`, the same commands a developer runs.

| Centrally governed (factory-ci) | Locally configurable (product repo) |
|---|---|
| Stage order, gates, failure semantics, single `CI result` check | Which presets / compilers / build types |
| Evidence format (`junit.xml`, `build-info.json`), retention bounds | Static-analysis scope and language standard |
| Permissions model, action pinning, toolchain image build | Toolchain image *version* (pinned) |
| `factory.yaml` schema and defaults | Artifacts to publish, test timeout |
| Required checks (org rulesets) | Hooks and additional jobs |

## Alternatives considered

| Option | Why not chosen |
|---|---|
| **Fat template** (full pipeline copied in) | Template drift: improvements never reach existing repos |
| **Template engines with update support** (cookiecutter / copier `update`) | Can re-sync files, but needs tooling and merge-conflict handling in every repo. Not needed when the logic is referenced rather than copied. Worth revisiting for non-CI scaffolding (e.g. `.clang-format`) |
| **Inputs-only configuration** (all settings as `with:` inputs) | Works for a few settings, but values get scattered in YAML, can't be validated as a whole, and are less readable. Inputs are kept for *runner/hook* concerns only |
| **Full freedom** (teams write their own pipelines) | Maximum flexibility, but inconsistent gates and evidence. This is the current pain |

## Consequences

- ✅ Day-one setup is "use template → run init script → push". Subsequent platform improvements arrive without touching the repo.
- ✅ Consistency where it matters (gates, evidence, security) and autonomy where teams differ (variants, scope).
- ✅ Config errors fail fast with file-level annotations instead of silently skipping stages.
- ⚠️ The schema is a public API: tightening validation or renaming keys is a **major** version. Schema `version: 1` allows migration.
- ⚠️ Teams that outgrow the declarative model must use hooks or extra jobs. Hooks are opaque to the platform, so recurring hook patterns are a signal to add a module.
- ⚠️ Template changes (e.g. new skeleton files) still only affect *new* repos. That is acceptable because the template carries no pipeline logic.
