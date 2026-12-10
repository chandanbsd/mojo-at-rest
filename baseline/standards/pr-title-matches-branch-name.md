# A PR's title is its branch name, which says briefly and clearly what the code changes

## End result
Every branch has a short name that clearly represents the code changes on it. The pull request opened from that branch has exactly the same name as its title.

## Snippets

```sh
git switch -c add-order-refunds
gh pr create --title add-order-refunds     # yes: the title is the branch name
gh pr create --title "Add order refunds"   # no: the title differs from the branch name
```

Branch names:

```text
add-order-refunds     yes: short, and says what changes
patch-1               no: says nothing about the change
add-the-new-refund-flow-and-also-fix-some-other-things     no: not short
```

## Exceptions
None.
