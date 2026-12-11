# Design notes

Covers Part B of the assignment: architecture and scale (B1), platform evolution and governance (B3) and the embedded extension (B4). The two decisions behind the design are in [adr/](adr/).

## 1. Architecture (B1)

(Rendered as an image: [architecture-components.png](images/architecture-components.png).)

```mermaid
flowchart TB
  subgraph DEV["Developer workstation"]
    D([Developer]) --> VS["VS Code + DevContainer<br/>image factory-toolchain:X.Y.Z"]
    VS --> LOCAL["cmake --workflow --preset dev<br/>(same presets as CI)"]
  end

  subgraph GH["GitHub organisation (governance boundary)"]
    TPL["Template repo<br/>cpp-golden-path-template"] -- "Use this template<br/>+ init_project.py" --> REPO
    REPO["Product repos (1..100)<br/>code + CMakePresets.json + factory.yaml<br/>+ 10-line ci.yml"]
    PLAT["Platform repo factory-ci<br/>reusable workflow + composite actions<br/>tags vX.Y.Z / vX, CODEOWNERS, BVT"]
    REPO -- "uses: .../cpp-cmake-pipeline.yml@v1" --> PLAT
    RULES["Org rulesets<br/>required check 'CI result'<br/>protected main, CODEOWNERS"] -.enforces.-> REPO
  end

  subgraph EXEC["Execution (runners)"]
    GHR["GitHub-hosted runners<br/>(today)"]
    SHR["Self-hosted pools (later)<br/>Linux build, Windows tools, HIL rigs"]
  end

  subgraph STORE["Artifacts & evidence"]
    REG["GHCR / Artifactory<br/>toolchain images, Conan packages"]
    ART["Run artifacts<br/>binaries, junit.xml, build-info.json"]
    SUM["Job summary + PR annotations"]
  end

  D -- "git push / PR" --> REPO
  PLAT -- "jobs" --> GHR & SHR
  GHR & SHR -- "pull pinned image" --> REG
  GHR & SHR -- "upload" --> ART
  GHR & SHR -- "report" --> SUM
  VS -- "pull same image" --> REG
```

The developer journey as a sequence: [developer-journey.png](images/developer-journey.png).

**Who owns what.**
- Product teams own their code, `CMakePresets.json` (the build variants) and `factory.yaml` (which presets to run, analysis on/off, artifacts).
- The platform team owns the pipeline: stage order, gates, reporting, the build-info format, the toolchain image and the config format.
- Teams extend it through hooks or extra jobs in their own workflow, not by copying it.

**Security and access.**
- Every workflow runs with `contents: read`. Only `release.yml` (contents: write) and `toolchain-image.yml` (packages: write) get more.
- Marketplace actions are pinned by commit SHA, the toolchain base image by digest, and the GoogleTest download by SHA-256. Toolchain image versions are never overwritten.
- Builds inside the toolchain image need no internet access (GoogleTest is preinstalled), which suits proxies and air-gapped runners. Other downloads (PyPI, apt in runner mode) would go through an Artifactory mirror.
- The pipeline needs no secrets. When it does later (Artifactory, signing), credentials come in as explicit `secrets:` or through OIDC, and fork PRs never receive them.
- CODEOWNERS protects `.github/`, `actions/` and `toolchain/` in factory-ci. Product repos protect `main` with a required `CI result` check.
- Hooks run the calling repo's own commands in that repo's context, so they can't affect other repos.
- Self-hosted runners, when added, should be ephemeral (one job per runner) and restricted to selected repos by runner group.

**Scaling to about 100 repositories.**
- *No duplication:* each repo has a ~10-line `ci.yml` and a `factory.yaml`. A fix in factory-ci reaches every `@v1` repo on its next run.
- *Customisation without forks, in this order:* `factory.yaml` -> workflow inputs (`runner_labels`, `working_directory`) -> hooks -> extra jobs in the repo's own workflow -> a new module upstream.
- *Other build types:* a new reusable workflow can reuse the `common/` actions, e.g. for Make-based or Conan-based projects.
- *Capacity:* `runner_labels` moves teams to self-hosted pools without changing their files.
- *Enforcement and visibility:* an org ruleset can require `CI result` on all C/C++ repos. A code search for `cpp-cmake-pipeline.yml@` shows which repo uses which version.

## 2. Evolution and governance (B3)

**Versioning and distribution.**

| Asset | Version | Distribution |
|---|---|---|
| Reusable workflow + actions | `vX.Y.Z` (fixed) and `vX` (moves to the latest `X.y.z`), set by `release.yml` | `uses: ...@v1` or `@v1.2.3` |
| Template | release tags on the template repo | "Use this template" |
| Toolchain image | `toolchain/VERSION` -> `:X.Y.Z` (never overwritten) and `:X` | GHCR, pinned in `factory.yaml` and the DevContainer |

**Rolling out changes without breaking repos.**
1. Every factory-ci change needs a CODEOWNERS review and a green BVT. The BVT runs actionlint, the script tests and the real pipeline on `bvt/hello-lib`, both on the runner and in the container, using the change's own actions.
2. Optionally, pilot repos run a release candidate before tagging.
3. Tagging `vX.Y.Z` moves `vX`; repos on `@v1` pick it up. Repos pinned to an exact version get a Renovate PR.
4. Breaking changes (removed inputs, stricter config checks) go into `v2`. `v1` keeps getting fixes for an announced period.
5. Rollback means moving `v1` back to the previous release.

This happened for real with v1.0.1: CI found a container-only bug, the fix was tagged, and the template picked it up without any change ([evidence](submission/evidence/ci-runs.md)).

**Central vs local.**
- Central: stage order and gates, test and build-info output, permissions and pinning, the `factory.yaml` format, the toolchain image.
- Local: presets and compilers, analysis scope, artifacts, image version, hooks, extra jobs.

**Introducing security scanning, permissions and retention.**
- A new gate (e.g. CodeQL, or a MISRA checker for embedded repos) ships as a module behind a `factory.yaml` switch. It starts report-only and becomes required in the next major version.
- Permissions stay read-only by default; OIDC replaces stored credentials.
- CI artifacts keep the short `retentionDays` (default 14). Release builds are promoted to a long-term artifact store (e.g. Artifactory) together with their build-info and test reports.

**Developer-experience metrics** (collected weekly by `platform-report.yml`, which also shows which repo uses which pipeline version).
- **Time to first green build** for a new repo (repo creation -> first green `CI result`).
- **CI feedback time** on pull requests (p50/p90 from push to `CI result`).
- **Build success rate and flaky-test rate** on `main`.

## 3. Embedded automotive extension (B4)

Conceptual. It assumes no licences or hardware are available here, and that commercial tools offer command-line modes and machine-readable reports. Each item maps onto something that already exists in the pipeline.

- **Cross-compilation:** one CMake toolchain file and one preset per target, plus a toolchain image per compiler version. The template already has an illustrative `cross-arm-cortex-m4` preset and toolchain file. Licensed compilers (TASKING, HighTec) would sit in images that use a licence server, run on runners inside that network. Target builds either skip host tests or run them through an emulator (`CMAKE_CROSSCOMPILING_EMULATOR`; the template's `DISCOVERY_MODE PRE_TEST` already allows that).
- **Conan:** a `conan-install` action runs before configure with a lockfile and host/build profiles. It produces `conan_toolchain.cmake`, which presets reference. Profiles are shared centrally; lockfiles live in each repo. Binaries come from Artifactory and are promoted dev -> test -> release.
- **Existing Make or custom builds (e.g. MTC):** instead of converting them, a repo provides `ci/build.sh`, `ci/test.sh` and `ci/package.sh`, and a second reusable workflow calls those while reusing the `common/` actions. The build system can then be migrated later, step by step.
- **Cantata / ECU-TEST:** Cantata runs on a self-hosted pool sized to the licence count, and its results are converted to JUnit for the same test report. ECU-TEST for SIL/HIL runs on labelled runners (one runner per HIL rig), nightly or for release candidates rather than on every PR.
- **Traceability:** `build-info.json` already links commit, preset, compiler, toolchain image, pipeline version, artifact hashes and test results, and (optionally) each requirement to the tests that verify it. Next steps:
  - export the requirement -> test -> result table to the ALM tool (Polarion/codebeamer) and back-link from there
  - signed build provenance (`actions/attest-build-provenance`)
  - storing release artifacts and their evidence together in an immutable store

**Open questions:** licence-server and network setup for the rigs, who owns tool-qualification evidence, and the ALM tool's API.
