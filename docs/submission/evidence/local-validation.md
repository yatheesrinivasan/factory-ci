# Local validation evidence

Generated 2026-12-08 19:42 +05:30 on Windows 11 + Docker Desktop, inside `ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0` (built from `factory-ci/toolchain/Dockerfile`).

The CI steps were run with **the same commands the composite actions execute** (configure-build, test, test-report, build-info, static-analysis). This was done before the repositories were published; GitHub Actions run links/screenshots are added in `ci-runs.md` after the first push.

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

Total Test time (real) =   0.15 sec

## 2. Template: CI steps for presets in factory.yaml + opt-in ci-gcc-asan
===== parse-factory-config
project_name               ringbuf
presets                    ["ci-gcc-debug","ci-clang-release"]
toolchain_image            ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0
test_enabled               true
test_timeout               120
static_analysis_enabled    true
static_analysis_paths      src
static_analysis_includes   include
static_analysis_std        c11
artifact_paths             ["build/{preset}/libringbuf.a","build/{preset}/compile_commands.json"]
retention_days             14
===== [ci-gcc-debug] configure & build
build OK
===== [ci-gcc-debug] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.08 sec
ctest exit code: 0
===== [ci-gcc-debug] test-report
## ✅ Tests: ci-gcc-debug

| Total | Passed | Failed | Skipped | Duration |
|---:|---:|---:|---:|---:|
| 7 | 7 | 0 | 0 | 0.04s |

===== [ci-gcc-debug] build-info
.factory-out/ci-gcc-debug/artifacts/build/ci-gcc-debug/compile_commands.json
.factory-out/ci-gcc-debug/artifacts/build/ci-gcc-debug/libringbuf.a
.factory-out/ci-gcc-debug/build-info.json
.factory-out/ci-gcc-debug/junit.xml
===== [ci-clang-release] configure & build
build OK
===== [ci-clang-release] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.07 sec
ctest exit code: 0
===== [ci-clang-release] test-report
## ✅ Tests: ci-clang-release

| Total | Passed | Failed | Skipped | Duration |
|---:|---:|---:|---:|---:|
| 7 | 7 | 0 | 0 | 0.06s |

===== [ci-clang-release] build-info
.factory-out/ci-clang-release/artifacts/build/ci-clang-release/compile_commands.json
.factory-out/ci-clang-release/artifacts/build/ci-clang-release/libringbuf.a
.factory-out/ci-clang-release/build-info.json
.factory-out/ci-clang-release/junit.xml
===== [ci-gcc-asan] configure & build
build OK
===== [ci-gcc-asan] ctest

100% tests passed, 0 tests failed out of 7

Total Test time (real) =   0.43 sec
ctest exit code: 0
===== [ci-gcc-asan] test-report
## ✅ Tests: ci-gcc-asan

| Total | Passed | Failed | Skipped | Duration |
|---:|---:|---:|---:|---:|
| 7 | 7 | 0 | 0 | 0.32s |

===== [ci-gcc-asan] build-info
.factory-out/ci-gcc-asan/artifacts/build/ci-gcc-asan/compile_commands.json
.factory-out/ci-gcc-asan/artifacts/build/ci-gcc-asan/libringbuf.a
.factory-out/ci-gcc-asan/build-info.json
.factory-out/ci-gcc-asan/junit.xml
===== static-analysis (cppcheck)
cppcheck exit code: 0
===== overall build/test result: 0
pipeline exit=0

## 3. Failing test makes CI fail (one assertion changed on a temp copy)
pipeline exit=1 (non-zero means the CI job fails)
ctest exit code: 8
::error title=Test failed::RingBufTest.RejectsPushWhenFullWithoutOverwriting
| 7 | 6 | 1 | 0 | 0.04s |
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
project_name               crc-tool
presets                    ["gcc-release","clang-debug"]
toolchain_image            
test_enabled               true
test_timeout               60
static_analysis_enabled    true
static_analysis_paths      src app
static_analysis_includes   include
static_analysis_std        c++17
artifact_paths             ["build/{preset}/crc-tool"]
retention_days             7
===== [gcc-release] configure & build
build OK
===== [gcc-release] ctest
100% tests passed, 0 tests failed out of 4
Total Test time (real) =   0.03 sec
ctest exit code: 0
===== [gcc-release] test-report
## ✅ Tests: gcc-release
| Total | Passed | Failed | Skipped | Duration |
|---:|---:|---:|---:|---:|
| 4 | 4 | 0 | 0 | 0.02s |
===== [gcc-release] build-info
.factory-out/gcc-release/artifacts/build/gcc-release/crc-tool
.factory-out/gcc-release/build-info.json
.factory-out/gcc-release/junit.xml
===== [clang-debug] configure & build
build OK
===== [clang-debug] ctest
100% tests passed, 0 tests failed out of 4
Total Test time (real) =   0.03 sec
ctest exit code: 0
===== [clang-debug] test-report
## ✅ Tests: clang-debug
| Total | Passed | Failed | Skipped | Duration |
|---:|---:|---:|---:|---:|
| 4 | 4 | 0 | 0 | 0.02s |
===== [clang-debug] build-info
.factory-out/clang-debug/artifacts/build/clang-debug/crc-tool
.factory-out/clang-debug/build-info.json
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
  "schema": "factory.build-info/v1",
  "generated_at": "2026-12-08T14:11:32+00:00",
  "project": "crc-tool",
  "source": {
    "repository": "",
    "commit": "",
    "ref": "",
    "version": ""
  },
  "build": {
    "preset": "gcc-release",
    "build_type": "Release",
    "generator": "Ninja",
    "c_compiler": "",
    "cxx_compiler": "g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0",
    "toolchain_file": "",
    "cmake": "cmake version 3.28.3",
    "toolchain_image": "(runner host)",
    "config_sha256": "cfc0e419eb04ded3685c6e7637399d933c7788c8205d8de38997c772953b9e89"
  },
  "pipeline": {
    "factory_ref": "local",
    "run_url": "",
    "run_attempt": "",
    "event": "local",
    "runner_os": "linux"
  },
  "tests": {
    "total": 4,
    "failed": 0,
    "skipped": 0,
    "passed": 4
  },
  "artifacts": [
    {
      "path": "build/gcc-release/crc-tool",
      "sha256": "7a0e4189736c0970e282323292a00bfdb759347942d93e70a3d778503a0a2587",
      "bytes": 16944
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

## 6. Platform unit tests
test_main_writes_github_outputs (test_parse_config.ResolveTests.test_main_writes_github_outputs) ... ok
test_minimal_config_gets_defaults (test_parse_config.ResolveTests.test_minimal_config_gets_defaults) ... ok
test_missing_required_keys_are_all_reported (test_parse_config.ResolveTests.test_missing_required_keys_are_all_reported) ... ok
test_outputs_are_flat_strings (test_parse_config.ResolveTests.test_outputs_are_flat_strings) ... ok
test_path_traversal_and_bad_presets_are_rejected (test_parse_config.ResolveTests.test_path_traversal_and_bad_presets_are_rejected) ... ok
test_type_and_range_errors (test_parse_config.ResolveTests.test_type_and_range_errors) ... ok
test_unknown_keys_are_rejected (test_parse_config.ResolveTests.test_unknown_keys_are_rejected) ... ok
test_manifest_links_source_build_artifacts_and_tests (test_reporting.BuildInfoTests.test_manifest_links_source_build_artifacts_and_tests) ... ok
test_counts (test_reporting.JunitSummaryTests.test_counts) ... ok
test_markdown_marks_failure (test_reporting.JunitSummaryTests.test_markdown_marks_failure) ... ok
test_missing_file_is_a_warning_not_a_crash (test_reporting.JunitSummaryTests.test_missing_file_is_a_warning_not_a_crash) ... ok
Ran 11 tests in 0.584s
OK

## 7. Workflow lint (actionlint 1.7.7, includes shellcheck of run: blocks)
actionlint factory-ci -> exit 0 
actionlint cpp-golden-path-template -> exit 0 
actionlint cpp-sample-consumer -> exit 0 
```
