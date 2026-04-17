# Claude Code Working Curriculum — quant-engine/
# How to collaborate with Claude Code inside the production package

**Version:** 1.0 — quant-engine/ specific
**Companion to:** QUANT_ENGINE_ROADMAP.md
**Purpose:** the session patterns that apply specifically to production package work

---

## How This Differs from the quant-btc/ Curriculum

In quant-btc/ you split between reading, diagnosing, and writing.
In quant-engine/ every session is one of four types — and only four:

| Session Type | When | Terminal setup |
|---|---|---|
| **Audit** | before promoting a module | Terminal A: quant-btc/ |
| **Spec** | before writing any new module | Terminal B: quant-engine/ |
| **Build** | implementing to a spec or test suite | Terminal B: quant-engine/ |
| **Verify** | running tests, checking gate criteria | quant-engine/ terminal only |

You never open quant-engine/ and just "start coding". That is how you get
wrong interfaces that break Track 2 three weeks later.

---

## The Two-Terminal Setup (Non-Negotiable)

Always keep two terminals open when working on promotions or cross-repo design.

```
Terminal A — quant-btc/ (reading only)
Terminal B — quant-engine/ (writing only)
```

```bash
# Terminal A
cd E:/quant-btc
source .venv/Scripts/activate
claude

# Terminal B
cd E:/quant-engine
source .venv/Scripts/activate
claude
```

You are the bridge. You copy findings from Terminal A into Terminal B as input.
Claude Code in each terminal has its own context rooted in its CLAUDE.md.
They do not share context. They do not conflict.

---

## Session Pattern 1 — The Audit Session

**Use for:** before promoting any module from quant-btc/
**Terminal:** A (quant-btc/)
**Duration:** 30–45 min
**Output:** a numbered blocker list, one line per blocker

**Opener template:**
```
Read src/[module_path].py in full.
Task: list every promotion blocker:
- Any import of binance_client or binance-specific types
- Any hardcoded file path (should use pathlib.Path)
- Any function that requires a live network connection to run
- Any dependency not in quant-engine/pyproject.toml
Deliverable: numbered list, one line per blocker.
If zero blockers, say "CLEAN — ready to promote".
Do not suggest fixes. List only.
```

**Why list-only:** if you ask Claude to fix blockers in quant-btc/ it will
modify the research repo. You want fixes applied in quant-engine/ only.
Audit here. Fix there.

**After the session:** paste the blocker list into a handoff note.
Open Terminal B. Paste the list as input to the build session.

---

## Session Pattern 2 — The Spec Session

**Use for:** any NEW module (connectors, pipeline, LMSR, commodity pricer)
**Terminal:** B (quant-engine/)
**Duration:** 45–60 min
**Output:** a `.md` file in `docs/specs/` — never code

**Opener template:**
```
Write the interface spec for src/quant_engine/[module_path].py.
Save to docs/specs/[module_name]_spec.md.
The module must:
- [requirement 1 — input types]
- [requirement 2 — output types]
- [requirement 3 — error handling]
- [requirement 4 — constraints]
Write: class name, constructor signature, all public method signatures,
Google docstrings, one usage example per method.
Do NOT write any implementation. Spec only.
```

**The stress-test follow-up (always run this after the spec):**
```
Read docs/specs/[module_name]_spec.md.
Stress-test it: what happens when [edge case 1]? [edge case 2]? [edge case 3]?
Does the spec handle each? If not, list amendments.
Do not rewrite the spec. List amendments only.
```

Apply amendments manually. Then commit the spec before writing any code.

**Why spec before code:** a wrong interface in quant-engine/ is a breaking
change for every track that imports it. A wrong implementation is a bug fix.
Bugs are cheap. Breaking changes are expensive.

---

## Session Pattern 3 — The Build Session

**Use for:** implementing a module that has a spec and a test suite
**Terminal:** B (quant-engine/)
**Duration:** 60–90 min
**Output:** a passing `pytest` run

**Build session has two phases — always in this order:**

**Phase A — Test-first (if tests don't exist yet):**
```
Read docs/specs/[module_name]_spec.md.
Write [N] tests in tests/test_[module_name].py.
The module does not exist yet — write tests against the spec interface.
Tests must cover: happy path, error cases, edge cases.
Use unittest.mock for all external HTTP calls — no real network calls in tests.
Do NOT implement the module.
```

Run `pytest tests/test_[module_name].py -v`.
Expected: all failing. That is correct — the module doesn't exist.

**Phase B — Implement to pass tests:**
```
Read docs/specs/[module_name]_spec.md and tests/test_[module_name].py.
Implement src/quant_engine/[module_path].py to pass all [N] tests.
Work test by test — implement the minimum code to pass each test,
then move to the next. Do not implement features not covered by a test.
Constraint: PEP 8, type hints, Google docstrings, pathlib, logging, no print.
After each test passes, run: pytest tests/test_[module_name].py -k "test_N" -v
```

**After both phases:**
```bash
pytest tests/ -v --tb=short
```
Full suite must be green before committing.

**Why test-first:** Claude Code writes code that handles the happy path
correctly but fails silently on edge cases. Writing tests first forces
you to define the failure modes before they become bugs in production.

---

## Session Pattern 4 — The Verify Session

**Use for:** gate checks, integration tests, pre-release verification
**Terminal:** B (quant-engine/) — no Claude needed, just the terminal
**Duration:** 15–30 min
**Output:** a gate check result documented in `docs/gate_status.md`

**Verify checklist (run these in order):**
```bash
# 1. Clean install from scratch
pip install -e ".[dev]"

# 2. Full test suite
pytest tests/ -v --tb=short

# 3. Import check
python -c "from quant_engine import FeaturePipeline, HMMRegime; print('imports OK')"

# 4. Coverage (aim for >80% on production modules)
pytest tests/ --cov=quant_engine --cov-report=term-missing

# 5. Linting
ruff check src/
```

If all five pass: update `docs/gate_status.md` and commit.
If any fail: do not tag a release. Fix first.

---

## Compact Discipline for quant-engine/ Sessions

quant-engine/ sessions are longer than quant-btc/ sessions because they
involve more phases. Use `/compact` between phases, not at the end.

**For a full build session (spec → tests → implement):**
```
[write spec] → /compact "preserve: interface contract, method signatures"
[write tests] → /compact "preserve: test names and what each tests"
[implement]  → commit
```

**For a promotion session (audit → build → verify):**
```
[audit Terminal A] → paste blockers to Terminal B
[build Terminal B] → /compact "preserve: blockers fixed, tests written"
[verify]           → pytest green → commit
```

Never let a session run past 80% context without compacting.
In quant-engine/ sessions this matters more than in quant-btc/ because
the sessions are longer and carry more intermediate state.

---

## Module Export Discipline

Every module promoted or built must be exported in its layer `__init__.py`.
This is not optional — it is how Track 2 and Track 3 import from the package.

**After every build session, verify:**
```bash
cd E:/quant-engine
python -c "from quant_engine.[layer] import [ClassName]; print('OK')"
```

If the import fails, the session is not done.

**The `__init__.py` pattern for every layer:**
```python
# src/quant_engine/models/__init__.py
from quant_engine.models.garch import GARCHModel
from quant_engine.models.hmm_regime import HMMRegime
from quant_engine.models.kalman import KalmanFilter
# ... one line per public class

__all__ = ["GARCHModel", "HMMRegime", "KalmanFilter"]
```

Every time you add a module, add its export. Do it in the same commit.
A module that exists in `src/` but is not in `__init__.py` does not exist
from the perspective of Track 2 and Track 3.

---

## Git Discipline for quant-engine/

quant-engine/ has stricter Git discipline than quant-btc/ because other
tracks depend on it. Three rules:

**Rule 1 — One module per commit.**
Do not commit 3 promoted modules in one commit. One module, one commit.
This makes it possible to revert a single bad promotion without losing others.

**Rule 2 — Tests commit with the module.**
Never commit a module without its tests in the same commit.
```
feat(models): promote GARCH model from quant-btc
test(models): add GARCH unit tests — fit, predict, edge cases
```
These two commits go together. Always.

**Rule 3 — Tags mark gate completions only.**
```bash
git tag -a v0.2.0 -m "Foundation layer complete — 22 modules, all tests pass"
git tag -a v0.3.0 -m "Data layer complete — 4 connectors, integration test pass"
```
Do not tag work-in-progress. Tags signal to other tracks that a version
is stable enough to depend on.

---

## Opener Cheatsheet — quant-engine/ Only

**Audit a module for promotion:**
```
Read E:/quant-btc/src/[path].py in full.
List promotion blockers: Binance imports, hardcoded paths, live dependencies,
missing pyproject.toml dependencies.
One line per blocker. Do not suggest fixes.
```

**Write a spec:**
```
Write the interface spec for src/quant_engine/[path].py.
Save to docs/specs/[name]_spec.md.
Requirements: [paste requirements].
Write: signatures, docstrings, usage example. No implementation.
```

**Stress-test a spec:**
```
Read docs/specs/[name]_spec.md.
What happens when: [edge case 1], [edge case 2], [edge case 3]?
List amendments only. Do not rewrite.
```

**Write tests first:**
```
Read docs/specs/[name]_spec.md.
Write [N] tests in tests/test_[name].py against this spec.
Module does not exist yet. Mock all external calls.
Do NOT implement.
```

**Implement to pass tests:**
```
Read docs/specs/[name]_spec.md and tests/test_[name].py.
Implement src/quant_engine/[path].py to pass all tests.
Work test by test. PEP 8, type hints, Google docstrings, pathlib, logging.
Add export to src/quant_engine/[layer]/__init__.py.
```

**Promote a module:**
```
Audit result: [paste blocker list].
Promote E:/quant-btc/src/[path].py to src/quant_engine/[path].py.
Fix all blockers. Add export to __init__.py.
Write [N] unit tests on synthetic data in tests/test_[name].py.
No live data in tests.
```

**End of session handoff:**
```
Generate handoff note: what was done, current test status,
next session task, relevant files with line ranges, open questions.
Save to docs/handoffs/[task]-[date].md.
```

---

## The Single Rule for quant-engine/

No module merges to `main` without:
1. A spec in `docs/specs/`
2. Tests in `tests/`
3. A green `pytest` run
4. An export in its layer `__init__.py`

All four. Every time. No exceptions.
Track 2 and Track 3 depend on this package being stable.
A shortcut here is a breaking change for another team later.
