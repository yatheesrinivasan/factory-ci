# Local validation

Run on 2026-12-09 (factory-ci v1.2.0) inside `ghcr.io/yatheesrinivasan/factory-toolchain:1.1.0`, using the same commands the pipeline's actions run. GitHub Actions runs are listed in [ci-runs.md](ci-runs.md).

## Offline build (`docker run --network none`)

The template builds and tests with no network access, because GoogleTest is preinstalled in the toolchain image:

``` text
network check: OFFLINE
build: OK
100% tests passed, 0 tests failed out of 7
```

## Dev container

Started with the official Dev Containers CLI (`npx @devcontainers/cli@0.92.0 up --workspace-folder <template>`), the same engine VS Code uses. The `postCreateCommand` configured, built and tested the project inside `factory-toolchain:1.1.0`:

```text
Running the postCreateCommand from devcontainer.json...
100% tests passed, 0 tests failed out of 7
{"outcome":"success", ... "remoteUser":"root","remoteWorkspaceFolder":"/workspaces/..."}
```

Time from `up` to a tested build: about 30 seconds with the image already pulled.

## Full run

``` text
## Toolchain image
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
Ubuntu clang version 18.1.3 (1ubuntu1)
cmake version 3.28.3
ninja 1.11.1
Cppcheck 2.13.0
Python 3.12.3

## 1. Template: developer command (cmake --workflow --preset dev)
    Start 4: RingBufTest.WrapsAroundTheEndOfStorage
4/7 Test #4: RingBufTest.WrapsAroundTheEndOfStorage ..............   Passed    0.01 sec
    Start 5: RingBufTest.PopAndPeekOnEmptyReportError
5/7 Test #5: RingBufTest.PopAndPeekOnEmptyReportError ............   Passed    0.01 sec
    Start 6: RingBufTest.ResetDiscardsContent
6/7 Test #6: RingBufTest.ResetDiscardsContent ....................   Passed    0.01 sec
    Start 7: RingBufArgs.RejectsInvalidArguments
7/7 Test #7: RingBufArgs.RejectsInvalidArguments .................   Passed    0.01 sec

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.11 sec

## 2. Template: CI steps for presets in factory.yaml + opt-in ci-gcc-asan
===== parse-factory-config
project_name=ringbuf
presets=["ci-gcc-debug", "ci-clang-release"]
toolchain_image=ghcr.io/yatheesrinivasan/factory-toolchain:1.1.0
test_enabled=true
test_timeout=120
static_analysis_enabled=true
static_analysis_paths=src
static_analysis_includes=include
static_analysis_std=c11
artifact_paths=["build/{preset}/libringbuf.a", "build/{preset}/compile_commands.json"]
retention_days=14
===== [ci-gcc-debug] configure & build
build OK
===== [ci-gcc-debug] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.05 sec
ctest exit code: 0
===== [ci-gcc-debug] test-report
### Tests: ci-gcc-debug: passed

7/7 tests passed


===== [ci-gcc-debug] build-info
.factory-out/ci-gcc-debug/build-info.json
.factory-out/ci-gcc-debug/compile_commands.json
.factory-out/ci-gcc-debug/junit.xml
.factory-out/ci-gcc-debug/libringbuf.a
===== [ci-clang-release] configure & build
build OK
===== [ci-clang-release] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.06 sec
ctest exit code: 0
===== [ci-clang-release] test-report
### Tests: ci-clang-release: passed

7/7 tests passed


===== [ci-clang-release] build-info
.factory-out/ci-clang-release/build-info.json
.factory-out/ci-clang-release/compile_commands.json
.factory-out/ci-clang-release/junit.xml
.factory-out/ci-clang-release/libringbuf.a
===== [ci-gcc-asan] configure & build
build OK
===== [ci-gcc-asan] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.31 sec
ctest exit code: 0
===== [ci-gcc-asan] test-report
### Tests: ci-gcc-asan: passed

7/7 tests passed


===== [ci-gcc-asan] build-info
.factory-out/ci-gcc-asan/build-info.json
.factory-out/ci-gcc-asan/compile_commands.json
.factory-out/ci-gcc-asan/junit.xml
.factory-out/ci-gcc-asan/libringbuf.a
===== static-analysis (cppcheck)
cppcheck exit code: 0
===== overall build/test result: 0
pipeline exit=0

## 3. Failing test makes CI fail (one assertion changed on a temp copy)
pipeline exit=1 (non-zero means the CI job fails)
ctest exit code: 8
::error title=Test failed::RingBufTest.RejectsPushWhenFullWithoutOverwriting
/tmp/f/tests/test_ringbuf.cpp:50: Failure
Expected equality of these values:
    Which is: '\x1' (1)
    Which is: 2
[  FAILED  ] RingBufTest.RejectsPushWhenFullWithoutOverwriting (0 ms)
[  FAILED  ] 1 test, listed below:
[  FAILED  ] RingBufTest.RejectsPushWhenFullWithoutOverwriting
 1 FAILED TEST
The following tests FAILED:

## 4. Second consumer (crc-tool) with its own factory.yaml
===== parse-factory-config
project_name=crc-tool
presets=["gcc-release", "clang-debug"]
toolchain_image=
test_enabled=true
test_timeout=60
static_analysis_enabled=true
static_analysis_paths=src app
static_analysis_includes=include
static_analysis_std=c++17
artifact_paths=["build/{preset}/crc-tool"]
retention_days=7
===== [gcc-release] configure & build
build OK
===== [gcc-release] ctest
100% tests passed, 0 tests failed out of 4
Total Test time (real) =   0.01 sec
ctest exit code: 0
===== [gcc-release] test-report
### Tests: gcc-release: passed
4/4 tests passed
===== [gcc-release] build-info
.factory-out/gcc-release/build-info.json
.factory-out/gcc-release/crc-tool
.factory-out/gcc-release/junit.xml
===== [clang-debug] configure & build
build OK
===== [clang-debug] ctest
100% tests passed, 0 tests failed out of 4
Total Test time (real) =   0.02 sec
ctest exit code: 0
===== [clang-debug] test-report
### Tests: clang-debug: passed
4/4 tests passed
===== [clang-debug] build-info
.factory-out/clang-debug/build-info.json
.factory-out/clang-debug/crc-tool
.factory-out/clang-debug/junit.xml
===== static-analysis (cppcheck)
cppcheck exit code: 0
===== overall build/test result: 0
pipeline exit=0

### post_build hook equivalent: size report
   text	   data	    bss	    dec	    hex	filename
   4880	    704	    288	   5872	   16f0	/tmp/c/build/gcc-release/crc-tool

### build-info.json (gcc-release)
{
  "project": "crc-tool",
  "commit": "50bd76cacc63ab64ad2f01d18347d45d0a07b2d5",
  "version": "50bd76c",
  "preset": "gcc-release",
  "compiler": "g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0",
  "toolchain_image": "runner host",
  "pipeline_version": "local",
  "pipeline_commit": "",
  "run": "//actions/runs/",
  "tests": {
    "total": 4,
    "failed": 0
  },
  "artifacts": [
    {
      "file": "crc-tool",
      "sha256": "7a0e4189736c0970e282323292a00bfdb759347942d93e70a3d778503a0a2587"
    }
  ]
}

## 5. Template init script (rename to motor_ctrl) + build
rename include/ringbuf -> include/motor_ctrl
rename src/ringbuf.c -> src/motor_ctrl.c
rename tests/test_ringbuf.cpp -> tests/test_motor_ctrl.cpp

Updated 8 files.
Next: cmake --workflow --preset dev   (or reopen in the DevContainer)
100% tests passed, 0 tests failed out of 7

## 6. Platform script tests
test_defaults_are_applied (test_scripts.ParseConfigTests.test_defaults_are_applied) ... ok
test_paths_must_stay_inside_the_project (test_scripts.ParseConfigTests.test_paths_must_stay_inside_the_project) ... ok
test_typos_and_missing_keys_are_reported (test_scripts.ParseConfigTests.test_typos_and_missing_keys_are_reported) ... ok
test_wrong_types_and_ranges_are_reported (test_scripts.ParseConfigTests.test_wrong_types_and_ranges_are_reported) ... ok
test_build_info_collects_only_this_preset (test_scripts.ReportingTests.test_build_info_collects_only_this_preset) ... ok
test_junit_summary_counts_failures (test_scripts.ReportingTests.test_junit_summary_counts_failures) ... ok
Ran 6 tests in 0.255s
OK

## Workflow lint (actionlint 1.7.7)
actionlint factory-ci: exit 0
actionlint cpp-golden-path-template: exit 0
actionlint cpp-sample-consumer: exit 0
```
