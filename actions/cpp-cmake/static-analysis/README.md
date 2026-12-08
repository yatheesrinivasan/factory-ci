# cppcheck static analysis

Run cppcheck on project sources and surface findings as pull-request annotations; fails on any finding.

## Overview

This module is an open-source stand-in for the static-analysis gate.

Findings appear inline on the PR diff. The step fails on any `warning`, `style`, `performance` or `portability` finding. Developers can suppress a finding deliberately, with a reviewable comment, using `// cppcheck-suppress <id>`.

In the embedded platform the same slot hosts a MISRA C checker (see docs/embedded-extension.md).

## Prerequisites

- The project is checked out.
- `cppcheck` is in the toolchain image, or `apt-get` with sudo/root is available.

## Usage

```yaml
- uses: yatheesrinivasan/factory-ci/actions/cpp-cmake/static-analysis@v1.0.0
  with:
    paths: src
    include-dirs: include
    std: c11
```

## Inputs

| Name | Required | Default | Description |
|---|---|---|---|
| `working-directory` | No | `.` | Project directory |
| `paths` | No | `src` | Space-separated source paths |
| `include-dirs` | No | `include` | Space-separated include directories |
| `std` | No | `c11` | Language standard |

## Outputs

None.

## Behaviour on failure

Any finding produces an error annotation and fails the job. The `CI result` check then fails.

## Notes & limitations

cppcheck is not a MISRA compliance tool and is not qualified for ISO 26262 use. It demonstrates the gate pattern only.
