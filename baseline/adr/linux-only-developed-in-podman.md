# The framework runs on Linux only and is developed in a Podman container

## Decision
The framework targets Linux on x86-64 and ARM, and nothing else. On the engineer's Mac it is developed inside a Linux container run with Podman.

## Why
Each low-level piece is written once and what is tested is what ships, while production can use either kind of server.
