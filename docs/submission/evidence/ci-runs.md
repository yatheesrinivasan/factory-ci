# CI runs (GitHub Actions)

All runs are public. Current version: factory-ci **v1.3.0** (`v1` points to it), toolchain image **1.1.0**. The consumer stays pinned to `v1.2.0` on purpose.

| Run | Result | Link |
|---|---|---|
| factory-ci self-test (v1.3.0): lint, 8 script tests, requirement traceability on the sample project, pipeline on `bvt/hello-lib` on the runner (gcc, clang) and in the toolchain container | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48512347340 |
| Toolchain image `1.1.0` published (base pinned by digest, GoogleTest preinstalled) | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48333738246 |
| factory-ci release `v1.3.0` (moves `v1`) | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48512609801 |
| **Platform report** (weekly / manual): 3 repos use the pipeline (`v1` x 2, `v1.2.0` x 1), with success rate, CI time p50/p90 and time to first green | passed | https://github.com/yatheesrinivasan/factory-ci/actions/runs/48512871736 |
| Template on `main` (`@v1`, image 1.1.0, ci-gcc-debug + ci-clang-release, cppcheck, artifacts `ringbuf-*`); GoogleTest from the image; **requirements: 7/7 verified by passing tests** | passed | https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48512815821 |
| Template PR #1 `demo/failing-test`: one assertion changed -> ctest exits 8 -> annotation "REQ-RB-003 is failed" -> `CI result` fails -> "Merging is blocked" | failed (intended) | https://github.com/yatheesrinivasan/cpp-golden-path-template/pull/1, https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48512876935 |
| Consumer on `main` (`@v1.2.0`, on the runner, gcc-release + clang-debug, cppcheck, size report, artifacts `crc-tool-*`) | passed | https://github.com/yatheesrinivasan/cpp-sample-consumer/actions/runs/48335083408 |
| **New project from the template**, [motor-ctrl](https://github.com/yatheesrinivasan/motor-ctrl): "Use template" -> `init_project.py --name motor_ctrl` -> push. **Time to first green build: 1 min 35 s** | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132050401 |
| motor-ctrl: one line added to `factory.yaml` (`ci-gcc-asan`) -> a third build job with sanitizers, no workflow change | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48132386283 |
| motor-ctrl re-run on `v1.2.0` without any change (created on v1.1.0 with image 1.0.0): still green, so the release is backward compatible | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48335210582 |
| motor-ctrl re-run on `v1.3.0` without any change (it does not use traceability): still green | passed | https://github.com/yatheesrinivasan/motor-ctrl/actions/runs/48513232017 |

## History

- **v1.0.0:** the first template run in the container failed in the test-report and build-info steps (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48113490291). In container jobs `${{ github.action_path }}` is the runner's path, which doesn't exist inside the container; `$GITHUB_ACTION_PATH` is the correct one.
- **v1.0.1:** fixed. The template, on `@v1`, passed on the next run without any change of its own (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48114821496). The self-test now also runs the pipeline in the container, and tool installs on the runner use the cached apt lists (`apt-get update` alone took about 4 minutes).
- **v1.1.0:** simpler scripts and docs with the same inputs and config keys; all repos stayed green.
- **v1.1.1:** `build-info.json` also records the exact pipeline commit. The template (`@v1`) picked it up automatically (https://github.com/yatheesrinivasan/cpp-golden-path-template/actions/runs/48133301500); the consumer, then pinned to `@v1.1.0`, did not until it was moved on purpose.
- **v1.2.0:** type and range checks for `factory.yaml`; toolchain image 1.1.0 (pinned base, GoogleTest preinstalled, builds work offline). Projects created earlier keep working unchanged (motor-ctrl run above).
- **v1.3.0:** optional requirement traceability (requirement -> tests -> result in build-info and the run summary; PR #1 now reports REQ-RB-003 as failed) and a weekly platform report. Repos that don't use traceability are unaffected (motor-ctrl run).
