# factory-ci: Golden Path platform for C/C++

> 📋 **Reviewers (BGSW technical assignment):** start with the **[submission summary](docs/submission/README.md)**. It maps every requirement to its location and links the CI evidence.

Reusable CI building blocks for the Vehicle Motion Software Factory. One `uses:` line gives a C/C++ repository a complete, versioned pipeline. It configures and builds with CMake presets, runs CTest, publishes JUnit reports, runs cppcheck, and uploads artifacts with a traceability manifest.

```yaml
# .github/workflows/ci.yml in any project
jobs:
  ci:
    uses: yatheesrinivasan/factory-ci/.github/workflows/cpp-cmake-pipeline.yml@v1
```

Teams describe *what* to build in `factory.yaml`. This repository owns *how* it is built.

## Repository layout

```text
.github/workflows/
  cpp-cmake-pipeline.yml     Reusable "gold pipeline" (workflow_call), the product consumers use
  bvt.yml                    Platform self-test: lint, script unit tests, canary pipeline run
  release.yml                vX.Y.Z tag → move major tag vX + GitHub release
  toolchain-image.yml        Build & publish the toolchain image to GHCR
actions/
  common/                    Language-agnostic modules
    parse-factory-config/    Validate factory.yaml → typed outputs (+ local CLI)
    test-report/             JUnit → job summary table + annotations
    build-info/              Traceability manifest + artifact staging
  cpp-cmake/                 C/C++ stack modules
    configure-build/         cmake --preset / cmake --build --preset
    test/                    ctest --preset + JUnit, fails on test failure
    static-analysis/         cppcheck → PR annotations
  TEMPLATE.md                README template every module follows
toolchain/                   Dockerfile + VERSION of the shared toolchain image
bvt/hello-lib/               Canary consumer exercised on every platform change
tests/                       Unit tests for the Python modules
docs/                        Architecture, ADRs, governance, embedded extension
```

## How the pipeline works

```mermaid
flowchart LR
  A[Resolve config<br/>parse factory.yaml] --> B1[Build & test<br/>preset 1]
  A --> B2[Build & test<br/>preset N]
  A --> S[Static analysis<br/>cppcheck]
  B1 --> R[CI result<br/>single required check]
  B2 --> R
  S --> R
```

Each *Build & test* leg runs these steps:
1. checkout
2. `pre_build` hook
3. configure & build
4. `post_build` hook
5. CTest (JUnit)
6. test report
7. `post_test` hook
8. `build-info.json`
9. upload artifact `<project>-<preset>`
10. `post_finally` hook

### Reusable workflow inputs

| Input | Default | Purpose |
|---|---|---|
| `config_file` | `factory.yaml` | Config file, relative to `working_directory` |
| `working_directory` | `.` | Project directory (monorepos, BVT canaries) |
| `runner_labels` | `["ubuntu-24.04"]` | JSON runner labels, e.g. `["self-hosted","linux","x64"]` |
| `factory_ref` | `v1` | Ref of the composite actions. Keep it equal to the `@ref` used in `uses:` |
| `factory_repository` | `yatheesrinivasan/factory-ci` | Override for forks/mirrors |
| `pre_build`, `post_build`, `post_test`, `post_finally` | empty | Bash hooks for project-specific steps |

Outputs: `project_name`, `presets`. Hooks receive `FACTORY_PRESET` and `FACTORY_BUILD_DIR`.

### Contract with consumer projects

1. A `factory.yaml` at the project root. See the [reference](actions/common/parse-factory-config/README.md).
2. `CMakePresets.json` defines configure, build **and** test presets with the same name for every preset listed in `factory.yaml`.
3. Presets use `binaryDir: ${sourceDir}/build/${presetName}`.
4. Tests are registered with CTest. Any framework works: GoogleTest, Unity, a plain executable, or later a qualified tool.

## Versioning and releases

| Ref | Who uses it | Moves? |
|---|---|---|
| `vX.Y.Z` (e.g. `v1.2.0`) | Safety-relevant repos that need exact reproducibility; Renovate proposes bumps | Never |
| `vX` (e.g. `v1`) | Most repos: get compatible fixes and features automatically | Yes, on every `vX.Y.Z` release |
| commit SHA | Audits / maximum supply-chain strictness | Never |

- **SemVer contract:** removing or renaming an input or output, changing a default's behaviour, or tightening `factory.yaml` validation is a **major** release. Adding an optional input or a new module is **minor**. Fixes are **patch**.
- **Release process:**
  1. Merge to `main` (BVT green).
  2. Push tag `vX.Y.Z`.
  3. `release.yml` moves `vX` and publishes notes.
- **Breaking changes** ship as `v2` while `v1` keeps receiving fixes for an announced deprecation window. Teams migrate with a Renovate PR.

## Developing the platform

```bash
python -m pip install -r actions/common/parse-factory-config/requirements.txt
python -m unittest discover -s tests -v                        # script unit tests
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.7 # workflow lint
python actions/common/parse-factory-config/parse_config.py bvt/hello-lib/factory.yaml
```

To add a module:
1. Create `actions/<family>/<module>/action.yml`.
2. Add a README from [TEMPLATE.md](actions/TEMPLATE.md).
3. Add tests.
4. Wire it into the pipeline behind a `factory.yaml` flag (default off ⇒ minor release).
5. Make sure the BVT is green.

Changes to `.github/` and `actions/` require CODEOWNERS approval.

## Design documents

- [Architecture and scaling](docs/architecture.md)
- [ADR-0001: Reusable workflow + composite actions, versioned centrally](docs/adr/0001-reusable-ci-design-and-versioning.md)
- [ADR-0002: Thin template + declarative config instead of copied pipelines](docs/adr/0002-central-template-vs-project-flexibility.md)
- [Governance, rollout and metrics](docs/governance.md)
- [Embedded automotive extension](docs/embedded-extension.md)
- [Submission summary + CI evidence](docs/submission/README.md)
