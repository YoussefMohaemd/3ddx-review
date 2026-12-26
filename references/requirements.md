# Requirements and scoring

## Line-by-line checklist

Build this table while working. Do not save it as a file:

| # | Doc line | Criterion | Status | Evidence |
|---|---|---|---|---|

- Go through the document from the first line to the last, including tables, notes, footnotes and text inside images. Every line either produces criteria or is marked "context" (title, background). No line is skipped.
- Split compound sentences: each criterion is true or false on its own.
- Words like *only, must, hidden, disabled, optional, default, max, except* each usually carry their own criterion.
- Keep the document's story and phase IDs.
- Contradictions, vague wording or unreadable parts: "not verified", and add a question.
- Before reporting, confirm no doc line is missing from the table.

## Status of a criterion

Done / Missing / Wrong / Not verified (backend behavior, missing contract, cannot run) / Ignored (by the user only).

## Scores

- Completion = Done / (Done + Missing + Wrong). Show the count: 70% (7/10).
- Partly done is not Done: split the criterion instead.
- Not verified and Ignored stay out of the percentage; show their counts.
- When items are ignored show both: `85% (ignoring 2) — 70% of the full document`.
- List every story or phase with its status, one line each: ✅ all done, ⚠️ partly, ❌ nothing, ❓ cannot verify.

## Extra work

Behavior the branch adds that no line asked for is a finding (scope creep), not a bonus.
