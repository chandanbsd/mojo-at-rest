"""Fails while any flag in flags/ is open or has no readable status."""
import re
import sys
from pathlib import Path

STATUS = re.compile(r"^status:[ \t]*(open|approved|rejected)\b", re.M)

flags = Path(__file__).resolve().parents[2] / "flags"
problems = []
for path in sorted(flags.glob("*.md")):
    if path.name == "README.md":
        continue
    found = STATUS.search(path.read_text(encoding="utf-8"))
    if not found:
        problems.append(f"flags/{path.name}: no status line saying open, approved or rejected")
    elif found.group(1) == "open":
        problems.append(f"flags/{path.name}: open, waiting for review")

print("\n".join(problems) if problems else "no open flags")
sys.exit(1 if problems else 0)
