# Architecture: Golden Path platform (B1)

> Rendered images: [component view](images/architecture-components.png) · [developer journey](images/developer-journey.png). The Mermaid sources below are authoritative.

## 1. Component view

```mermaid
flowchart TB
  subgraph DEV["Developer workstation"]
    D([Developer]) --> VS["VS Code + DevContainer<br/>image factory-toolchain:X.Y.Z"]
    VS --> LOCAL["cmake --workflow --preset dev<br/>(same presets as CI)"]
  end

  subgraph GH["GitHub organisation (governance boundary)"]
    TPL["Template repo<br/>cpp-golden-path-template"] -- "Use this template<br/>+ init_project.py" --> REPO
    REPO["Product repos (1..100)<br/>code + CMakePresets.json + factory.yaml<br/>+ 10-line ci.yml"]
    PLAT["Platform repo factory-ci<br/>reusable workflow + composite actions<br/>tags vX.Y.Z / vX · CODEOWNERS · BVT"]
    REPO -- "uses: …/cpp-cmake-pipeline.yml@v1" --> PLAT
    RULES["Org rulesets<br/>required check 'CI result'<br/>protected main · CODEOWNERS"] -.enforces.-> REPO
  end

  subgraph EXEC["Execution (runners)"]
    GHR["GitHub-hosted runners<br/>(today)"]
    SHR["Self-hosted pools (later)<br/>Linux build · Windows tools · HIL rigs"]
  end

  subgraph STORE["Artifacts & evidence"]
    REG["GHCR / Artifactory<br/>toolchain images · Conan packages"]
    ART["Run artifacts<br/>binaries · junit.xml · build-info.json"]
    SUM["Job summary + PR annotations"]
  end

  D -- "git push / PR" --> REPO
  PLAT -- "jobs" --> GHR & SHR
  GHR & SHR -- "pull pinned image" --> REG
  GHR & SHR -- "upload" --> ART
  GHR & SHR -- "report" --> SUM
  VS -- "pull same image" --> REG
```

## 2. Developer journey (the assignment's success scenario)

```mermaid
sequenceDiagram
  actor Dev
  participant T as Template repo
  participant R as New product repo
  participant P as factory-ci@v1
  participant Run as Runner
  Dev->>T: "Use this template" / gh repo create --template
  T-->>R: structure, presets, factory.yaml, ci.yml
  Dev->>R: python3 scripts/init_project.py --name motor_ctrl
  Dev->>R: cmake --workflow --preset dev (local or DevContainer)
  Dev->>R: push branch, open PR
  R->>P: workflow_call (one uses: line)
  P->>Run: resolve config → matrix build/test → cppcheck → CI result
  Run-->>Dev: PR check, job summary, annotations, artifacts
  Note over Dev,P: Second project = same uses: line + its own factory.yaml
```

## 3. Responsibilities: what lives where

| Concern | Product repo (team owns) | factory-ci (platform owns) |
|---|---|---|
| Source, tests, CMake targets | ✅ | |
| Build variants (`CMakePresets.json`) | ✅ | contract: names, `binaryDir` |
| Which presets, analysis on/off, artifacts (`factory.yaml`) | ✅ | schema + validation + defaults |
| Pipeline order, gates, reporting, evidence format | | ✅ |
| Toolchain image contents & version | pins a version | builds & publishes |
| Project-specific extra steps | hooks / extra jobs in own workflow | hook points |

## 4. Security and access boundaries

| Boundary | Control in this design |
|---|---|
| Token scope | `permissions: contents: read` in caller and reusable workflow. Only `release.yml` (contents: write) and `toolchain-image.yml` (packages: write) get more |
| Third-party code | Marketplace actions pinned by **commit SHA**, with the version noted in a comment. Platform modules are referenced through `factory_ref` |
| Secrets | The pipeline needs none. Future secrets (Artifactory, signing) arrive as explicit `secrets:` or via **OIDC** short-lived credentials, never `secrets: inherit` by default. Fork PRs never receive secrets |
| Supply chain | Toolchain image and test framework pinned by version + hash (`URL_HASH`). Toolchain tags are immutable |
| Change control | CODEOWNERS on `.github/`, `actions/`, `toolchain/`. Org rulesets require the `CI result` check and reviews on `main` |
| Hooks | Run caller-supplied bash in the caller's own security context. They are the team's code, not shared, so they cannot affect other repos |
| Self-hosted runners (later) | Ephemeral (one job per runner, e.g. ARC on Kubernetes). Runner groups restricted to selected repos. No public-repo access. HIL rigs isolated per label |

## 5. Scaling to ~100 repositories

| Pressure at 100 repos | Approach |
|---|---|
| **Duplication** | Each repo holds ~10 lines of workflow + `factory.yaml`. All logic is in one versioned place, so a fix lands once and reaches all `@v1` consumers on the next tag |
| **Safe rollout** | Ring rollout (see governance.md): BVT canaries, then pilot repos on `@main`/RC, then `vX.Y.Z` tag moves `v1`. Exact-pinned repos upgrade via Renovate PRs |
| **Customisation without forks** | Tier 1: `factory.yaml` keys. Tier 2: hooks. Tier 3: extra jobs in the repo's own workflow next to the reusable one. Tier 4: propose a new module upstream. Forking the pipeline is the last resort and is visible in the inventory |
| **Heterogeneous builds** | New stack = new reusable workflow sharing the same `common/` modules (e.g. `make-legacy-pipeline.yml`, `conan-cmake-pipeline.yml`) |
| **Runner capacity** | `runner_labels` input allows moving to self-hosted autoscaling pools without changing consumers; concurrency groups cancel superseded PR runs |
| **Enforcement** | Org-level rulesets require `CI result` on all repos with the `golden-path` custom property. Optionally, ruleset "required workflows" make the pipeline mandatory |
| **Visibility** | Inventory script (GitHub code search for `cpp-cmake-pipeline.yml@`) shows which repo runs which version → targeted deprecation comms |
| **Support load** | Module READMEs from one template, `factory.yaml` validation with actionable errors, local CLI, and an inner-source contribution model (PRs to factory-ci with BVT + CODEOWNERS) |
