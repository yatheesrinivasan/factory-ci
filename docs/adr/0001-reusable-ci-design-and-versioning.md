# ADR-0001: Share CI as a versioned reusable workflow plus composite actions

**Status:** accepted

## Context
Each team maintains its own copy of a C/C++ pipeline. Copies drift, fixes have to be repeated in every repo, and checks differ between teams. We need one CI building block that other repos can use without copying it, and updates must not break them unexpectedly.

## Decision
- One platform repo, `factory-ci`, contains:
  - small **composite actions** for single steps (parse config, build, test, report, build-info, cppcheck);
  - one **reusable workflow** that combines them into jobs: matrix, container, permissions, artifacts and one final `CI result` check.
- Repos call the workflow with one `uses:` line.
- Releases are SemVer tags `vX.Y.Z`. `release.yml` moves the major tag `vX` to each new release. Repos choose `@v1` (automatic compatible updates) or an exact version (updated by Renovate PRs).
- The workflow checks out its own actions at the `factory_ref` input, so the workflow and its actions come from the same version.

## Alternatives considered
- **Copy the workflow into each repo (template only):** simple, but copies start drifting immediately and every fix needs 100 PRs.
- **Composite actions only:** they can't define jobs, matrices, containers or `runs-on`, so every repo would still assemble the pipeline itself.
- **Reusable workflow only, with inline steps:** a large file whose steps can't be reused by other pipelines (Make, Conan) or tested separately.
- **A shared build script called from thin YAML:** portable across CI systems, but test reporting and artifacts would have to be rebuilt by hand. That idea is still used for legacy builds (see design notes, B4).

## Consequences
- A fix ships once and reaches all `@v1` repos.
- A moving `v1` tag means repos receive changes without a PR. This is mitigated by SemVer discipline and the BVT; strict repos pin exact versions.
- GitHub gives a reusable workflow no way to know its own ref. Repos that pin an exact version must therefore set `factory_ref` to the same value; Renovate updates both together.
- factory-ci must be readable by the consuming repos (public, or internal with Actions access).
