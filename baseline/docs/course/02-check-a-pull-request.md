# Check a pull request
covers: checking a pull request, from opening it to the pass or fail results for flags, Python use, Mojo and baseline/

Follows the key flow [Check a pull request](../architecture/README.md#check-a-pull-request).

## The flow

```mermaid
flowchart LR
    pr([pull request]) --> f[foundations.yml]
    pr --> b[baseline.yml]
    f --> j1[no open flags]
    f --> j2[no Python in Mojo code]
    f --> j3[Mojo runs on x86-64]
    b --> j4[check]
    j1 --> r([pass or fail on the PR])
    j2 --> r
    j3 --> r
    j4 --> r
```

Notice that the four jobs are independent: one failing does not stop the others.

## Walkthrough

### 1. The trigger

A GitHub Actions workflow is a YAML file in `.github/workflows/`. `on` says when it runs, each entry under `jobs` runs on its own fresh machine, and `steps` run in order. `uses` calls a published action and `run` runs a shell command. `.github/workflows/foundations.yml`:

```yaml
on:
  pull_request:
  push:
    branches: [main]
```

### 2. No open flags

A flag is a file in `flags/` recording a decision made for the engineer. `.github/scripts/check_flags.py`:

```python
STATUS = re.compile(r"^status:[ \t]*(open|approved|rejected)\b", re.M)

flags = Path(__file__).resolve().parents[2] / "flags"
```

`re.M` makes `^` match at the start of every line. `parents[2]` walks up from the script to the repository root.

```python
    found = STATUS.search(path.read_text(encoding="utf-8"))
    if not found:
        problems.append(f"flags/{path.name}: no status line saying open, approved or rejected")
    elif found.group(1) == "open":
        problems.append(f"flags/{path.name}: open, waiting for review")
```

The script ends with `sys.exit(1 if problems else 0)`. A non-zero exit code is what makes a CI step fail.

### 3. No Python in Mojo code

`.github/scripts/check_no_python.py` asks git for the tracked Mojo files:

```python
listed = subprocess.run(
    ["git", "ls-files", "-z", "*.mojo", "*.🔥"],
    cwd=root, capture_output=True, text=True, check=True,
).stdout
```

Mojo files end in `.mojo` or `.🔥`. `-z` separates names with a null byte, so any file name survives. Each line then has its comment cut off and is matched:

```python
USES_PYTHON = re.compile(
    r"^\s*from\s+(std\.)?python\b"
    # `import` takes a list, so python may come after other modules.
    r"|^\s*import\s+([\w.]+(\s+as\s+\w+)?\s*,\s*)*(std\.)?python\b"
    r"|^\s*from\s+std\s+import\s.*\bpython\b"
    r"|\bstd\.python\."
)
```

Mojo can import Python modules through its `python` module, which is what these four patterns look for. The second one skips over any earlier names, so `import os, python` is caught.

### 4. Mojo runs on x86-64

```yaml
      - run: podman build -t mojo-at-rest -f Containerfile .
      - run: podman run --rm -v "$PWD":/workspace mojo-at-rest pixi run --locked hello
```

The same container as in [Run a Mojo program](01-run-a-mojo-program.md). `--locked` fails the job when `pixi.lock` does not match `pixi.toml`.

### 5. The baseline check

`.github/workflows/baseline.yml` installs Python 3.12, Node 22 and the Mermaid renderer, then runs:

```yaml
      - name: Check baseline/
        run: python3 baseline/check.py
```

It reads only `baseline/`: required sections in documents, Mermaid blocks, links between baseline documents, and a few settings.

## Alternatives and why this one

| Alternative | Why this one |
|---|---|
| Install pixi straight on the CI machine | [Flag 0004](../../../flags/0004-ci-uses-the-container.md): using the container also checks the `Containerfile`, in the environment used on the Mac. |
| Inspect built programs for a loaded Python interpreter | [Flag 0005](../../../flags/0005-how-python-is-detected.md): the import is the normal route, and there is no built framework to inspect. |
| Write the check scripts in Mojo | The [ADR](../../adr/framework-is-mojo-plus-approved-c-libraries.md) lets repository scripts use any language. `inferred`: Python was picked because the CI machine can run it with no setup. |
| One job that runs every check | `inferred`: separate jobs show which rule failed at a glance and do not hide later failures. |

## Pitfalls and failure modes

| What goes wrong | How it shows |
|---|---|
| A status written `status: Approved` | `no status line saying open, approved or rejected`. The match is case sensitive (tried on a copy of `ab5f046`). |
| A flag in a subfolder of `flags/` | Not read: the script lists `*.md` directly in `flags/`. |
| A new Mojo file that git does not track yet | The Python check passes locally because it only reads `git ls-files`. |
| Python reached through a direct C call | Passes the Python check, as [flag 0005](../../../flags/0005-how-python-is-detected.md) says. |
| A failed check | The workflow files only report it. Whether it blocks merging is a GitHub repository setting that no file here holds. |

## Practice

1. Add `flags/0006-try.md` containing `status: open` and run `python3 .github/scripts/check_flags.py`. Expected: `flags/0006-try.md: open, waiting for review`, exit code 1.
2. Add `from python import Python` to `toolchain/hello.mojo` and run `python3 .github/scripts/check_no_python.py`. Expected: it names the file and line with `Mojo code must not use Python`.
3. Change that line to `import os, python` and run it again. Expected: it is still reported, because the pattern looks through the whole import list.
