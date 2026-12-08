# CI run evidence (GitHub Actions)

All runs are public on github.com/yatheesrinivasan. Recorded on 2026-12-08.

| Run | Result | Link |
|---|---|---|
| factory-ci **BVT** on `main`: lint + 11 unit tests + canary on runner host (gcc, clang, cppcheck) + canary in toolchain container | ✅ | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48114138082 |
| factory-ci **toolchain-image** publish → `ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0` (public) | ✅ | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48110577561 |
| factory-ci **release `v1.0.0`** (moves `v1`) | ✅ | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48113268537 |
| factory-ci **release `v1.0.1`** (container-mode fix; moves `v1`) | ✅ | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48114767712 |
| cpp-golden-path-template on `main` with `@v1` → v1.0.1 (container build, 2 presets + cppcheck, artifacts `ringbuf-*`) | ✅ | https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48114821496 |
| cpp-golden-path-template **PR #1 `demo/failing-test`**: failing unit test → `Unit tests` fails (ctest exit 8) → `CI result` red | ❌ (intended) | https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1 · run https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48115300357 |
| cpp-sample-consumer on `main` pinned `@v1.0.1` (runner host, gcc-release + clang-debug + cppcheck, artifacts `crc-tool-*`, size-report hook) | ✅ | https://github.com/yatheesrinivasan/cpp-sample-consumer/actions/runs/48115392640 |

## What real CI found that local validation could not (and how the platform handled it)

1. **Container-mode bug (v1.0.0):** the first template run failed in *Test report* and *Build info*. In container jobs `${{ github.action_path }}` resolves to the runner-host path, which does not exist inside the container; `$GITHUB_ACTION_PATH` is translated correctly.
   - First failing run: https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48113490291
   - **Fix shipped as patch `v1.0.1`.** The template, on `@v1`, picked it up with **no change in the template repo**. The exact-pinned consumer was set to `@v1.0.1`.
   - **Prevention:** BVT gained a container-mode canary (`bvt/hello-lib/factory-container.yaml`), so both execution modes are verified before every release.
2. **Slow tool install on runner hosts:** `apt-get update` took ~4 min before installing cppcheck. Installs now try the runner's cached package lists first, which brought static analysis down to 9 s in the BVT run after the fix.

Screenshots of each run's **Summary** page can be added to `evidence/screenshots/`.
