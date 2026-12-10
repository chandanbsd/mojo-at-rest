# Architecture
covers: how the system is built: its parts, how they talk and the main flows

## What the system is

The base for a framework written in Mojo. It holds a pinned toolchain, a Linux container to run it in, one program that shows the toolchain works, and checks that run on pull requests. There is no framework code yet: the only Mojo file prints one line.

| Choice | Where it is set | Decision record |
|---|---|---|
| Mojo, with C libraries only when approved, and no Python in the framework | `toolchain/hello.mojo`, `.github/scripts/check_no_python.py` | [ADR](../../adr/framework-is-mojo-plus-approved-c-libraries.md) |
| Mojo 1.2.0, installed by pixi from a lockfile | `pixi.toml`, `pixi.lock` | [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md) |
| Linux only (x86-64 and ARM), developed in Podman | `pixi.toml`, `Containerfile` | [ADR](../../adr/linux-only-developed-in-podman.md) |
| No tests of any kind yet | no test files exist | [ADR](../../adr/no-tests-until-the-suite-is-designed.md) |
| The container starts from the official pixi image | `Containerfile` | no ADR; approved in [flag 0001](../../../flags/0001-container-base-image.md) |
| The C compiler comes from pixi and builds against glibc 2.34 | `pixi.toml` | [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md) |
| That compiler is GCC 16 | `pixi.toml` | no ADR; approved in [flag 0002](../../../flags/0002-gcc-as-c-compiler.md) |
| CI runs Mojo in the same container | `.github/workflows/foundations.yml` | no ADR; approved in [flag 0004](../../../flags/0004-ci-uses-the-container.md) |

## Big picture

Who and what the repository talks to:

```mermaid
flowchart LR
    engineer([Engineer])
    repo[mojo-at-rest repository]
    gha[GitHub Actions]
    ghcr[(ghcr.io<br/>pixi image)]
    channels[(conda.modular.com<br/>and conda-forge)]

    engineer -->|podman commands| repo
    engineer -->|pull request| gha
    gha -->|checks out| repo
    repo -->|container base image| ghcr
    repo -->|Mojo, GCC, sysroot| channels
```

Where things run. Nothing is a long-running service and there is no datastore.

```mermaid
flowchart TB
    subgraph mac[Engineer's Mac]
        checkout[(checkout)]
        subgraph local[Linux container, run by Podman]
            pixiL[pixi] --> mojoL[mojo build] --> binL["/tmp/hello"]
        end
        checkout -->|mounted at /workspace| local
    end
    subgraph gh[GitHub Actions, ubuntu-latest]
        subgraph ciC[same Containerfile, run by Podman]
            binC[pixi run --locked hello]
        end
        scripts[Python check scripts]
    end
```

## Components

```mermaid
flowchart LR
    wf1[".github/workflows/<br/>foundations.yml"] --> cf[Containerfile]
    wf1 --> flagsPy[check_flags.py]
    wf1 --> pyPy[check_no_python.py]
    wf1 --> manifest["pixi.toml + pixi.lock"]
    manifest --> hello[toolchain/hello.mojo]
    flagsPy --> flags[flags/*.md]
    pyPy --> hello
    wf2[".github/workflows/<br/>baseline.yml"] --> check[baseline/check.py]
    check --> baseline[baseline/]
```

| Part | Responsibility |
|---|---|
| `Containerfile` | The Linux environment: the pixi 0.86.0 image with `/workspace` as its working directory. |
| `pixi.toml`, `pixi.lock` | Which tools are installed, for which platforms, and the `hello` task. |
| `toolchain/hello.mojo` | Shows that the toolchain compiles and runs. Not framework code. |
| `.github/workflows/foundations.yml` | Three jobs: open flags, Python in Mojo code, Mojo on x86-64. |
| `.github/scripts/check_flags.py` | Fails while a flag in `flags/` is open or has no readable status. |
| `.github/scripts/check_no_python.py` | Fails when a tracked Mojo file imports Python. |
| `flags/` | One file for each decision an agent made, with the engineer's verdict ([the standard](../../standards/unapproved-decisions-are-flagged.md)). |
| `.github/workflows/baseline.yml`, `baseline/check.py` | Checks the form of `baseline/`. |
| `.agents/skills/`, `.claude/skills/` | The baseline's agent skills. `.claude/skills/` holds links to `.agents/skills/`. |

Dependencies point from the workflows to the things they check. The Mojo code depends on no script, and `check_no_python.py` keeps it from importing Python. The scripts themselves are Python, which the [ADR](../../adr/framework-is-mojo-plus-approved-c-libraries.md) allows for repository scripts and CI.

## Key flows

### Run a Mojo program

```mermaid
sequenceDiagram
    actor E as Engineer
    participant P as Podman
    participant C as Container
    participant X as pixi
    participant M as mojo

    E->>P: podman build -f Containerfile
    P-->>E: image mojo-at-rest
    E->>P: podman run ... pixi run hello
    P->>C: start, checkout mounted at /workspace
    C->>X: run task "hello"
    X->>X: install the environment into .pixi/ if needed
    X->>M: mojo build toolchain/hello.mojo -o /tmp/hello
    M-->>X: native binary
    X->>C: /tmp/hello
    C-->>E: Mojo is working
```

### Check a pull request

```mermaid
sequenceDiagram
    actor E as Engineer
    participant G as GitHub
    participant F as foundations workflow
    participant B as baseline check workflow

    E->>G: open or update a pull request
    par four jobs
        G->>F: no open flags
        F-->>G: pass or fail
    and
        G->>F: no Python in Mojo code
        F-->>G: pass or fail
    and
        G->>F: Mojo runs on x86-64
        F-->>G: pass or fail
    and
        G->>B: check baseline/
        B-->>G: pass or fail
    end
    G-->>E: four results
```

Both workflows also run on a push to `main`. The baseline workflow also names `master`.

## Quality

There are no tests, by [decision](../../adr/no-tests-until-the-suite-is-designed.md). What is checked automatically is the four jobs above.

## Known limits

- CI builds and runs Mojo on x86-64 only. `pixi.toml` also lists `linux-aarch64`, and no job runs it.
- Built programs need glibc 2.34 or newer where they run, such as Ubuntu 22.04 or Debian 12. This is a Mojo 1.2.0 limitation accepted in the [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md).
- `check_no_python.py` matches text, so it misses a direct C call into Python (tried against its pattern on `ab5f046`). [Flag 0005](../../../flags/0005-how-python-is-detected.md) accepts this.
