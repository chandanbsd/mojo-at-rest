# File map
covers: what each folder of the repository holds and which document explains it

## Folders

| Path | What it holds | Explained in |
|---|---|---|
| `/` (root files) | `Containerfile`, `pixi.toml`, `pixi.lock`, `README.md`, `LICENSE` (Apache 2.0), agent instructions, `skills-lock.json`. | [course 1](../course/01-run-a-mojo-program.md) |
| `toolchain/` | The program that shows the toolchain works. | [course 1](../course/01-run-a-mojo-program.md) |
| `.github/workflows/` | The two CI workflows. | [course 2](../course/02-check-a-pull-request.md) |
| `.github/scripts/` | The flag check and the Python check. | [course 2](../course/02-check-a-pull-request.md) |
| `flags/` | Decisions made for the engineer and their status. | [course 2](../course/02-check-a-pull-request.md) |
| `baseline/` | Baseline instructions, settings and its check. | [architecture](../architecture/README.md) |
| `baseline/adr/` | Architecture decision records. | [architecture](../architecture/README.md) |
| `baseline/standards/` | Rules for how code and pull requests are made. | [architecture](../architecture/README.md) |
| `baseline/interaction/` | Rules for how agents talk with the engineer. | `baseline/baseline.md` |
| `baseline/desired-state/` | Accepted descriptions of pieces of work. | `baseline/baseline.md` |
| `baseline/docs/` | These documents. | [architecture](../architecture/README.md) |
| `.agents/skills/` | The baseline's agent skills, with versions pinned in `skills-lock.json`. | [architecture](../architecture/README.md) |
| `.claude/skills/` | Links to `.agents/skills/`. | [architecture](../architecture/README.md) |
| `assets/` | The icon shown in the root `README.md`. | `README.md` |
