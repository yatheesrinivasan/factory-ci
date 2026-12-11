# factory-toolchain image

One image with the host C/C++ tools, used by the dev container and by CI jobs.

| Tool | Version (1.1.0) |
|---|---|
| GCC / G++ | 13.3 |
| Clang | 18.1 |
| CMake | 3.28 |
| Ninja | 1.11 |
| cppcheck | 2.13 |
| GoogleTest | 1.14 (preinstalled, so builds need no download) |
| Python | 3.12 + PyYAML |

## Versions

- `toolchain/VERSION` holds the version. `toolchain-image.yml` publishes `:<version>`, `:<major>` and `:sha-<commit>` to `ghcr.io/yatheesrinivasan/factory-toolchain`.
- A published version is never overwritten; the workflow fails if the tag already exists.
- The Ubuntu base image is pinned by digest, so rebuilding a version gives the same tools.
- Projects pin the full version in `factory.yaml` and `.devcontainer/devcontainer.json`, so a compiler upgrade is a reviewed change.

| Version | Change |
|---|---|
| 1.1.0 | Base image pinned by digest; GoogleTest preinstalled |
| 1.0.0 | First version |

## Local use

```bash
docker build -t ghcr.io/yatheesrinivasan/factory-toolchain:1.1.0 toolchain
docker run --rm -v "$PWD:/src" -w /src ghcr.io/yatheesrinivasan/factory-toolchain:1.1.0 cmake --workflow --preset dev
```
