# CI runs (GitHub Actions)

All runs are public. Current version: factory-ci **v1.1.1** (`v1` points to it). The consumer intentionally stays pinned to `v1.1.0` until it chooses to upgrade.

| Run | Result | Link |
|---|---|---|
| factory-ci self-test: lint, script tests, pipeline on `bvt/hello-lib` on the runner and in the toolchain container | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48127075846 |
| factory-ci release `v1.1.0` (moves `v1`) | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48127409591 |
| factory-ci toolchain image `ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0` | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48110577561 |
| Template on `main` (`@v1`, in the container, presets ci-gcc-debug + ci-clang-release, cppcheck, artifacts `ringbuf-*`) | passed | https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48127524817 |
| Template PR #1 `demo/failing-test`: one assertion changed, so ctest exits 8 and `CI result` fails | failed (intended) | https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1 · https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48127557722 |
| Consumer on `main` (`@v1.1.0`, on the runner, presets gcc-release + clang-debug, cppcheck, size report, artifacts `crc-tool-*`) | passed | https://github.com/yatheesrinivasan/cpp-sample-consumer/actions/runs/48127568589 |
| Template re-run after release `v1.1.1`, no change in the template: its `build-info.json` records `pipeline_commit` 4a71d8a (= v1.1.1) | passed | https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48133301500 |
| **New project from the template**, [motor-ctrl](https://github.com/yatheesrinivasan/motor-ctrl): "Use template" → `init_project.py --name motor_ctrl` → push. **Time to first green build: 1 min 35 s** | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132050401 |
| motor-ctrl: one line added to `factory.yaml` (`ci-gcc-asan`) → a third build job with sanitizers, no workflow change | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132386283 |

## History: a bug found by CI

- **v1.0.0:** the first template run in the container failed in the test-report and build-info steps (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48113490291). In container jobs `${{ github.action_path }}` is the runner's path, which doesn't exist inside the container; `$GITHUB_ACTION_PATH` is the correct one.
- **v1.0.1:** fixed. The template, on `@v1`, passed on the next run without any change of its own (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48114821496). The self-test now also runs the pipeline in the container. The same release made tool installs on the runner use the cached apt lists, because `apt-get update` alone was taking about 4 minutes.
- **v1.1.0:** simpler scripts and docs with the same inputs and config keys; all repos stayed green.
- **v1.1.1:** `build-info.json` also records the exact pipeline commit. The template (`@v1`) picked it up automatically; the consumer (pinned `@v1.1.0`) did not, which is the intended difference between the two ways of choosing a version.