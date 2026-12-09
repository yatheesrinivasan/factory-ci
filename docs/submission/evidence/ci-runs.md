# CI runs (GitHub Actions)

All runs are public. Current version: factory-ci **v1.2.0** (`v1` points to it), toolchain image **1.1.0**.

| Run | Result | Link |
|---|---|---|
| factory-ci self-test: lint, 6 script tests, pipeline on `bvt/hello-lib` on the runner (gcc, clang) and in the toolchain container | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48334353138 |
| Toolchain image `1.1.0` published (base pinned by digest, GoogleTest preinstalled) | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48333738246 |
| factory-ci release `v1.2.0` (moves `v1`) | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48334733571 |
| Template on `main` (`@v1`, image 1.1.0, ci-gcc-debug + ci-clang-release, cppcheck, artifacts `ringbuf-*`); GoogleTest taken from the image, not downloaded | passed | https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48334997846 |
| Template PR #1 `demo/failing-test`: one assertion changed → ctest exits 8 → `CI result` fails → "Merging is blocked" | failed (intended) | https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1 · https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48335056647 |
| Consumer on `main` (`@v1.2.0`, on the runner, gcc-release + clang-debug, cppcheck, size report, artifacts `crc-tool-*`) | passed | https://github.com/yatheesrinivasan/cpp-sample-consumer/actions/runs/48335083408 |
| **New project from the template**, [motor-ctrl](https://github.com/yatheesrinivasan/motor-ctrl): "Use template" → `init_project.py --name motor_ctrl` → push. **Time to first green build: 1 min 35 s** | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132050401 |
| motor-ctrl: one line added to `factory.yaml` (`ci-gcc-asan`) → a third build job with sanitizers, no workflow change | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132386283 |
| motor-ctrl re-run on `v1.2.0` without any change (created on v1.1.0 with image 1.0.0): still green, so the release is backward compatible | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48335210582 |

## History

- **v1.0.0:** the first template run in the container failed in the test-report and build-info steps (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48113490291). In container jobs `${{ github.action_path }}` is the runner's path, which doesn't exist inside the container; `$GITHUB_ACTION_PATH` is the correct one.
- **v1.0.1:** fixed. The template, on `@v1`, passed on the next run without any change of its own (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48114821496). The self-test now also runs the pipeline in the container, and tool installs on the runner use the cached apt lists (`apt-get update` alone took about 4 minutes).
- **v1.1.0:** simpler scripts and docs with the same inputs and config keys; all repos stayed green.
- **v1.1.1:** `build-info.json` also records the exact pipeline commit. The template (`@v1`) picked it up automatically (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48133301500); the consumer, then pinned to `@v1.1.0`, did not until it was moved on purpose.
- **v1.2.0:** type and range checks for `factory.yaml`; toolchain image 1.1.0 (pinned base, GoogleTest preinstalled, builds work offline). Projects created earlier keep working unchanged (motor-ctrl run above).