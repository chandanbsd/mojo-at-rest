# Deployment
covers: how the system is deployed, configured, rolled back and troubleshot

The repository deploys nothing: no workflow publishes an artifact, and there is no server or release. A change gets from a commit to running by being checked in CI, merged, and run from a checkout in the development container.

## Topology

```mermaid
flowchart TB
    subgraph mac[Engineer's Mac]
        podman[Podman Linux VM] --> dev[mojo-at-rest container]
    end
    subgraph github[GitHub]
        repo[(repository)] --> runners[ubuntu-latest runners]
        runners --> ci[mojo-at-rest container, x86-64]
    end
    mac -->|git push| repo
    ghcr[(ghcr.io)] -.base image.-> dev
    ghcr -.base image.-> ci
    conda[(conda channels)] -.packages.-> dev
    conda -.packages.-> ci
```

## Environments

| Environment | Purpose | How it is created | How it differs |
|---|---|---|---|
| Local | Development | `podman build`, then `podman run` with the checkout mounted | ARM on the machine this was checked on. `.pixi/` persists in the checkout. |
| CI | Checks a pull request and pushes to `main` | A new runner for each job | x86-64. Runs with `--locked`. Nothing persists between runs. |

A program built in either needs glibc 2.34 or newer where it runs, such as Ubuntu 22.04 or Debian 12 ([ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md)).

## Configuration and secrets

No workflow reads a secret, and no program reads an environment variable the repository defines.

| Name | Purpose | Value | Where set | Secret |
|---|---|---|---|---|
| Base image | The container's starting point | `ghcr.io/prefix-dev/pixi:0.86.0` | `Containerfile` | no |
| `channels` | Where packages come from | `https://conda.modular.com/max/`, `conda-forge` | `pixi.toml` | no |
| `platforms` | Systems the lockfile covers | `linux-64`, `linux-aarch64` | `pixi.toml` | no |
| `mojo` | Compiler version | `==1.2.0` | `pixi.toml` | no |
| `gcc` | C compiler used to link | `>=16.2.0,<17` | `pixi.toml` | no |
| `sysroot_linux-64`, `sysroot_linux-aarch64` | glibc that programs are built against | `==2.34` | `pixi.toml` | no |
| `hello` task | Builds and runs the toolchain check | see `pixi.toml` | `pixi.toml` | no |
| `python-version` | Python for the baseline check in CI | `3.12` | `.github/workflows/baseline.yml` | no |
| `node-version` | Node for the Mermaid renderer in CI | `22` | `.github/workflows/baseline.yml` | no |
| `@mermaid-js/mermaid-cli` | Renders diagrams in CI | major version `12` | `.github/workflows/baseline.yml` | no |
| `flow` | How the baseline flow starts | `auto` | `baseline/baseline.yml` | no |
| `documents_skipped` | Document families not required | `[features]` | `baseline/baseline.yml` | no |

## Pipeline

```mermaid
flowchart LR
    pr([pull request]) --> jobs
    main([push to main]) --> jobs
    subgraph jobs[jobs, in parallel]
        a[no open flags]
        b[no Python in Mojo code]
        c[Mojo runs on x86-64]
        d[baseline check]
    end
    jobs --> result([pass or fail])
```

`foundations.yml` holds the first three jobs and `baseline.yml` the last, which also runs on a push to `master`. No job produces an artifact, tags a version or promotes anything. The jobs are explained in [Check a pull request](../course/02-check-a-pull-request.md).

All four passed on pull request 5 at `ab5f046`.

## Deploying and rolling back

Getting a change in:

1. Run the checks locally.
   - `python3 .github/scripts/check_flags.py` ran on `ab5f046`: `no open flags`.
   - `python3 .github/scripts/check_no_python.py` ran on `ab5f046`: `no Python in Mojo code`.
   - `python3 baseline/check.py` ran on `ab5f046`: 0 errors.
2. Build and run in the container.
   - `podman build -t mojo-at-rest -f Containerfile .` ran on `ab5f046`: succeeded, from cache.
   - `podman run --rm -v "$PWD":/workspace mojo-at-rest pixi run --locked hello` ran on `ab5f046`: `Mojo is working`.
3. Open the pull request. Stacked pull requests use `gh stack` ([standard](../../standards/stacked-prs-use-gh-stack.md)), and the title is the branch name ([standard](../../standards/pr-title-matches-branch-name.md)): `gh stack submit --open`, `not run` as part of this check.
4. Merge on GitHub once the four jobs pass. `not run`.

Rolling back is reverting the commit through another pull request: `git revert <commit>`, `not run`.

| Component | After the revert |
|---|---|
| `pixi.toml` and `pixi.lock` | Revert both together, or `--locked` fails. The next `pixi run` installs the earlier versions. |
| `Containerfile` | Run `podman build` again. |
| Workflows and scripts | Takes effect on the next CI run. |

## Troubleshooting

| Symptom | Check | Fix |
|---|---|---|
| `lock file not up-to-date with the workspace` | Did `pixi.toml` change without `pixi.lock`? | Update the lockfile with `pixi lock` inside the container (`not run`) and commit it. |
| `flags/<file>: open, waiting for review` | The flag's `status:` line | The engineer approves or rejects it. Only their word changes a status. |
| `flags/<file>: no status line saying open, approved or rejected` | Spelling and lower case | Write the line as `status: open`, `approved` or `rejected`. |
| `<file>:<line>: Mojo code must not use Python` | The import on that line | Remove it. |
| `baseline check` reports `error:` | The path and message it prints | Fix that document or setting under `baseline/`. |
