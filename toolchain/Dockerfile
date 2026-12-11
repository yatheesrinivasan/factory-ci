# Host C/C++ toolchain shared by the dev container and CI, so both use the same tools.
# The base image is pinned by digest so a rebuild of the same version gives the same tools.
# Embedded targets would add one image per cross-compiler (see docs/design.md).
FROM ubuntu:24.04@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ARG DEBIAN_FRONTEND=noninteractive

# libgtest-dev: GoogleTest preinstalled, so builds in this image need no download.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential clang cmake ninja-build cppcheck ccache gdb git \
      python3 python3-yaml ca-certificates libgtest-dev \
 && rm -rf /var/lib/apt/lists/*

ARG TOOLCHAIN_VERSION=dev
LABEL org.opencontainers.image.source="https://github.com/yatheesrinivasan/factory-ci" \
      org.opencontainers.image.description="Golden Path C/C++ toolchain: gcc, clang, cmake, ninja, cppcheck, GoogleTest" \
      org.opencontainers.image.version="${TOOLCHAIN_VERSION}"
ENV FACTORY_TOOLCHAIN_VERSION=${TOOLCHAIN_VERSION}
