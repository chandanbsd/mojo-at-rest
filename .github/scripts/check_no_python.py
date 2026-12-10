"""Fails when any Mojo file in the repository imports Python."""
import re
import subprocess
import sys
from pathlib import Path

USES_PYTHON = re.compile(
    r"^\s*from\s+(std\.)?python\b"
    # `import` takes a list, so python may come after other modules.
    r"|^\s*import\s+([\w.]+(\s+as\s+\w+)?\s*,\s*)*(std\.)?python\b"
    r"|^\s*from\s+std\s+import\s.*\bpython\b"
    r"|\bstd\.python\."
)

root = Path(__file__).resolve().parents[2]
listed = subprocess.run(
    ["git", "ls-files", "-z", "*.mojo", "*.🔥"],
    cwd=root, capture_output=True, text=True, check=True,
).stdout

problems = []
for name in filter(None, listed.split("\0")):
    for number, line in enumerate((root / name).read_text(encoding="utf-8").splitlines(), 1):
        if USES_PYTHON.search(line.split("#", 1)[0]):
            problems.append(f"{name}:{number}: Mojo code must not use Python")

print("\n".join(problems) if problems else "no Python in Mojo code")
sys.exit(1 if problems else 0)
