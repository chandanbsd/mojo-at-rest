# The Linux development environment. From the repository root:
#   podman build -t mojo-at-rest -f Containerfile .
#   podman run --rm -it -v "$PWD":/workspace mojo-at-rest pixi run hello
# FLAG-0001
FROM ghcr.io/prefix-dev/pixi:0.86.0
WORKDIR /workspace
