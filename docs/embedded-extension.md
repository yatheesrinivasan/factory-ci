# Embedded automotive development extension (B4)

Conceptual design. **Assumptions:**
- No licences, hardware or cross-compilers are available for this exercise.
- Commercial tools (Cantata, ECU-TEST, MISRA checkers) provide CLI/batch modes and machine-readable reports, as their vendors document.
- An Artifactory-like binary repository and self-hosted runners would be provided by the organisation.

## Principle

Every embedded capability plugs into an extension point that already exists in the Golden Path. No new pipeline concept is needed:

| Extension point | Today | Embedded use |
|---|---|---|
| CMake **preset** | `ci-gcc-debug`, `ci-gcc-asan` | One preset per target/ECU variant (`cross-arm-cortex-m4` is already in the template) |
| **Toolchain image** | host GCC/Clang | One image per cross-compiler + version |
| **Runner labels** | `ubuntu-24.04` | `[self-hosted, linux, build]`, `[self-hosted, windows, cantata]`, `[self-hosted, hil, rig-07]` |
| **CTest** contract | GoogleTest / plain harness | Wrappers around qualified tools, simulators, ECU-TEST |
| **build-info.json** | source → build → artifacts → tests | + requirement IDs, tool versions/qualification, signed provenance |

## 1. Cross-compilation and target-specific toolchains

- Each target gets a **CMake toolchain file** (`cmake/toolchains/<target>.cmake`) plus a **preset** referencing it. The matrix in `factory.yaml` then lists host presets *and* target presets.
- Each compiler + version is a **toolchain image** (e.g. `factory-toolchain-arm-gcc:13.2.0-1`, `…-tasking:6.3r1-1`). Image tags are immutable, and the image version is recorded in `build-info.json`. This is a prerequisite for ISO 26262 tool qualification ("which exact compiler built this?").
- **Licensed compilers** (TASKING, GHS, HighTec) are installed in images that point to a licence server. Those jobs run on a runner pool inside the licence network.
- Target builds can't run unit tests on the host. They need a factory.yaml extension `test.presets` so they only build, *or* tests run via an instruction-set simulator (QEMU) through `CMAKE_CROSSCOMPILING_EMULATOR`. The template's `gtest_discover_tests(... DISCOVERY_MODE PRE_TEST)` already supports that.
- A `post_build` hook (or a future `size-report` module) publishes **flash/RAM footprint** per target. The consumer example already shows `size` output in the job summary.

## 2. Conan-based dependency management

- A new module `cpp-cmake/conan-install` runs `conan install . --lockfile=conan.lock -pr:h <host-profile> -pr:b <build-profile> --build=missing` **before** configure. It generates `conan_toolchain.cmake`, which presets reference via `toolchainFile`.
- `factory.yaml` gains a `dependencies: { manager: conan, hostProfile: ..., buildProfile: ..., lockfile: conan.lock }` section (minor release; default `none`).
- **Profiles** live centrally (a `conan-config` repo, installed with `conan config install`), so compiler settings are identical across teams. **Lockfiles** live in each repo for reproducibility.
- **Artifactory remotes:** prebuilt binaries are reused by `package_id`. Packages are promoted `dev → test → release` repositories, and release builds may only resolve from `release`.
- The resolved dependency graph (`conan graph info --format=json`) is added to `build-info.json` and an SBOM.

## 3. Existing CMake/Make or custom (e.g. MTC) builds

- **Adapter contract:** a repo that can't move to CMake presets provides three entry points, e.g. `ci/build.sh <variant>`, `ci/test.sh <variant>` and `ci/package.sh <variant>`. These write `junit.xml` and artifacts to agreed paths.
- A sibling reusable workflow `script-adapter-pipeline.yml` reuses **all** `common/*` modules (config, test report, build-info, upload) and swaps only the `cpp-cmake/*` steps.
- Legacy builds get the same gates and evidence on day one, and teams migrate the build system on their own schedule.
- Approach for MTC: learn it from its owners, wrap it with the adapter, measure build times, then improve incrementally (ccache, parallelism, caching). No big-bang rewrite.

## 4. Automotive test tools (Cantata, ECU-TEST)

| Level | Tool | Where it runs | Integration |
|---|---|---|---|
| Unit (+ MC/DC coverage) | Cantata | Windows/Linux self-hosted pool sized to licence count (`[self-hosted, cantata]`) | Module `test-cantata`: run in batch mode, convert results to JUnit for `test-report`, archive the native report and coverage as evidence |
| Static / coding rules | MISRA C checker (e.g. Helix QAC, Polyspace, Axivion) | Linux pool / licence server | Replaces or augments the cppcheck module. Gate on *new* violations vs. baseline |
| SIL | Virtual ECU / simulation in containers | Linux pool | `ctest` fixtures or ECU-TEST in SIL mode, on merge to `main` |
| HIL | ECU-TEST + test rig | One runner per rig (`[self-hosted, hil, <rig>]`), one job at a time | Nightly / release-candidate workflow, separate from PR CI. Rig health check before tests. Results as JUnit + native reports |

The PR pipeline stays fast (build + static + unit). SIL runs on merge, and HIL runs nightly or for release candidates. This follows the test pyramid.

## 5. Traceability: source → configuration → artifacts → evidence

`build-info.json` already records:
- commit, ref, `git describe` version
- preset, build type, compiler version strings, toolchain image
- the `factory.yaml` hash and the pipeline version (`factory_ref`)
- run URL
- artifact SHA-256 values
- test counts, with `junit.xml` stored alongside

Extensions for safety and ASPICE evidence:

1. **Requirement links:** test names or tags carry requirement IDs (e.g. `REQ-BRK-123`). The test-report module extracts them into a `requirements → tests → result` table, exportable to the ALM tool (Polarion / codebeamer).
2. **Tool versions + qualification status** of every tool in the image (an image label plus a manifest), referenced from `build-info.json`.
3. **Signed provenance:** `actions/attest-build-provenance` (SLSA) on release artifacts, plus an SBOM.
4. **Immutable release baseline:** on a release tag, artifacts, `build-info.json`, test and coverage reports and the Conan lockfile are promoted together to a write-once Artifactory repository with long retention. CI scratch artifacts keep short retention.

## Dependencies and open questions

- Licence-server topology, and whether tool CLIs can run in containers (Cantata/ECU-TEST are typically Windows-centric, so they would run on VM-based Windows runners).
- Tool qualification evidence ownership (platform team vs. safety team).
- Network zoning for HIL rigs, and whether GitHub-hosted or GHES runners can reach them.
- ALM tool API for requirement-trace export.
