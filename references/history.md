# Git history check

The final diff can hide damage. Read the branch history too.

```
git log --oneline --stat <base>..<target>
git diff --diff-filter=DR --stat <base>...<target>
git diff <base>...<target>                      # read every "-" line
git log -p <base>..<target> -- <file>           # when a file changed several times
git log --merges --remerge-diff <base>..<target>  # conflict resolutions (git 2.36+)
```

For every removed or replaced file, method, condition, validator, field, route, template element, style or translation key:

1. Is there a document line that asks for it? Yes: fine.
2. No: check who still uses it, and report it with `file:line` on base and the commit that removed it.

Also report:
- work of other people overwritten or lost while resolving a merge conflict
- something added then removed again, leaving a required item missing
- unrelated files or formatting-only rewrites in the branch

This uses local Git, not the GitHub website. If the base looks old, tell the user to `git fetch` and do not fetch yourself.
