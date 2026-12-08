# Test report

Publish a JUnit XML report as a job-summary table plus one error annotation per failed test.

## Overview

This module makes test results visible without opening logs. The job summary shows total, passed, failed and skipped counts and the duration. Each failed test gets a collapsible block with its output, and an `::error` annotation so it appears on the run page.

It works with any JUnit producer: CTest `--output-junit`, GoogleTest XML, or converted reports from commercial tools.

## Prerequisites

- `python3` (3.8+) on the runner or in the toolchain image. Only the standard library is used.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/common/test-report@v1.0.0
  if: always()
  with:
    junit-file: build/ci-gcc-debug/junit.xml
    title: 'Tests: ci-gcc-debug'
```

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `junit-file` | **Yes** | — | JUnit XML path relative to the workspace |
| `title` | No | `Test results` | Heading in the job summary |

## Outputs

None.

## Behaviour on failure

This module never fails the job; the test step owns pass/fail. A missing report produces a warning, and zero discovered tests produce a visible notice.

## Notes & limitations

Failure output is truncated to the last 1500 characters per test. The full log stays in the test step.
