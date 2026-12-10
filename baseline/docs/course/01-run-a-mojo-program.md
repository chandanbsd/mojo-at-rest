# Run a Mojo program
covers: compiling and running a Mojo program in the Linux container, from the podman command to the printed line

Follows the key flow [Run a Mojo program](../architecture/README.md#run-a-mojo-program).

## The flow

```mermaid
flowchart LR
    cf[Containerfile] -->|podman build| image[image mojo-at-rest]
    image -->|podman run| container[Linux container]
    checkout[(checkout)] -->|mounted at /workspace| container
    container -->|pixi run hello| env["environment in .pixi/<br/>Mojo, GCC, sysroot"]
    env -->|mojo build| bin["/tmp/hello"]
    bin --> out([Mojo is working])
```

Notice that the image holds only pixi. Mojo arrives when pixi first runs, and lands in your checkout under `.pixi/`.

## Walkthrough

### 1. The image

A `Containerfile` is the recipe for a container image (the same format as a Dockerfile). `Containerfile`:

```dockerfile
FROM ghcr.io/prefix-dev/pixi:0.86.0
WORKDIR /workspace
```

`FROM` starts from an existing image, here the one with pixi 0.86.0 installed. `WORKDIR` sets the folder commands start in. Nothing is copied into the image.

```sh
podman build -t mojo-at-rest -f Containerfile .
```

### 2. The container

```sh
podman run --rm -it -v "$PWD":/workspace mojo-at-rest pixi run hello
```

`-v "$PWD":/workspace` mounts your checkout into the container, so edits on the host are seen at once. `--rm` deletes the container when the command ends. `-it` attaches your terminal.

### 3. pixi reads the manifest

pixi is a package manager that installs tools per project from conda channels. `pixi.toml`:

```toml
[workspace]
name = "mojo-at-rest"
channels = ["https://conda.modular.com/max/", "conda-forge"]
platforms = ["linux-64", "linux-aarch64"]

[dependencies]
mojo = "==1.2.0"
# Mojo uses a C compiler to link programs.
gcc = ">=16.2.0,<17"
```

`channels` are where packages are downloaded from. `platforms` are the only systems pixi will solve for: Linux on x86-64 and on ARM. `==` pins one version and `>=,<` allows a range. `pixi.lock` records the exact packages chosen.

```toml
# Mojo 1.2.0 needs glibc 2.34 or newer, and the compiler targets an older one by default.
[target.linux-64.dependencies]
sysroot_linux-64 = "==2.34"
```

glibc is Linux's C standard library. A sysroot is the set of headers and libraries a compiler builds against. A `[target.<platform>.dependencies]` table applies to that platform only, and there is a matching one for `linux-aarch64`. A program built this way needs glibc 2.34 or newer where it runs, such as Ubuntu 22.04 or Debian 12 ([ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md)).

### 4. The task

```toml
[tasks]
hello = "mojo build toolchain/hello.mojo -o /tmp/hello && /tmp/hello"
```

A task is a named shell command that runs inside the project's environment. `mojo build` compiles ahead of time to a native executable, and `-o` names it. `&&` runs it only if the build succeeded.

### 5. The program

`toolchain/hello.mojo`:

```mojo
# Not framework code: it only shows that the toolchain compiles and runs.
def main():
    print("Mojo is working")
```

`def` declares a function and indentation delimits its body. `main` is where a Mojo program starts. `#` begins a comment.

Result, ran on `ab5f046` (ARM, Podman 6.1.4):

```text
Pixi task (hello): mojo build toolchain/hello.mojo -o /tmp/hello && /tmp/hello
Mojo is working
```

## Alternatives and why this one

| Alternative | Why this one |
|---|---|
| Develop natively on the Mac | The [ADR](../../adr/linux-only-developed-in-podman.md): each low-level piece is written once and what is tested is what ships. |
| Install Mojo without pixi | The [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md): every build uses the same compiler, and one lockfile pins Mojo and the C libraries together. |
| Start from a plain Ubuntu or Debian image | [Flag 0001](../../../flags/0001-container-base-image.md): the pixi image makes the shortest file, and pixi's makers publish it. |
| Build against an older glibc, so programs run on older servers | The [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md): needing glibc 2.34 is a Mojo 1.2.0 limitation the engineer accepted. |
| Clang as the C compiler | [Flag 0002](../../../flags/0002-gcc-as-c-compiler.md): GCC is the usual compiler on Linux. |
| Put the program in another folder | [Flag 0003](../../../flags/0003-hello-program.md): `toolchain/` keeps the check apart from framework code. |
| `mojo run` instead of build then run | `inferred`: building a binary also proves that linking with GCC works. |
| Write the binary into the checkout | `inferred`: `/tmp` keeps build output out of the mounted repository. |

## Pitfalls and failure modes

| What goes wrong | How it shows |
|---|---|
| `pixi.toml` changed but `pixi.lock` did not, with `--locked` | `lock file not up-to-date with the workspace` (tried on a copy of `ab5f046`). CI uses `--locked`. |
| The same change without `--locked` | `not run`: pixi is expected to rewrite `pixi.lock`, so check `git status`. |
| pixi run directly on macOS | `not run`: `platforms` lists Linux only. Use the container. |
| The sysroot pin is removed | `not run`: the comment in `pixi.toml` says the default sysroot is older than Mojo 1.2.0 needs. |
| A built program is run on a system with glibc older than 2.34 | `not run`: the [ADR](../../adr/mojo-is-pinned-and-installed-with-pixi.md) says 2.34 or newer is needed. |
| Disk use | `.pixi/` in the checkout measured 1.8 GB (`du -sh .pixi`). `.gitignore` excludes it. |
| Looking for the binary afterwards | `/tmp/hello` is inside the container and is gone when `--rm` removes it. |

## Practice

1. Change the text in `toolchain/hello.mojo` and run again without rebuilding the image. Expected: the new text prints, because the checkout is mounted and not copied.
2. Run `podman run --rm -v "$PWD":/workspace mojo-at-rest pixi run --locked mojo --version`. Expected: `Mojo 1.2.0 (2016d0cd)`.
3. Add `zlib = "*"` under `[dependencies]` and run with `pixi run --locked hello`, then restore the file. Expected: it stops because the lockfile is out of date.
