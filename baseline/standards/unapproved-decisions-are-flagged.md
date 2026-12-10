# The engineer decides what shapes the framework, and every other decision made for them is flagged

## End result
Anything that shapes the framework is asked of the engineer before it is built: its API, behaviour, structure, dependencies, and every Mojo limitation or workaround, including whether to accept one. An agent decides only small internal details, such as how a private helper is split up, and flags each one. An assumption noticed after the fact is flagged too, whatever its size.

A flag is one file, `flags/<number>-<name>.md`, plus a `# FLAG-<number>` comment at the spot in the code. A pull request with an open flag cannot be merged. When the engineer approves a flag, the code comment is removed and the file stays with `status: approved`. When the engineer rejects one, the code is fixed first, then the comment is removed and the file says `status: rejected`. Only the engineer's word changes a status.

## Snippets

```markdown
# 0007 Request parsing is split into two private helpers
status: open            <!-- open, approved or rejected -->
code: src/http/parser.mojo

Assumed: the request line and the headers are parsed separately.
Alternative: one function for both.
Why: each part can be tested on its own.
```

```mojo
# FLAG-0007
```

## Exceptions
None.
