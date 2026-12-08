# ADR-0001: Reusable workflow + composite actions in a central, SemVer-versioned repository

- **Status:** Accepted
- **Date:** 2026-12

## Context

Several teams each maintain their own C/C++ CI pipeline. The YAML is copy-pasted and drifts, fixes must be applied N times, and nothing guarantees consistent gates or evidence. We need one CI building block that many repositories can consume **without copying its logic**. Updates must not break consumers unexpectedly.

## Decision

1. **Two layers in one platform repo (`factory-ci`):**
   - **Composite actions** (`actions/common/*`, `actions/cpp-cmake/*`) are the *steps*: small, single-purpose, individually documented and testable.
   - **One reusable workflow** (`cpp-cmake-pipeline.yml`) is the *orchestration*: job graph, preset matrix, container, permissions, artifact upload, single `CI result` check.
2. Consumers call the reusable workflow with one `uses:` line. Teams that need only one step may use a composite action directly.
3. **Versioning:**
   - Immutable SemVer tags `vX.Y.Z` plus a moving major tag `vX`, maintained by `release.yml`.
   - Consumers choose `@v1` (auto compatible updates) or `@v1.2.3` / SHA (exact, upgraded by Renovate PR).
   - The workflow loads its composite actions through the `factory_ref` input, so workflow and actions travel at the same version.
4. **Change management:** every change passes the BVT (lint, script unit tests, canary pipeline run using that commit's actions) and CODEOWNERS review before tagging. The CHANGELOG states the SemVer impact.

## Alternatives considered

| Option | Why not chosen |
|---|---|
| Copy a full workflow into each repo (template only) | One-time copy, so drift starts on day one. Fixes need 100 PRs |
| Composite actions only | Cannot define jobs, matrix, containers, permissions or `runs-on`, so every repo would still re-assemble the pipeline |
| Reusable workflow only, inline steps | Monolithic. Steps can't be reused by other stacks (Make, Conan) or tested in isolation |
| Shared build script / CLI called from thin YAML | Good portability across CI systems, but reporting, matrix and artifacts would be re-implemented. Kept as an option for the build *inside* a step (see embedded adapter contract) |
| Org "required workflows" only | Enforces running but not configuring. Used *additionally* for governance, not as the reuse mechanism |

## Consequences

- ✅ A fix or new gate ships once and reaches `@v1` consumers on the next tag. Behaviour is consistent across repos.
- ✅ Each module is small, documented with one README template, and unit-tested.
- ⚠️ A moving `v1` tag means consumers receive changes without a PR. This is mitigated by the SemVer discipline, the BVT and ring rollout. Safety-critical repos pin exact versions.
- ⚠️ GitHub does not let a reusable workflow know its own ref, so `factory_ref` must match the `@ref` for exact pins. The default `v1` covers the common case, and Renovate's regex manager bumps both together.
- ⚠️ The platform repo must be readable by consumers (public, or internal with Actions access enabled).
