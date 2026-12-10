# mojo-at-rest
covers: the whole repository, how to run it and where things are

## What this is

The base for a framework written in Mojo: a pinned toolchain, a Linux development container, a one-line program that shows both work, and checks on every pull request. There is no framework code yet.

```mermaid
flowchart LR
    engineer([Engineer]) -->|podman| container[Linux container<br/>pixi, Mojo, GCC]
    container --> hello[toolchain/hello.mojo]
    engineer -->|pull request| ci[GitHub Actions checks]
    ci --> container
```

## Prerequisites

| Tool | For | Install | Checked with |
|---|---|---|---|
| Git | Cloning | `xcode-select --install` on macOS (`not run`) | 2.54.0 |
| Podman | The development container | `brew install podman`, then `podman machine init` and `podman machine start` (`not run`) | 6.1.4 |
| Python 3 | Running the checks outside CI | `brew install python` (`not run`) | 3.9.6 |
| Mermaid CLI (optional) | Rendering diagrams in the baseline check | `npm install --global @mermaid-js/mermaid-cli@12` (`not run`) | 12.2.0 |
| GitHub CLI with `gh-stack` | Stacked pull requests | `brew install gh`, then `gh extension install github/gh-stack` (`not run`) | gh 2.103.3, gh-stack 0.3.0 |

pixi, Mojo and GCC are not installed on your machine: they live in the container (pixi 0.86.0, Mojo 1.2.0, GCC 16.2.0).

## Get it running

1. Clone.
   ```sh
   git clone git@github.com:chandanbsd/mojo-at-rest.git
   cd mojo-at-rest
   ```
   `not run`
2. Build the container image.
   ```sh
   podman build -t mojo-at-rest -f Containerfile .
   ```
   ran on `9c44bc8`: succeeded, from cache
3. Build and run the Mojo program.
   ```sh
   podman run --rm -v "$PWD":/workspace mojo-at-rest pixi run --locked hello
   ```
   ran on `9c44bc8`: printed `Mojo is working`. The first run on a fresh clone downloads the toolchain into `.pixi/`.
4. Run the checks.
   ```sh
   python3 .github/scripts/check_flags.py
   python3 .github/scripts/check_no_python.py
   python3 baseline/check.py
   ```
   ran on `9c44bc8`: `no open flags`, `no Python in Mojo code`, 0 errors

There are no tests ([why](../adr/no-tests-until-the-suite-is-designed.md)).

## Repo map

```text
.
├── Containerfile          the development container
├── pixi.toml, pixi.lock   the toolchain
├── toolchain/             the program that proves the toolchain works
├── .github/               CI workflows and check scripts
├── flags/                 decisions awaiting or given the engineer's verdict
├── baseline/              decisions, standards and these documents
├── .agents/, .claude/     the baseline's agent skills
└── assets/                the icon
```

- [Architecture](architecture/README.md): the parts and how they fit.
- [Course](course/README.md): follow each flow through the code.
- [Deployment](deploy/README.md): environments, settings, pipeline and rollback.
- [File map](reference/file-map.md) and [glossary](reference/glossary.md).

## Configuration

| Name | Purpose | Default | Where set | Secret |
|---|---|---|---|---|
| `mojo` | Compiler version | `==1.2.0` | `pixi.toml` | no |
| `gcc` | C compiler | `>=16.2.0,<17` | `pixi.toml` | no |
| Base image | The container's starting point | `ghcr.io/prefix-dev/pixi:0.86.0` | `Containerfile` | no |

Every setting is listed in [Deployment](deploy/README.md#configuration-and-secrets). There are no secrets.

## Troubleshooting

| Symptom | Check | Fix |
|---|---|---|
| Podman cannot connect on macOS | `podman machine list` | `podman machine start` (`not run`) |
| `lock file not up-to-date with the workspace` | `git status` on `pixi.toml` and `pixi.lock` | Restore them, or update the lockfile and commit both. |
| `pixi` or `mojo` not found | Are you on the host? | Run the command through `podman run`, as in step 3. |
| The container sees no project files | Where you ran `podman run` | Run it from the repository root, so `"$PWD"` is the checkout. |
