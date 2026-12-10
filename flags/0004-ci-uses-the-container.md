# 0004 CI builds Mojo inside the same container as development
status: approved
code: .github/workflows/foundations.yml

Assumed: CI builds the `Containerfile` with Podman and runs the hello program in it.
Alternative: install pixi directly on the CI machine, which starts a little faster.
Why: CI then checks the container file too, in the same environment used on the Mac.
