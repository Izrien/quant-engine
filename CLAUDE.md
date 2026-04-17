# quant-engine/ — Production Multi-Signal Engine

## Role of this repo
Installable Python package. Only validated, promoted modules from quant-btc/.
Imported by: Track 2 (prediction platform), Track 3 (RWA pricer), Track 4 (credit engine).
NOT a research repo — no experiments, no dead ends, no Binance-specific code.

## Code standards (non-negotiable)
- Python 3.11, PEP 8, type hints everywhere, Google docstrings
- pathlib.Path for all file paths (no os.path)
- logging module (no print statements in src/)
- Every public function/class exported in its module's __init__.py
- Every module must be importable without Binance credentials or live connections

## Package layout
src/quant_engine/
  data/
    sources/         → connectors: glassnode.py, fred.py, polymarket.py
    connectors/      → base classes and shared HTTP utilities
  features/
    pipeline.py      → PRIORITY 1 — feature engineering from raw signals
  models/            → promoted from quant-btc/ (GARCH, HMM, Kalman, etc.)
  backtest/          → promoted from quant-btc/ (walk-forward, purged CV, metrics)
  risk/              → promoted from quant-btc/ (drawdown, position sizing)
  stats/             → promoted from quant-btc/ (hypothesis, stationarity, etc.)
  signals/           → ensemble signal combination layer
  amm/
    lmsr.py          → LMSR market maker for Track 2
  __init__.py        → top-level exports

## Git workflow
- Feature branches off `main`
- Conventional commits: feat/fix/docs/chore/refactor/test(scope): message
- PR required before merging
- Promotion from quant-btc/: copy module, strip Binance coupling, add __init__ export

## Promotion checklist (before adding any module)
1. Module has live validation gate passed (Sharpe ≥ 1.0 OOS minimum)
2. No import of binance_client or Binance-specific types
3. All file paths use pathlib.Path
4. Public API exported in module __init__.py
5. At least one unit test in tests/

## Build priority order
1. src/quant_engine/features/pipeline.py  ← MISSING, blocks Gate 3
2. src/quant_engine/data/sources/fred.py  ← macro signals (free)
3. src/quant_engine/data/sources/glassnode.py  ← on-chain signals
4. src/quant_engine/data/sources/polymarket.py  ← prediction market feed
5. src/quant_engine/amm/lmsr.py  ← unlocks Track 2
6. models/commodity_pricer.py  ← unlocks Track 3

## What NOT to do in this repo
- Do not add research notebooks or exploratory code
- Do not hardcode Binance endpoints or Binance response schemas
- Do not add strategy execution logic (that stays in quant-btc/src/execution/)
- Do not merge a module that doesn't have a passing test

## Key references
- Gate status: see docs/gate_status.md
- Promotion log: see docs/promotion_log.md
- API contracts: see docs/api_contracts.md
