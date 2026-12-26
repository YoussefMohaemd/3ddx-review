# Report template

This file is the only output. Translate headings into the user's language. One line per row. Drop empty sections, but always list every user story. IDs are permanent across re-checks.

---

# <task name> — 3DDX Review

**Verdict:** Ready / Ready with risks / Needs changes / Cannot decide
**Branch:** <target> vs <base> · **Angular:** <v> · **Files:** <reviewed>/<changed> · **Commits:** <n> · **Doc lines:** <checked>/<total>

| Measure | Result |
|---|---|
| Done | <%> (<done>/<checked>), <n> not verified |
| Clean code | <passed>/6 — failed: <names> |
| Old behavior | Safe / At risk / Broken |
| Unit tests | <task lines % or not measured: reason>, <n>/<total> criteria have a test |
| Problems | 🔴 <n> · 🟠 <n> · 🟡 <n> |

## User stories

| Story | Status | Done | Problems |
|---|---|---|---|
| 1 — <title> | ✅ / ⚠️ / ❌ / ❓ | <%> | — or IDs |

## Fix sprint

### Phase 1 — Bugs, broken or wrongly removed behavior
- [ ] **1** 🔴 <problem> → <effect> — `file:line` (commit) — fix: <one line>

### Phase 2 — Missing or wrong requirements (the remaining <%>)
- [ ] **2** 🟠 Story <n>, doc line <n>: <what is missing> — `file:line` or "not built"

### Phase 3 — Cleanup (version, simplicity, naming, structure, performance, UI)
- [ ] **3** 🟡 <problem> — `file:line` — fix: <one line>

## Affected modules
<Broken / At risk only: module — what changes — `file:line`. Otherwise one line: nothing else affected, all usages checked.>

## Test by hand
- <do X → expect Y>

## Questions / not verified
- <only what someone must answer>

**Ignored:** <IDs and reason>
