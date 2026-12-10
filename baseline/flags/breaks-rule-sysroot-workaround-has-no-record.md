# The glibc sysroot workaround has no flag or ADR
kind: breaks-rule
about: pixi.toml

`pixi.toml` pins `sysroot_linux-64` and `sysroot_linux-aarch64` to 2.34 because of a Mojo 1.2.0 limitation. `baseline/standards/unapproved-decisions-are-flagged.md` has every Mojo workaround asked or flagged, and no file in `flags/` or `baseline/adr/` mentions this one.
If you did not approve it, have it flagged. If you did, record it so it can be found.
