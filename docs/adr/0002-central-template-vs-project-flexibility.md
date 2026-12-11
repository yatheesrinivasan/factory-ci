# ADR-0002: Thin template plus a small config file, instead of a full pipeline per project

**Status:** accepted

## Context
New projects should start quickly with a standard layout and working CI. Teams still need different compilers, build variants, analysis scope and artifacts. We need to decide what is fixed centrally, what teams configure, and how a template stays useful after day one.

## Decision
- The template repo contains only the project skeleton:
  - `include/`, `src/`, `tests/`
  - `CMakeLists.txt` and `CMakePresets.json`
  - `factory.yaml`
  - a ~10-line `ci.yml`
  - a DevContainer and a rename script

  It contains no pipeline logic.
- Per-project differences go into `factory.yaml`: presets, toolchain image, test and analysis settings, artifacts. Unknown keys are rejected so typos are caught. Anything beyond that uses hooks or extra jobs.
- CMake presets are the contract between local builds and CI: CI runs exactly `cmake --preset`, `cmake --build --preset` and `ctest --preset`.

## Alternatives considered
- **Template containing the whole pipeline:** fixes never reach repos created earlier.
- **cookiecutter/copier with template updates:** can re-sync files, but adds tooling and merge conflicts to every repo. Not needed when the pipeline is referenced rather than copied.
- **Only workflow inputs, no config file:** fine for two or three settings, but values get scattered across YAML and are harder to read. Inputs are kept for runner and hook settings.
- **Teams write their own pipelines:** most flexible, but it is the current situation, with inconsistent checks.

## Consequences
- Starting a project is "use template -> run the rename script -> push", and later pipeline improvements arrive automatically.
- Gates, output format and security are consistent; teams choose variants, scope and artifacts.
- The `factory.yaml` keys are effectively a public API: removing or renaming one is a major version.
- Hooks are opaque to the platform. If the same hook shows up in many repos, it should become a module.
- Changes to the template's skeleton only affect new repos. That is acceptable because the skeleton has no pipeline logic.
