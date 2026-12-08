# Factory toolchain image: host C/C++ toolchain shared by DevContainers and CI.
# One image, one version → identical compiler/CMake/analysis tools on laptops and runners.
# Embedded targets add images per cross-compiler (see docs/embedded-extension.md).
FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      clang \
      cmake \
      ninja-build \
      cppcheck \
      ccache \
      gdb \
      git \
      python3 \
      python3-yaml \
      ca-certificates \
 && rm -rf /var/lib/apt/lists/*

ARG TOOLCHAIN_VERSION=dev
LABEL org.opencontainers.image.source="https://github.com/yatheesrinivasan/factory-ci" \
      org.opencontainers.image.description="Golden Path C/C++ host toolchain (gcc, clang, cmake, ninja, cppcheck)" \
      org.opencontainers.image.version="${TOOLCHAIN_VERSION}"

ENV FACTORY_TOOLCHAIN_VERSION=${TOOLCHAIN_VERSION}
