# Changelog

All notable changes to factory-ci. Versions follow [SemVer](https://semver.org/); see README "Versioning and releases".

## [1.0.1]

### Fixed
- Composite actions now call their scripts via `$GITHUB_ACTION_PATH` instead of `${{ github.action_path }}`. The expression resolves to the runner-host path, which does not exist inside container jobs (`build.toolchainImage`), so test-report and build-info failed with exit 2.
- Tool installs on runner hosts try the cached apt lists before `apt-get update` (static analysis 4 min → 9 s).

### Added
- BVT canary in container mode (`bvt/hello-lib/factory-container.yaml`), so both runner-host and container paths are verified before release.

## [1.0.0]

### Added
- Reusable workflow `cpp-cmake-pipeline.yml`: config resolution, preset matrix build & test, cppcheck, single `CI result` check.
- Composite actions: `common/parse-factory-config`, `common/test-report`, `common/build-info`, `cpp-cmake/configure-build`, `cpp-cmake/test`, `cpp-cmake/static-analysis`.
- Hooks: `pre_build`, `post_build`, `post_test`, `post_finally`.
- `factory.yaml` schema v1 with validation and a local CLI.
- Toolchain image `factory-toolchain:1.0.0` (GCC 13, Clang 18, CMake 3.28, Ninja, cppcheck 2.13).
- BVT workflow with canary project `bvt/hello-lib`; release workflow moving the major tag.
