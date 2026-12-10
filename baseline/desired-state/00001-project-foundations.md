# 00001 Project foundations
date: 2026-12-09

mojo-at-rest is a batteries-included backend web framework in Mojo (controllers, ORM, dependency injection and so on), with no frontend. The engineer is its only author and its only intended user, so it is deliberately opinionated. It will run the engineer's production SaaS applications. Features are designed one at a time. This file settles the ground rules and builds the project's base, with no framework code yet.

## End state

```mermaid
flowchart LR
    subgraph mac["Engineer's Mac"]
        subgraph box["Podman container: Linux, ARM"]
            local["Mojo 1.2.0 from pixi"]
        end
    end
    subgraph ci["CI on every pull request"]
        build["Mojo on Linux x86-64"]
        flagcheck["fail on an open flag"]
        pycheck["fail on Python in Mojo code"]
    end
    mac -->|pull request| ci
    ci -->|all pass| main["merge to main"]
```

How a flag lives:

```mermaid
stateDiagram-v2
    [*] --> Open: agent decides a small detail
    Open --> Approved: engineer approves
    Open --> Rejected: engineer rejects
    Approved --> Closed: code comment removed
    Rejected --> Closed: code fixed, comment removed
    Closed --> [*]: file stays as history
```

- [ ] A committed pixi lockfile installs Mojo 1.2.0 for Linux x86-64 and Linux ARM.
- [ ] A container file in the repository, run with Podman on the engineer's Mac, gives a Linux environment where a Mojo program compiles and runs.
- [ ] CI shows the same program compiling and running on Linux x86-64.
- [ ] A `flags/` folder holds one file per flag and says what a flag records.
- [ ] The GitHub repository is public, with an Apache 2.0 license.
- [ ] A pull request with an open flag fails CI, and GitHub refuses to merge it.
- [ ] CI fails when Mojo code in the repository uses Python.
- [ ] The standards and ADRs listed under Settles are written.
- [ ] There are no unit tests or integration tests.
- [ ] There is no framework code. The HTTP server is designed next, in its own file.

## Arrival decisions

### D1. The engineer decides everything that shapes the framework
This covers its API, behaviour, structure, dependencies, and every Mojo limitation or workaround, including whether to accept one. The agent decides only small internal details, such as how a private helper is split up, and flags each one. An assumption noticed after the fact is flagged too.
Why: fine-grained control over the framework, without a question every few lines.
Not taken: asking about every choice, because coding would pause constantly. Never stopping and flagging everything, because decisions would be reviewed after code was already built on them.

### D2. Each flag is one file in `flags/`, with a comment at the spot in the code
The comment reads `# FLAG-0007`. The file looks like this:

```markdown
# 0007 Request parsing is split into two private helpers
status: open            <!-- open, approved or rejected -->
code: src/http/parser.mojo

Assumed: the request line and the headers are parsed separately.
Alternative: one function for both.
Why: each part can be tested on its own.
```

The path in the example is illustrative, not a decision about layout. When the engineer approves a flag, the code comment is removed and the file stays. When the engineer rejects one, the code is fixed first.
Why: each flag shows up in the pull request that made the assumption, with room to explain it.
Not taken: one shared `FLAGS.md`, because stacked pull requests editing it would conflict. GitHub issues, because the flags would live outside the repository.

### D3. An open flag blocks the merge
Why: nothing unapproved reaches `main`, and a rejected assumption is cheapest to fix before more is built on it.
Not taken: blocking only the next feature, and never blocking, because both let code pile up on unapproved assumptions.

### D4. The framework is its own Mojo code plus C libraries the engineer approves one at a time
High-performance C libraries are welcome. No custom cryptography, ever. No community Mojo packages.
Why: the engineer writes the framework from the ground up, and homemade encryption is too risky for production.
Not taken: Mojo and operating system calls only, because it would mean writing TLS. Anything the engineer approves, including community Mojo packages, because their design choices would come with them.

### D5. No Python in the framework or in anything that serves users
Repository scripts and CI are scaffolding, outside this rule, and may use whatever is simplest. Their use of Python is not tracked.
Why: the goal is to push Mojo to its limit in the framework, not to be Python underneath.
Not taken: no Python anywhere, because scaffolding has nothing to do with that goal. Python in the server by approval, because it puts the Python interpreter inside production.

### D6. Mojo is pinned to a stable release, now 1.2.0
It is the latest stable release on this date. Each upgrade is the engineer's call.
Why: every build uses the same tested compiler.
Not taken: a pinned nightly, because it can break code. Always the latest, because a build could fail with no change in the repository.

### D7. pixi installs the toolchain
A tool missing from a development machine is never a reason for a design decision. If a tool is needed, it gets installed.
Why: one lockfile pins both Mojo and the C libraries, so development and production match.
Not taken: uv, because C libraries would be installed separately and could differ between machines.

### D8. Linux only
Development on the Mac happens inside a Linux container.
Why: each low-level piece is written once, and what is tested is what ships.
Not taken: also supporting macOS natively, because the networking layer would be written and maintained twice.

### D9. Both x86-64 and ARM servers
Why: production can run on whichever is cheaper or faster, for little extra work.
Not taken: x86-64 only, because the ARM Mac would have to emulate it. ARM only, because it limits where the framework can be deployed.

### D10. Podman runs the Linux container
Why: the engineer's choice. It is open source with no paid tier.
Not taken: Docker, the recommendation, for being the most widely used. Apple container, for being new and little supported.

### D11. The HTTP server is the first feature
Why: everything that handles a request sits on it, and it is likely to meet Mojo's limits first.
Not taken: dependency injection first, because nothing could be served yet. The ORM first, because it starts with choosing a database.

### D12. The repository is public
Why: GitHub enforces the merge block (D3) for free only on a public repository.
Not taken: GitHub Pro, the recommendation, which keeps the code private for a monthly fee. Staying private on the free plan, because a failing check would not stop a merge.

### D13. No unit or integration tests until the engineer designs the test suite
No tests of any kind are written until the engineer decides that the time has come and how the suite works. Code written before then must still support extensive testing in the near future.
Why: the engineer will determine how the test suite is implemented.
Not taken: writing tests alongside each feature, because it would settle the test suite before the engineer has designed it.

### D14. Everything is mnemonic, idiomatic Mojo
Names and APIs are easy to remember, and code is written the way Mojo is meant to be written.
Why: the engineer's requirement.
Not taken: none discussed.

### D15. Other frameworks are inspiration, translated into Mojo
The framework takes the essence of other frameworks and translates selected areas into Mojo. The engineer selects which areas (D1).
Why: the engineer's requirement.
Not taken: none discussed.

### D16. The repository is licensed under Apache 2.0
Anyone may use and change the code, including commercially.
Why: the engineer's choice.
Not taken: no license, the recommendation, which would have kept all rights with the engineer.

## Settles

- Standard: the engineer decides what shapes the framework; small details are flagged, and an open flag blocks the merge (D1, D2, D3).
- ADR: the framework is its own Mojo code plus approved C libraries, with no Python at runtime, no community Mojo packages and no custom cryptography (D4, D5).
- ADR: Mojo is pinned to a stable release and installed with pixi (D6, D7).
- ADR: Linux only, on x86-64 and ARM, developed in a Podman container (D8, D9, D10).
- ADR: no unit or integration tests until the engineer designs the test suite; code stays ready for extensive testing (D13).
- Standard: all code is mnemonic, idiomatic Mojo (D14).
- ADR: other frameworks are inspiration; selected ideas are translated into Mojo (D15).
