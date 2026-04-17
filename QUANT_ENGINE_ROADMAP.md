# quant-engine/ — Weekly Build Roadmap
# Production multi-signal engine — Track 1

**Version:** 1.0
**Start:** Week 61 (parallel to quant-btc/ curriculum)
**Horizon:** 20 weeks to Gate 3
**Time commitment:** 2–3 hours/week (separate from quant-btc/ sessions)

---

## How to Read This Roadmap

Each week has a **goal** (what capability you are adding), a **session structure**
(how many sessions and what type), and a **gate check** (does this week's output
meet the promotion standard).

**The promotion standard — applies to every module:**
1. No Binance imports or live-connection dependencies
2. All paths use pathlib.Path
3. Public API exported in module `__init__.py`
4. At least one unit test passing in `tests/`
5. Module installable from a clean `pip install -e .`

**Session types:**
- **Audit session** (30–45 min): read quant-btc/ module, identify blockers
- **Spec session** (45–60 min): write interface contract before any code
- **Build session** (60–90 min): implement module to spec
- **Test session** (30–45 min): write tests, run them, fix failures
- **Integration session** (60–90 min): wire modules together, verify imports work

**The one rule:** nothing merges to `main` without a passing `pytest` run.
No exceptions. A module that cannot be tested cannot be trusted by Track 2 or Track 3.

---

## Phase 1 — Foundation Layer (Weeks 1–4)
**Goal:** get the package installable and populate the stats/ and models/ layers
with promoted, tested modules from quant-btc/. These are the lowest-risk promotions
because the modules are mathematically well-defined and have no external dependencies.

**Why start here:** Track 2 and Track 3 will import from quant-engine/. Before
building new connectors or the feature pipeline, you need a stable base layer
that installs cleanly. Promoting stats/ and models/ first gives you that base
and teaches the promotion workflow on safe, well-understood code.

---

### Week 1 — Package Verified + Stats Layer Promoted

**Goal:** confirm the package installs cleanly from a fresh clone, then promote
the seven stats modules. These have zero external dependencies beyond numpy,
pandas, and scipy — the easiest possible promotions.

**Sessions:**

**Session A — Install verification (audit, 30 min):**
```bash
cd E:/quant-engine
pip install -e ".[dev]"
python -c "import quant_engine; print(quant_engine.__version__)"
pytest tests/ -v
```
Expected: package imports, zero tests (none written yet), no import errors.
If it fails, fix pyproject.toml before proceeding.

**Session B — Audit stats modules (audit, 45 min):**
```bash
cd E:/quant-btc
claude
```
```
Read these files one at a time and list promotion blockers for each.
Files: src/stats/hypothesis.py, src/stats/stationarity.py,
src/stats/correlation.py, src/stats/volatility.py,
src/stats/diagnostics.py, src/stats/conditional.py,
src/stats/information_theory.py
For each file: list any Binance imports, hardcoded paths, or live dependencies.
If clean, say "CLEAN — ready to promote".
Deliverable: a promotion checklist, one line per file.
```

**Session C — Promote stats modules (build + test, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Promote the following modules from E:/quant-btc/src/stats/ into
src/quant_engine/stats/. Audit result: [paste Session B output].
For each file:
1. Copy and fix any blockers found
2. Add to src/quant_engine/stats/__init__.py as a public export
3. Write one smoke test in tests/test_stats.py — import the module,
   call the main function with minimal valid input, assert output shape or type.
Do them in this order: diagnostics.py, volatility.py, stationarity.py,
conditional.py, hypothesis.py, correlation.py, information_theory.py.
```

Run after session:
```bash
pytest tests/test_stats.py -v
```

**Gate check:** all 7 modules import cleanly, smoke tests pass.

**Git:**
```
feat(stats): promote 7 stats modules from quant-btc
test(stats): add smoke tests for promoted stats layer
```

**Tag in quant-btc/:**
```bash
git tag -a v0.1.0-stats -m "stats layer promoted to quant-engine — all tests pass"
```

---

### Week 2 — Models Layer Promoted (Part 1: Core Models)

**Goal:** promote the five core models — GARCH, ARMA, OU, cointegration, simulation.
These are mathematically self-contained. HMM and Kalman are deferred to Week 3
because they need more careful interface design.

**Sessions:**

**Session A — Audit core models (audit, 45 min):**
```bash
cd E:/quant-btc
claude
```
```
Read src/models/garch.py, src/models/arma.py, src/models/ornstein_uhlenbeck.py,
src/models/cointegration.py, src/models/simulation.py.
For each: list promotion blockers — Binance imports, hardcoded paths,
live dependencies, non-standard dependencies not in quant-engine/pyproject.toml.
Deliverable: one-line verdict per file: CLEAN or BLOCKERS: [list].
```

**Session B — Promote core models (build + test, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Promote these models from E:/quant-btc/src/models/ to src/quant_engine/models/.
Audit result: [paste Session A output].
Order: garch.py, arma.py, ornstein_uhlenbeck.py, cointegration.py, simulation.py.
For each:
1. Copy, fix blockers, strip Binance coupling
2. Export in src/quant_engine/models/__init__.py
3. Write 2 unit tests in tests/test_models_core.py:
   - fit on synthetic data (use numpy random seed 42)
   - verify output type and shape
No live data in tests — generate synthetic series with np.random.
```

```bash
pytest tests/test_models_core.py -v
```

**Gate check:** 5 models promoted, 10 unit tests passing, all on synthetic data.

**Git:**
```
feat(models): promote core models — GARCH, ARMA, OU, cointegration, simulation
test(models): add unit tests for core model layer
```

---

### Week 3 — Models Layer Promoted (Part 2: HMM + Kalman)

**Goal:** promote HMM and Kalman separately because these two are the most
complex and are the most likely to have interface changes when integrated
with the feature pipeline (Week 5). Promote them cleanly now, knowing the
interface may be revised later.

**Sessions:**

**Session A — Spec HMM interface (spec, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Read E:/quant-btc/src/models/hmm_regime.py in full.
Task: write the interface spec for the promoted version.
The promoted HMM must:
- Accept any feature DataFrame (not just GARCH vol + rolling-std)
- Return regime labels as a pd.Series with DatetimeIndex
- Expose fit(), predict(), and get_regime_probabilities() as public methods
- Have no dependency on Binance or live data
Write the spec to docs/specs/hmm_spec.md — class signature, method signatures,
docstrings, one usage example. No implementation.
```

**Session B — Promote HMM + Kalman (build + test, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/hmm_spec.md.
Promote E:/quant-btc/src/models/hmm_regime.py to src/quant_engine/models/hmm_regime.py
implementing the spec exactly.
Then promote E:/quant-btc/src/models/kalman.py to src/quant_engine/models/kalman.py
(no spec needed — interface is mathematically standard).
For each: strip Binance coupling, export in __init__.py, write 2 unit tests
on synthetic data in tests/test_models_hmm_kalman.py.
```

```bash
pytest tests/test_models_hmm_kalman.py -v
```

**Gate check:** HMM matches spec, Kalman promoted, all tests on synthetic data.

**Git:**
```
docs(specs): add HMM interface spec
feat(models): promote HMM and Kalman models
test(models): add HMM and Kalman unit tests
```

---

### Week 4 — Backtest + Risk Layer Promoted

**Goal:** promote the backtest engine and risk modules. These are the most
valuable modules in quant-btc/ — the walk-forward engine and purged CV are
production-grade tools that Track 2 and Track 3 will use for validation.

**Sessions:**

**Session A — Audit backtest + risk (audit, 45 min):**
```bash
cd E:/quant-btc
claude
```
```
Read these files and list promotion blockers:
src/backtest/walk_forward.py, src/backtest/purged_cv.py,
src/backtest/metrics.py, src/backtest/costs.py, src/backtest/engine.py,
src/risk/drawdown.py, src/risk/portfolio_risk.py, src/risk/position_sizing.py
Deliverable: one-line verdict per file.
```

**Session B — Promote backtest layer (build + test, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Promote backtest modules: walk_forward.py, purged_cv.py, metrics.py,
costs.py, engine.py from E:/quant-btc/src/backtest/ to
src/quant_engine/backtest/.
Audit result: [paste].
For each: fix blockers, export in backtest/__init__.py, write 1 integration test
in tests/test_backtest.py using a synthetic price series (100 bars, np.random seed 42).
```

**Session C — Promote risk layer (build + test, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Promote risk modules: drawdown.py, portfolio_risk.py, position_sizing.py
from E:/quant-btc/src/risk/ to src/quant_engine/risk/.
Same pattern: fix blockers, export in risk/__init__.py, write 1 test each
in tests/test_risk.py on synthetic data.
```

```bash
pytest tests/ -v --tb=short
```

**Gate check:** full test suite passes. Package has: stats(7) + models(7) +
backtest(5) + risk(3) = 22 promoted modules, all tested.

**Git:**
```
feat(backtest): promote backtest engine from quant-btc
feat(risk): promote risk modules from quant-btc
test(backtest,risk): add integration tests for backtest and risk layers
chore(release): tag v0.2.0 — foundation layer complete
```

**Phase 1 complete. quant-engine/ is now a testable, installable package
with the full statistical and modeling foundation from quant-btc/.**

---

## Phase 2 — Data Connectors (Weeks 5–8)
**Goal:** build the four data source connectors that give quant-engine/ signal
inputs beyond BTC/Binance. These are all NEW code — not promotions.
Each follows the same interface contract so the feature pipeline (Phase 3)
can treat them uniformly.

**Shared connector interface — applies to all four connectors:**
```python
def fetch(
    series_id: str,
    start: str,      # ISO date: "2020-01-01"
    end: str,        # ISO date: "2024-01-01"
) -> pd.DataFrame:
    """Returns DataFrame with DatetimeIndex, one column per series."""
```

**Why the shared interface matters:** the feature pipeline in Phase 3 will call
`connector.fetch()` without knowing which connector it is. If each connector
returns a different shape, the pipeline becomes a mess of special cases.
Define the contract once, enforce it in every connector.

---

### Week 5 — FRED Macro Connector

**Goal:** build the FRED API connector. FRED is free, reliable, and gives you
DXY (dollar index), Fed Funds rate, VIX, and 800,000 other macro series.
This is the highest-signal-to-effort data source available.

**Key FRED series for your engine:**
- `DXY` — US Dollar Index (crypto moves inverse to DXY)
- `FEDFUNDS` — Federal Funds Rate
- `VIXCLS` — VIX (fear index)
- `T10Y2Y` — 10Y-2Y yield spread (recession signal)
- `BAMLH0A0HYM2` — High yield credit spread

**Sessions:**

**Session A — Spec (spec, 45 min):**
```bash
cd E:/quant-engine
claude
```
```
Write the interface spec for src/quant_engine/data/sources/fred.py.
Save to docs/specs/fred_spec.md.
Requirements:
- fetch(series_id, start, end) -> pd.DataFrame with DatetimeIndex
- fetch_multi(series_ids: list[str], start, end) -> pd.DataFrame (multi-column)
- API key from environment: FRED_API_KEY (never hardcode)
- Raises: ValueError (series not found), ConnectionError (API down),
  RateLimitError (HTTP 429)
- Returns timezone-naive DatetimeIndex in UTC
Write spec only. No implementation.
```

**Session B — Test-first (test, 45 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/fred_spec.md.
Write tests ONLY for src/quant_engine/data/sources/fred.py — it does not exist yet.
Write 5 tests in tests/test_fred.py:
1. fetch() happy path — mock the HTTP response, verify DataFrame shape and index type
2. fetch_multi() returns correct column names
3. ValueError on invalid series_id
4. ConnectionError when API is unreachable (mock requests to raise)
5. RateLimitError on HTTP 429 response
Use unittest.mock to mock all HTTP calls — no real API calls in tests.
```

**Session C — Implement (build, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/fred_spec.md and tests/test_fred.py.
Implement src/quant_engine/data/sources/fred.py to pass all 5 tests.
Use requests library. API endpoint: https://api.stlouisfed.org/fred/series/observations
Constraint: PEP 8, type hints, Google docstrings, pathlib, no print statements.
Add to src/quant_engine/data/sources/__init__.py.
```

```bash
pytest tests/test_fred.py -v
```

**Gate check:** 5 tests passing, no real API calls in test suite.

**Git:**
```
docs(specs): add FRED connector interface spec
feat(data): add FRED macro data connector
test(data): add FRED connector tests with mocked HTTP
```

---

### Week 6 — Glassnode On-Chain Connector

**Goal:** build the Glassnode connector for on-chain Bitcoin metrics.
Free tier gives you: active addresses, transaction count, exchange flows,
miner revenue, SOPR (spent output profit ratio). These are leading indicators
that price data alone cannot provide.

**Key free-tier Glassnode metrics:**
- `addresses/active_count` — network activity
- `transactions/count` — throughput signal
- `market/mvrv_ratio` — market value vs realized value (valuation)
- `indicators/sopr` — profit/loss of spent outputs
- `mining/revenue_sum` — miner selling pressure

**Sessions:**

**Session A — Spec + test-first (spec + test, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Write spec for src/quant_engine/data/sources/glassnode.py.
Save to docs/specs/glassnode_spec.md.
Same interface contract as FRED: fetch(series_id, start, end) -> pd.DataFrame.
API key from environment: GLASSNODE_API_KEY.
Endpoint: https://api.glassnode.com/v1/metrics/{category}/{metric}
Then write 4 tests in tests/test_glassnode.py (mock all HTTP):
1. fetch() happy path with mocked response
2. ValueError on unknown metric
3. ConnectionError on network failure
4. Returns correct DatetimeIndex type
```

**Session B — Implement (build, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/glassnode_spec.md and tests/test_glassnode.py.
Implement src/quant_engine/data/sources/glassnode.py to pass all 4 tests.
Add to src/quant_engine/data/sources/__init__.py.
Same constraints as all other connectors.
```

```bash
pytest tests/test_glassnode.py -v
```

**Git:**
```
feat(data): add Glassnode on-chain data connector
test(data): add Glassnode connector tests
```

---

### Week 7 — Polymarket Prediction Market Connector

**Goal:** build the Polymarket connector. Prediction market prices are
calibrated probabilities — a BTC price target market trading at 0.72
means the crowd assigns 72% probability to that outcome. This is a
different signal type from everything else in the engine.

**Sessions:**

**Session A — Research + Spec (spec, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Research the Polymarket API (https://docs.polymarket.com) and write
the interface spec for src/quant_engine/data/sources/polymarket.py.
Save to docs/specs/polymarket_spec.md.
The connector must:
- fetch_market(market_id: str) -> dict with keys: question, probability, volume
- fetch_btc_markets() -> pd.DataFrame of all active BTC-related markets
  with columns: market_id, question, probability, volume, end_date
- No API key required (public endpoint)
- Return probabilities as float in [0, 1]
Write spec only.
```

**Session B — Test-first + Implement (test + build, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/polymarket_spec.md.
Write 3 tests in tests/test_polymarket.py (mock all HTTP), then implement
src/quant_engine/data/sources/polymarket.py to pass them.
Tests: happy path, empty market list (no BTC markets), ConnectionError.
Add to src/quant_engine/data/sources/__init__.py.
```

```bash
pytest tests/test_polymarket.py -v
```

**Git:**
```
feat(data): add Polymarket prediction market connector
test(data): add Polymarket connector tests
```

---

### Week 8 — Sentiment Connector + Connector Integration Test

**Goal:** build the Fear & Greed sentiment connector, then run an integration
test that calls all four connectors in sequence and verifies their outputs
can be merged into a single aligned DataFrame. This is the first end-to-end
test of the data layer.

**Sessions:**

**Session A — Fear & Greed connector (build, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Build src/quant_engine/data/sources/fear_greed.py.
API: https://api.alternative.me/fng/ (free, no key required).
Interface: fetch(start, end) -> pd.DataFrame with DatetimeIndex,
columns: value (int 0-100), classification (str).
Write 3 tests in tests/test_fear_greed.py, then implement.
Add to src/quant_engine/data/sources/__init__.py.
```

**Session B — Integration test (integration, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Write an integration test in tests/test_data_integration.py.
It must:
1. Call fetch() on each of the 4 connectors with mocked HTTP responses
2. Verify each returns a DataFrame with DatetimeIndex
3. Merge all 4 into a single DataFrame aligned on the same date range
4. Assert no columns are duplicated, no index gaps > 7 days
This tests that the shared interface contract holds across all connectors.
```

```bash
pytest tests/test_data_integration.py -v
```

**Gate check:** all 4 connectors pass integration test. Data layer complete.

**Git:**
```
feat(data): add Fear & Greed sentiment connector
test(data): add connector integration test — shared interface verified
chore(release): tag v0.3.0 — data connector layer complete
```

**Phase 2 complete. quant-engine/ now has 4 live data sources with
a uniform interface. The feature pipeline can treat them all identically.**

---

## Phase 3 — Feature Pipeline (Weeks 9–12)
**Goal:** build `src/quant_engine/features/pipeline.py` — the module that
transforms raw connector outputs into clean feature DataFrames for the HMM
and ensemble models. This is the most architecturally important module in
the entire package. Everything downstream depends on its interface.

**Why this is its own phase:** the feature pipeline is where signal design
happens. The wrong features produce wrong regime labels. The wrong interface
makes it impossible for Track 2 and Track 3 to use the engine. Spend more
time here than anywhere else.

---

### Week 9 — Feature Pipeline Spec

**Goal:** write the complete spec before any code. One full week on the spec.
This is not slow — a wrong pipeline interface costs 3 weeks of rework.

**Sessions:**

**Session A — Interface design from HMM requirements (spec, 60 min):**

Terminal A (quant-btc/ — read HMM requirements):
```bash
cd E:/quant-btc
claude
```
```
Read src/models/hmm_regime.py in full.
List every feature the HMM currently expects as input:
variable name, dtype, expected range, how it is computed.
Deliverable: a typed feature manifest — one row per feature.
```

Terminal B (quant-engine/ — write spec):
```bash
cd E:/quant-engine
claude
```
```
Using this HMM feature manifest: [paste Terminal A output]
Write the interface spec for src/quant_engine/features/pipeline.py.
Save to docs/specs/pipeline_spec.md.
The pipeline must:
- Accept: Dict[str, pd.DataFrame] — one DataFrame per connector
- Return: pd.DataFrame with DatetimeIndex, one column per feature
- Handle missing data with forward-fill then drop (document the policy)
- Be stateless — same inputs always produce same outputs
- Expose: fit(data), transform(data), fit_transform(data) — sklearn convention
Write the full class signature, all method signatures, docstrings,
and one complete usage example. No implementation.
```

**Session B — Review + stress-test the spec (spec review, 45 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/pipeline_spec.md.
Stress-test this spec by answering:
1. What happens if one connector returns an empty DataFrame?
2. What happens if connectors have different date ranges?
3. What happens if a feature has >10% NaN values?
4. Can Track 2 call transform() without calling fit() first?
5. Is the output DataFrame deterministic given the same inputs?
For each: state whether the spec handles it, and if not, propose the fix.
Do not rewrite the spec yet — list amendments only.
```

Update `docs/specs/pipeline_spec.md` with the amendments.

**Git:**
```
docs(specs): add feature pipeline interface spec
docs(specs): add pipeline spec amendments from stress-test review
```

---

### Week 10 — Feature Pipeline: Test-First

**Goal:** write the full test suite for pipeline.py before writing a line
of implementation. By the end of this week you have 8 tests that define
exactly what the pipeline must do.

**Session — Write all tests (test, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/pipeline_spec.md.
Write 8 tests in tests/test_pipeline.py — no implementation exists yet.
Tests must cover:
1. fit_transform() happy path — all 4 connectors returning valid data
2. Output has correct column names matching the feature manifest
3. Output DatetimeIndex is monotonically increasing
4. Empty connector input raises ValueError
5. Misaligned date ranges are handled (forward-fill applied)
6. Features with >10% NaN are dropped with a logged warning
7. transform() before fit() raises RuntimeError
8. Determinism — same inputs produce identical outputs (call twice, assert equal)
Use mocked connector data (pandas DataFrames with synthetic values).
Do NOT implement pipeline.py.
```

```bash
pytest tests/test_pipeline.py -v
```
Expected: 8 failures (pipeline doesn't exist). That is correct.

**Git:**
```
test(features): add pipeline test suite — 8 tests, all failing (TDD)
```

---

### Week 11 — Feature Pipeline: Implementation

**Goal:** implement pipeline.py to pass all 8 tests. Work test by test —
don't try to pass all 8 at once.

**Sessions:**

**Session A — Implement core pipeline (build, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/pipeline_spec.md and tests/test_pipeline.py.
Implement src/quant_engine/features/pipeline.py to pass tests 1, 2, 3.
Work incrementally — after each test passes, move to the next.
Run pytest tests/test_pipeline.py -v after each implementation step.
Constraint: PEP 8, type hints, Google docstrings, pathlib, logging (no print).
```

**Session B — Handle edge cases (build, 60 min):**
```bash
cd E:/quant-engine
claude
```
```
Read src/quant_engine/features/pipeline.py (current state).
Tests 4, 5, 6, 7, 8 are still failing.
Fix each one. Handle: empty input, misaligned dates, NaN policy,
state guard (fit before transform), determinism.
After each fix, run pytest tests/test_pipeline.py -k "test_N" to verify.
```

```bash
pytest tests/test_pipeline.py -v
```
Expected: 8 passing.

**Git:**
```
feat(features): implement feature pipeline — 8/8 tests passing
```

---

### Week 12 — Pipeline Integration + Gate 3 Readiness Check

**Goal:** wire the feature pipeline to the real connectors and the promoted
HMM model. Run an end-to-end test: connectors → pipeline → HMM → regime labels.
This is the Gate 3 readiness check.

**Session A — End-to-end integration test (integration, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Write tests/test_end_to_end.py — a full integration test:
1. Mock all 4 connectors returning 180 days of synthetic data
2. Run FeaturePipeline.fit_transform() on the mocked data
3. Pass the feature DataFrame to the promoted HMMRegime model
4. Assert: regime labels are a pd.Series with DatetimeIndex,
   values are integers in {0, 1, 2} (3 regimes),
   length matches the feature DataFrame
5. Assert: no NaN values in regime labels
This is the first end-to-end test of the full signal pipeline.
```

**Session B — Gate 3 readiness review (review, 45 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/gate_status.md and the full test suite output from:
pytest tests/ -v --tb=short
Answer: is quant-engine/ ready for Gate 3?
Gate 3 criteria: multi-signal ensemble operational, commodity pricer exists.
What is missing? What is the next build priority?
Be specific — list gaps, not vague statements.
```

**Git:**
```
test(integration): add end-to-end connector → pipeline → HMM test
docs(gates): update gate_status.md with Phase 3 results
chore(release): tag v0.4.0 — feature pipeline complete, Gate 3 check done
```

**Phase 3 complete. quant-engine/ can now take multi-source data,
build features, and produce regime labels. The engine works end-to-end.**

---

## Phase 4 — Track Unlocks (Weeks 13–20)
**Goal:** build the two modules that unlock Track 2 and Track 3.
These are new mathematical implementations — not promotions from quant-btc/.

---

### Week 13–15 — LMSR Market Maker (Track 2 unlock)

**Goal:** implement the Logarithmic Market Scoring Rule market maker.
This is the pricing engine for the Track 2 prediction platform.

**Week 13 — LMSR Theory + Spec:**

Before coding, understand the math.

**LMSR fundamentals:**

The LMSR cost function for a two-outcome market:
```
C(q) = b * ln(e^(q₁/b) + e^(q₂/b))
```
where q₁, q₂ are shares outstanding and b is the liquidity parameter.

The price of outcome i:
```
p_i = e^(qi/b) / Σⱼ e^(qⱼ/b)
```

The cost to move from quantity vector q to q':
```
cost = C(q') - C(q)
```

Key properties you must implement correctly:
- Prices always sum to 1 (valid probability distribution)
- b controls market depth — larger b = more liquidity = less price impact
- Maximum loss is bounded: b * ln(n) where n is number of outcomes
- Prices move continuously — no discrete jumps

**Session A — Spec (60 min):**
```bash
cd E:/quant-engine
claude
```
```
Write the interface spec for src/quant_engine/amm/lmsr.py.
Save to docs/specs/lmsr_spec.md.
The LMSR class must implement:
- __init__(b: float, n_outcomes: int)
- cost(quantities: np.ndarray) -> float  [C(q) function]
- price(quantities: np.ndarray) -> np.ndarray  [p_i for all i]
- trade_cost(q_before: np.ndarray, q_after: np.ndarray) -> float
- max_loss() -> float  [b * ln(n)]
Mathematical constraints that must be enforced:
- b > 0
- n_outcomes >= 2
- prices always sum to 1.0 (within float tolerance)
- trade_cost is always positive for a buyer
Write mathematical docstrings — include the formula in each method.
```

**Week 14 — LMSR Test-First + Implementation:**

**Session A — Tests (45 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/lmsr_spec.md.
Write 6 tests in tests/test_lmsr.py:
1. prices sum to 1.0 for any quantity vector
2. equal quantities → equal prices (symmetry)
3. trade_cost is positive for a buyer
4. max_loss equals b * ln(n)
5. ValueError when b <= 0
6. price impact decreases as b increases (larger b = lower price impact per trade)
```

**Session B — Implement (90 min):**
```bash
cd E:/quant-engine
claude
```
```
Read docs/specs/lmsr_spec.md and tests/test_lmsr.py.
Implement src/quant_engine/amm/lmsr.py to pass all 6 tests.
Use numpy only — no scipy, no external dependencies.
The cost function uses the log-sum-exp trick for numerical stability:
  log(Σ e^xᵢ) = max(x) + log(Σ e^(xᵢ - max(x)))
This prevents overflow when quantities are large.
Explain why you use this trick in the docstring.
```

```bash
pytest tests/test_lmsr.py -v
```

**Week 15 — LMSR Integration + Market Simulation:**

**Session — Simulate a market (integration, 90 min):**
```bash
cd E:/quant-engine
claude
```
```
Write a notebook notebooks/lmsr_market_simulation.ipynb that:
1. Creates an LMSR market with b=100, 2 outcomes (BTC above/below target)
2. Simulates 50 sequential trades with random quantities
3. Plots: price path over trades, cumulative cost, max_loss boundary
4. Shows that prices always stay in (0,1) and sum to 1
This is the Track 2 demo — it should be presentable.
```

**Git:**
```
feat(amm): implement LMSR market maker
test(amm): add 6 mathematical correctness tests
docs(notebooks): add LMSR market simulation demo
chore(release): tag v0.5.0 — Track 2 unlock complete
```

---

### Week 16–18 — Commodity Pricer (Track 3 unlock)

**Goal:** implement a harvest yield token pricing model for Track 3 (RWA platform).
This prices tokens backed by agricultural commodity yields — a real yield
with seasonal patterns and weather risk.

**Week 16 — Theory + Spec:**

**Commodity yield token pricing framework:**

A yield token backed by commodity harvest has value driven by:
```
V(t) = E[Y(T)] * P(t) * e^(-r*(T-t))
```
where Y(T) is expected yield at harvest, P(t) is current commodity price,
r is risk-free rate, T-t is time to harvest.

Expected yield follows a seasonal mean-reverting process:
```
dY = κ(μ(t) - Y)dt + σ_Y * dW_Y
```
where μ(t) is seasonal mean (Fourier series approximation).

Commodity price follows geometric Brownian motion with seasonal drift:
```
dP = (μ_P + s(t))P dt + σ_P * P * dW_P
```

**Session A — Spec (60 min):**
```bash
cd E:/quant-engine
claude
```
```
Write the interface spec for src/quant_engine/models/commodity_pricer.py.
Save to docs/specs/commodity_pricer_spec.md.
The pricer must implement:
- __init__(kappa, mu_annual, sigma_yield, sigma_price, risk_free_rate)
- price(current_yield, current_price, time_to_harvest) -> float
- simulate(n_paths, n_steps, time_to_harvest) -> np.ndarray of shape (n_paths,)
- confidence_interval(current_yield, current_price, time_to_harvest,
                       alpha=0.95) -> tuple[float, float]
Include the mathematical model in the class docstring.
```

**Weeks 17–18 — Test-first + Implementation:**
Follow the same pattern as LMSR:
- Week 17: write 5 tests, then implement to pass them
- Week 18: Monte Carlo validation — simulate 10,000 paths, verify the
  distribution has the right mean and variance analytically

**Git:**
```
feat(models): implement commodity yield token pricer
test(models): add 5 mathematical correctness tests for commodity pricer
docs(notebooks): add Monte Carlo validation notebook
chore(release): tag v0.6.0 — Track 3 unlock complete
```

---

### Weeks 19–20 — API Layer + Full Integration

**Goal:** expose a clean top-level API so Track 2, Track 3, and Track 4
can import from quant-engine/ with a single import line.

**Week 19 — Clean API design:**

```bash
cd E:/quant-engine
claude
```
```
Design the top-level API for src/quant_engine/__init__.py.
Other tracks will import like this:
  from quant_engine import FeaturePipeline, HMMRegime, LMSR, CommodityPricer
  from quant_engine.data import FREDConnector, GlassnodeConnector
  from quant_engine.stats import stationarity_report, garch_vol

Write the __init__.py that exposes these imports cleanly.
Then write a one-page docs/API_REFERENCE.md showing:
- Every public class with its constructor signature
- Every public function with its signature
- One usage example per class
This is the document you hand to Track 2 and Track 3 developers.
```

**Week 20 — Final integration test + v1.0.0:**

```bash
cd E:/quant-engine
claude
```
```
Write tests/test_public_api.py — tests that verify the public API contract.
For each exported class and function:
1. Import it from the top level (from quant_engine import X)
2. Instantiate or call it with minimal valid input
3. Assert it returns the documented type
This ensures no refactoring breaks the public API without a failing test.
```

```bash
pytest tests/ -v --tb=short
```

**Final gate check — all must pass:**
- [ ] Full test suite green
- [ ] `pip install -e .` from a clean venv works
- [ ] `from quant_engine import FeaturePipeline, HMMRegime, LMSR` works
- [ ] Track 2 can import and use LMSR
- [ ] Track 3 can import and use CommodityPricer

**Git:**
```
feat(api): add clean top-level public API
test(api): add public API contract tests
docs(api): add API reference document
chore(release): tag v1.0.0 — quant-engine production ready
```

---

## Gate Summary

| Gate | Criteria | Week target |
|---|---|---|
| Foundation | 22 promoted modules, all tested | Week 4 |
| Data layer | 4 connectors, shared interface verified | Week 8 |
| Feature pipeline | End-to-end connector→pipeline→HMM passing | Week 12 |
| Track 2 unlock | LMSR implemented, 6 tests passing | Week 15 |
| Track 3 unlock | Commodity pricer implemented, validated | Week 18 |
| v1.0.0 | Public API clean, full test suite green | Week 20 |

---

## Weekly Rhythm

**Same session structure every week — regardless of which phase:**

```
Session 1 (audit or spec):   understand what you are building before touching code
Session 2 (test or build):   write tests first, then implement
Session 3 (verify + commit): pytest green, git commit, update gate_status.md
```

Never skip Session 1. The most expensive mistake is implementing
the wrong interface because you didn't spec it first.
Never skip Session 3. A module without a green test suite did not ship.
