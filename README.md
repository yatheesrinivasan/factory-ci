# factory-ci

Reusable GitHub Actions CI for C/C++ projects built with CMake presets. Part of the Golden Path: projects start from [cpp-golden-path-template](https://github.com/yatheesrinivasan/cpp-golden-path-template) and get CI with one line.

> Reviewers: the submission summary and CI evidence are in [docs/submission](docs/submission/README.md).

```yaml
# .github/workflows/ci.yml in a project
jobs:
  ci:
    uses: yatheesrinivasan/factory-ci/.github/workflows/cpp-cmake-pipeline.yml@v1
```

The project says what to build in `factory.yaml`; this repo defines how.

## What the pipeline does

| Job | What happens |
|---|---|
| Resolve config | Reads `factory.yaml`, fills in defaults, rejects unknown keys and wrong types |
| Build & test (one job per preset) | `cmake --preset`, `cmake --build --preset`, `ctest --preset` -> test summary, `build-info.json`, uploaded artifact `<project>-<preset>` |
| Static analysis (optional) | cppcheck, with findings as annotations on the PR |
| CI result | One check that is green only if everything passed; use it as the required check |

Build jobs run inside the toolchain image from `factory.yaml` (`build.toolchainImage`), or directly on the runner if it is empty.

### Workflow inputs (all optional)

| Input | Default | Use |
|---|---|---|
| `config_file` | `factory.yaml` | Config file name |
| `working_directory` | `.` | Project in a sub-folder |
| `runner_labels` | `["ubuntu-24.04"]` | e.g. `["self-hosted","linux"]` |
| `factory_ref` | `v1` | Version of the actions; set it to the same value when pinning an exact version |
| `pre_build`, `post_build`, `post_test`, `post_finally` | - | Extra shell commands. `FACTORY_PRESET` and `FACTORY_BUILD_DIR` are available |

### `factory.yaml`

```yaml
project:
  name: ringbuf                 # required
build:
  presets: [ci-gcc-debug]       # required; one build job per preset
  toolchainImage: ""            # container image, "" = runner host
test:
  enabled: true
  timeoutSeconds: 300
staticAnalysis:
  enabled: false
  paths: [src]
  includeDirs: [include]
  std: c11
artifacts:
  paths: [build/{preset}/libringbuf.a]   # {preset} = current build job
  retentionDays: 14
traceability:
  requirements: requirements.yaml       # optional: link requirements to tests
```

Check a config locally with `python3 actions/common/parse-factory-config/parse_config.py factory.yaml`.

### Requirements on the project
- `CMakePresets.json` with configure, build and test presets of the same name for every preset listed.
- Presets use `"binaryDir": "${sourceDir}/build/${presetName}"`.
- Tests are registered with CTest. Any test framework works.

### Requirement traceability (optional)

With `traceability.requirements` set, every build links each requirement in that file (one `ID: text` per line) to the tests whose name contains the ID (`REQ-RB-003` matches `ReqRb003RejectsPushWhenFull`). The result goes into `build-info.json` and the run summary; requirements without a passing test get a warning.

### Platform report

`platform-report.yml` runs weekly (or manually) and lists every repository that calls this pipeline with its version, last result, success rate, CI time p50/p90 and time to first green build. Locally: `GH_TOKEN=... python3 tools/platform_report.py <owner>`.

## Layout

```text
.github/workflows/cpp-cmake-pipeline.yml   the reusable pipeline
.github/workflows/bvt.yml                  self-test: lint, script tests, pipeline run on bvt/hello-lib
.github/workflows/release.yml              tag vX.Y.Z -> move vX, create release
.github/workflows/toolchain-image.yml      build and publish the toolchain image
.github/workflows/platform-report.yml      weekly report: who uses which version, success rate, CI time
tools/platform_report.py                   the report script (also runs locally)
actions/common/                            parse-factory-config, test-report, build-info
actions/cpp-cmake/                         configure-build, test, static-analysis
toolchain/                                 Dockerfile + VERSION of the toolchain image
bvt/hello-lib/                             small project used by the self-test
tests/                                     tests for the Python scripts
docs/                                      design notes and ADRs
```

## Versions

- `@v1` follows the latest 1.x release. `@v1.1.0` (or a commit SHA) stays fixed.
- Fixes are patch releases, new optional features are minor releases, and anything that can break a repo (removed input, stricter config check) is a new major version.
- To release: merge to `main` with a green BVT, then push a tag `vX.Y.Z`. `release.yml` moves `vX`. See [CHANGELOG.md](CHANGELOG.md).

## Working on this repo

```bash
pip install -r actions/common/parse-factory-config/requirements.txt
python -m unittest discover -s tests
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.7
```

Design notes: [docs/design.md](docs/design.md). Decisions: [docs/adr](docs/adr/)
