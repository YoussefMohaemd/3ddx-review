# Code and impact checks

Judge only what this change added or touched. A problem already on base is not this task's fault; mention it only if the task depends on it.

## Clean code score (6 checks)
Each passes or fails on this branch's code, failing only on a concrete `file:line`: structure, naming, no leftovers, subscriptions, safety (types, null, error/loading/empty), no duplication.

## Correctness and logic
Wrong or inverted conditions, missing branches, null/undefined, async order and race conditions (stale responses, double submit), wrong RxJS operator, state not reset between create/edit, form validators not added or not removed when a field is hidden, date/number conversion, errors swallowed.

## Angular version
Use `project_facts.py` output. Two different findings:
- **Not supported:** the API does not exist, or is only preview, in the installed version. Bug / Should fix.
- **Against project style:** it compiles but the project does it another way (standalone component in an NgModule project, signals where the module uses RxJS, `@if` where the project uses `*ngIf`). Should fix.

The module being edited wins over the project-wide majority. A new dependency or version upgrade that the task did not ask for is Must fix.

## Simplicity
Flag code bigger than the task needs, and say what the smaller version is:
- new service, component, abstraction or generic type with a single trivial use
- manual state that a form, pipe, getter or existing helper already gives
- rewriting or reformatting old code that the task did not require
- duplicated logic, dead or defensive code for impossible cases

Do not flag size alone. You must be able to name the simpler alternative.

## Clean code
Unused variables, imports, parameters, methods (check templates too), commented-out code, `console.log`, `debugger`; unclear names; `any`; logic or HTTP calls in the wrong layer; magic strings.

## Subscriptions, performance, architecture
- Long-lived subscriptions (params, `valueChanges`, subjects, sockets, intervals, store) need teardown by the project's pattern or `async`. One-shot HttpClient calls are not leaks. No nested subscribes.
- Heavy work or method calls in templates, repeated API calls, missing `trackBy`/`track` on changing lists, heavy imports in shared modules.
- Component handles the view; services hold logic and data; right folder and module.
- Security: unsafe HTML, secrets, permissions checked only in the UI.

## Did old behavior break?
For every changed or removed function, service, input/output, model field, validator, route, style in global/shared SCSS, translation key or module export:
1. Find all users with `git grep`, including templates, beyond the diff.
2. Compare what each did before and does now.
3. Check other modes: create/edit, roles, order or case types, empty data, old saved records.

**Broken** = the code shows it. **At risk** = plausible; say how to test it. Safe ones are not listed.
