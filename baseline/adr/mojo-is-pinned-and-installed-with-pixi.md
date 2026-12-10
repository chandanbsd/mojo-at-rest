# Mojo is pinned to a stable release and installed with pixi

## Decision
The toolchain is installed with pixi from a committed lockfile, with Mojo pinned to a stable release (1.2.0 when this was decided). The engineer decides each upgrade. A tool missing from a development machine gets installed and never drives a design decision.

## Why
Every build uses the same tested compiler, and one lockfile pins Mojo and the C libraries together.
