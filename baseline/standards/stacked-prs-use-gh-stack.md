# Stacked PRs are always made with `gh stack`

## End result
Whenever pull requests build on each other, they are created and managed with GitHub's `gh stack` extension, so GitHub shows them as one stack. Chaining PRs by only setting their base branches by hand does not count.

## Snippets

```sh
gh extension install github/gh-stack   # once per machine

gh stack init add-refund-model         # bottom branch
# commit
gh stack add add-refund-api            # next branch up
# commit
gh stack submit --open                 # push and open the stack

# each PR title must still be its branch name
gh pr edit add-refund-model --title add-refund-model
gh pr edit add-refund-api --title add-refund-api
```

## Exceptions
None.
