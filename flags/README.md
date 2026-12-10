# Flags

A flag is a decision an agent made that you have not approved yet. The rule is in [the standard](../baseline/standards/unapproved-decisions-are-flagged.md).

Each flag is one file here, named `<number>-<name>.md`, with a `# FLAG-<number>` comment at the spot in the code:

```markdown
# 0007 Request parsing is split into two private helpers
status: open            <!-- open, approved or rejected -->
code: src/http/parser.mojo

Assumed: the request line and the headers are parsed separately.
Alternative: one function for both.
Why: each part can be tested on its own.
```

A pull request with an open flag fails CI. To review one, approve or reject it. The code comment is then removed (after the fix, if you rejected it) and the file stays here as history.
