# The framework is its own Mojo code plus approved C libraries

## Decision
The framework is written in Mojo and may call high-performance C libraries, each approved by the engineer one at a time. It has no custom cryptography, no community Mojo packages, and no Python in the framework or in anything that serves users. Repository scripts and CI are scaffolding and may use any language.

## Why
The engineer builds the framework from the ground up to push Mojo to its limit, and runs production applications on it, so encryption comes from proven libraries.
