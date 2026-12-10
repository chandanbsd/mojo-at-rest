# A pull request with an open flag can still be merged
kind: breaks-rule
about: .github/workflows/foundations.yml

`baseline/standards/unapproved-decisions-are-flagged.md` says such a pull request cannot be merged. The workflow only fails a check, and on 2026-12-10 GitHub reported no branch protection on `main` and no rulesets.
Require the `no open flags` check on `main` in the repository settings, or change the wording of the standard.
