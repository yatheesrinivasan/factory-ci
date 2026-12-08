# factory-toolchain image

A single container image provides the host C/C++ toolchain for **both** VS Code DevContainers and CI jobs:

| Tool | Version (1.0.0) |
|---|---|
| GCC / G++ | 13.3 |
| Clang | 18.1 |
| CMake | 3.28 |
| Ninja | 1.11 |
| cppcheck | 2.13 |
| Python | 3.12 + PyYAML |

## Versioning

- `toolchain/VERSION` holds the version. `toolchain-image.yml` publishes `:<version>`, `:<major>` and `:sha-<commit>` to `ghcr.io/yatheesrinivasan/factory-toolchain`.
- Published versions are **immutable**: the workflow refuses to overwrite an existing tag.
- Consumers pin the **full version** in `factory.yaml` (`build.toolchainImage`) and `.devcontainer/devcontainer.json`. A compiler upgrade is then a visible, reviewable PR. This matters for tool qualification in safety projects.

## Local use

```bash
docker build -t ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0 toolchain
docker run --rm -v "$PWD:/src" -w /src ghcr.io/yatheesrinivasan/factory-toolchain:1.0.0 cmake --workflow --preset dev
```
