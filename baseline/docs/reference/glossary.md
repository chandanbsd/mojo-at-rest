# Glossary
covers: the terms the documents use, product and technical

## Terms

| Term | Meaning | Where it appears |
|---|---|---|
| ADR | Architecture decision record: a short file in `baseline/adr/` stating a decision and why. | [architecture](../architecture/README.md) |
| baseline | The set of decisions, rules, documents and skills under `baseline/` that steer agents working here. | [architecture](../architecture/README.md) |
| conda channel | A server that packages are downloaded from. | [course 1](../course/01-run-a-mojo-program.md) |
| Containerfile | The recipe Podman builds a container image from. | [course 1](../course/01-run-a-mojo-program.md) |
| Flag | A file in `flags/` recording a decision made for the engineer, with status `open`, `approved` or `rejected`. Not the same as the documentation flags in `baseline/flags/`. | [course 2](../course/02-check-a-pull-request.md) |
| GCC | The GNU C compiler. Mojo uses it to link programs. | [course 1](../course/01-run-a-mojo-program.md) |
| ghcr.io | GitHub's container image registry. | [deployment](../deploy/README.md) |
| GitHub Actions | GitHub's CI service. A workflow file describes jobs made of steps. | [course 2](../course/02-check-a-pull-request.md) |
| glibc | Linux's C standard library. | [course 1](../course/01-run-a-mojo-program.md) |
| Lockfile | `pixi.lock`: the exact packages chosen for each platform. | [course 1](../course/01-run-a-mojo-program.md) |
| Mermaid | A text format for diagrams. `mmdc` renders it. | [deployment](../deploy/README.md) |
| Mojo | The compiled language the framework is written in. | [architecture](../architecture/README.md) |
| pixi | A per-project package manager and task runner. | [course 1](../course/01-run-a-mojo-program.md) |
| Podman | A tool that builds and runs Linux containers. On macOS it runs them in a Linux virtual machine. | [course 1](../course/01-run-a-mojo-program.md) |
| Standard | A file in `baseline/standards/` stating how code or work is always done. | [architecture](../architecture/README.md) |
| sysroot | The headers and libraries a compiler builds against. | [course 1](../course/01-run-a-mojo-program.md) |
| Task | A named command in `pixi.toml`, run with `pixi run <name>`. | [course 1](../course/01-run-a-mojo-program.md) |
