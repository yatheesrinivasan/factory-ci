# Platform evolution and governance (B3)

## Versioning and distribution

| Asset | Versioned as | Distributed via |
|---|---|---|
| Reusable workflow + composite actions | `vX.Y.Z` (immutable) + `vX` (moving), released by `release.yml` | `uses: yatheesrinivasan/factory-ci/...@ref` |
| Golden Path template | Release tags on the template repo; changelog in its README | GitHub "Use this template" / `gh repo create --template` |
| Toolchain image | `toolchain/VERSION` → `:X.Y.Z` (immutable), `:X`, `:sha-…` | GHCR (later: Artifactory); pinned in `factory.yaml` + DevContainer |
| `factory.yaml` schema | `version: 1` field; validated by the parser | Documented in the parse-factory-config README |

## Rolling out updates without breaking consumers

1. **Gate on the platform repo.** A change needs PR review by CODEOWNERS, then the BVT: actionlint, script unit tests, and the canary pipeline using the PR's own actions.
2. **Ring rollout:**

   | Ring | Who | Ref |
   |---|---|---|
   | 0 | BVT canaries in `bvt/` | the PR commit |
   | 1 | 2–3 volunteer pilot repos | `@main` or a `vX.Y.Z-rc.N` tag |
   | 2 | Everyone on `@v1` | the `vX.Y.Z` tag moves `v1` |
   | 3 | Exact-pinned repos | a Renovate PR, merged by the team when green |

3. **Breaking changes** go to `v2`. `v1` gets security and bug fixes for an announced window (e.g. 3 months). Announce with migration notes and an inventory of affected repos (code search on `cpp-cmake-pipeline.yml@v1`). Optionally add deprecation `::warning` annotations in `v1` runs.
4. **Rollback.** Move `v1` back to the previous release commit (one command). Consumers recover on their next run.

## Central vs local

See [ADR-0002](adr/0002-central-template-vs-project-flexibility.md). In short:
- **Central:** gates, evidence format, security model, schema, toolchain builds.
- **Local:** variants, scope, artifacts, image version, hooks and extra jobs.

## Introducing security scanning, permissions and retention

| Topic | Step 1 (now) | Next steps |
|---|---|---|
| **Permissions** | `contents: read` everywhere; write scopes only in release/toolchain workflows | Org default token = read-only. OIDC to Artifactory/cloud instead of stored secrets. Environments with required reviewers for release |
| **Code scanning** | cppcheck gate (warning/style/performance/portability) | Add CodeQL (C/C++) as a module behind `security.codeql: true` (minor release). Then make it default-on in the next major. MISRA checker for embedded repos |
| **Dependency & supply chain** | Actions pinned by SHA, gtest pinned by hash, immutable toolchain tags | Dependabot/Renovate for actions. SBOM (e.g. syft) + vulnerability scan on toolchain images and Conan graphs. `actions/attest-build-provenance` on release artifacts |
| **Secrets** | Pipeline uses none | Secret scanning + push protection at org level |
| **Artifact retention** | `retentionDays` per repo (1–90, default 14); PR builds are disposable | Release builds promoted to an immutable artifact repository (Artifactory) with retention as required for safety evidence (years), separate from CI scratch artifacts |

**Rollout pattern for any new gate:**
1. Run it **report-only** (annotations, no failure) in minor version N.
2. Track findings per repo.
3. Make it **blocking by default** in the next major, with opt-out recorded in `factory.yaml` and visible to governance.

## Developer-experience metrics

| Metric | Definition | Target / signal | Source |
|---|---|---|---|
| **Time to first green build** | Repo creation → first successful `CI result` on `main` | < 30 min (from days) | GitHub API: repo `created_at` vs first successful run |
| **CI feedback time (p50/p90)** | PR push → `CI result` completed | p90 < 10 min for PR builds | Workflow run timings |
| **Build success rate / flaky rate** | Successful runs ÷ all runs on `main`; tests that fail then pass on re-run of the same SHA | > 95 % / < 1 % | Run conclusions + JUnit across attempts |
| *Adoption* | % of C/C++ repos on the current major | > 90 % within one deprecation window | Code search on `@v` refs |

These are collected by a scheduled job using the GitHub API and published on a dashboard. They are complemented by a short quarterly developer survey (perceived friction), because DORA-style numbers alone miss DX pain.
