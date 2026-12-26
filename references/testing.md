# QA and unit tests

## QA scenarios
From the criteria, walk each relevant case through the code: normal use, empty, invalid and boundary input, API error and slow response, double click, edit of an existing record, refresh or direct URL, each documented role and order/case type.

A case that fails in the code is a finding. A case the code cannot prove goes to **Test by hand**: at most 7, most risky first, each as `do X → expect Y`.

## Unit tests
Run tests only when the target is checked out with no uncommitted source changes; tests use the files on disk. Otherwise "not measured" and why.

1. Run the project's test command once with coverage (check `package.json`; Angular CLI with Karma: `npx ng test --watch=false --code-coverage`). Failing tests are findings.
2. `python <skill>/scripts/diff_coverage.py --base <base> --target <target>` and report its numbers exactly.
3. Count criteria that have a spec asserting that behavior.

Never say tests or build passed unless you ran them.
