# Changelog

## 1.3.0
- Optional requirement traceability: `traceability.requirements` in `factory.yaml` links each requirement to the tests that contain its ID; results in `build-info.json` and the run summary.
- `platform-report.yml` + `tools/platform_report.py`: weekly report of pipeline versions in use, success rate, CI time p50/p90 and time to first green build.

## 1.2.0
- `factory.yaml` values are also checked for type and range (e.g. `enabled: "yes"`, `timeoutSeconds: 0`). Only values that could never have produced a working build are rejected, so no working repo is affected (minor release).
- Toolchain image 1.1.0: Ubuntu base pinned by digest; GoogleTest preinstalled. The template uses it when present (`FIND_PACKAGE_ARGS`), so container builds need no download and work offline.

## 1.1.1
- `build-info.json` also records `pipeline_commit`, the exact factory-ci commit that built the artifact (`pipeline_version` alone can be the moving `v1`).

## 1.1.0
- Simpler internals with no change to inputs or `factory.yaml` keys: shorter config parser, test report and build-info scripts.
- Design docs merged into `docs/design.md`; module READMEs replaced by one table in the README.
- `build-info.json` now records the compiler actually used by the preset (from `CMakeCache.txt`).

## 1.0.1
- Fix: actions call their scripts through `$GITHUB_ACTION_PATH`. `${{ github.action_path }}` is the runner's path, which doesn't exist inside container jobs, so the test report and build-info steps failed there.
- Tool installs on the runner try the cached apt package lists before running `apt-get update` (which took ~4 minutes).
- BVT also runs the pipeline inside the toolchain container (`bvt/hello-lib/factory-container.yaml`).

## 1.0.0
- Reusable workflow `cpp-cmake-pipeline.yml` with config, build & test per preset, cppcheck and a single `CI result` check.
- Actions: parse-factory-config, test-report, build-info, configure-build, test, static-analysis.
- Hooks `pre_build`, `post_build`, `post_test`, `post_finally`.
- Toolchain image `factory-toolchain:1.0.0` (GCC 13, Clang 18, CMake 3.28, Ninja, cppcheck 2.13).
- BVT and release workflows.
