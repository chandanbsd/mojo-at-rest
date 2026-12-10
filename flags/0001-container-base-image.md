# 0001 The container starts from the official pixi image
status: approved
code: Containerfile

Assumed: the development container is `ghcr.io/prefix-dev/pixi:0.86.0`, which is Ubuntu 24.04 with pixi installed.
Alternative: start from a plain Ubuntu or Debian image and install pixi in it.
Why: it is the shortest file, and pixi's own makers publish it.
