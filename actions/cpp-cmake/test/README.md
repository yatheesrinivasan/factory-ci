# CTest run

Run the CTest preset, write a JUnit report and fail the step when any test fails.

## Overview

This module runs `ctest --preset <p> --output-junit junit.xml --timeout <s>`.

Because the pipeline depends only on CTest, any test framework that registers tests with CTest works: GoogleTest, Unity, plain executables, or a qualified tool run through a wrapper.

## Prerequisites

- The preset has been built (`configure-build`).
- `CMakePresets.json` defines a test preset with the same name.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/cpp-cmake/test@v1.0.0
  with:
    preset: ci-gcc-debug
    build-dir: build/ci-gcc-debug
```

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `preset` | **Yes** | — | Test preset name |
| `build-dir` | **Yes** | — | Build directory relative to `working-directory` |
| `working-directory` | No | `.` | Project directory |
| `timeout-seconds` | No | `300` | Per-test timeout |

## Outputs

| Name | Description |
|---|---|
| `junit-file` | `<build-dir>/junit.xml`, relative to `working-directory` |

## Behaviour on failure

Any failed, timed-out or missing test (`noTestsAction: error` in the preset) fails the step and therefore the job. The JUnit report is still written for the test-report step.
