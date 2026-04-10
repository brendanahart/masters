# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A data-driven optimizer for two 2026 Masters golf pools. Pool 1 picks 10 golfers across 4 tiers (A/B/C/D) with 3 risk profiles. Pool 2 ("Tiger King") picks 1 from each of Tiers 1-5 and 3 from Tier 6. Both use ML-trained models, Augusta history, and game theory (ownership leverage).

## Commands

```bash
# Setup
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# Pipeline (run in order for fresh build)
python data_collector.py          # Scrape/build golfer stats → data/*.csv
python backtester.py              # Train Ridge/Lasso on 2015-2025 Masters → data/model_params.json
python model.py                   # Score all Pool 1 golfers (prints tier rankings)
python optimizer.py               # Generate 3 optimized Pool 1 lineups + Scheffler side bet
python pool2_optimizer.py         # Generate optimal Pool 2 card

# Dashboard
streamlit run dashboard.py --server.headless true
```

## Architecture

**Data flow:** `config.py` → `data_collector.py` → `backtester.py` → `model.py` → `optimizer.py` → `dashboard.py`

- **config.py** — Ground truth for Pool 1: all 95 golfers (tiers A-D + Scheffler side bet), American odds, `COMPETITOR_ENTRIES` (24 entries), `RESTRICTED_GROUP` (max 1 of Rahm/McIlroy/DeChambeau in Tier A), `NAME_ALIASES` for cross-source matching.
- **pool2_config.py** — Ground truth for Pool 2: 6 tiers, fractional odds (not American), world ranks.
- **data_collector.py** — `AUGUSTA_HISTORY` dict is the verified Augusta performance database (~55 golfers). `get_augusta_history()` regresses toward 0 for small samples (weight = starts/(starts+5)). Missing golfers default to 0.0 SG, 50% cut rate.
- **backtester.py** — `HISTORICAL_MASTERS` dict has 11 years of field data. Trains Ridge+Lasso+XGBoost with Leave-One-Year-Out CV. Outputs `data/model_params.json` with coefficients, scaler params, and CV metrics.
- **model.py** — Ensemble of Ridge+Lasso (weighted by inverse RMSE). Cut probability uses a calibrated sigmoid, NOT the logistic regression from backtester (that was too aggressive for mid-tier). Three composite scores: `score_safe`, `score_balanced`, `score_contrarian`.
- **optimizer.py** — Decomposed tier-by-tier enumeration. Top 50 combos per tier → 50^4 cross-tier search. Enforces restricted group + tier count constraints.
- **dashboard.py** — Streamlit app, 7 tabs. `@st.cache_data` on expensive operations. Monte Carlo runs 10K simulations.

## Critical Conventions

**Golfer names must match exactly** across files. Canonical format: `"S. Scheffler"`, `"L. Åberg"` (with accents), `"J.Rahm"` (no space — legacy inconsistency). Use `NAME_ALIASES` in config.py when matching external data sources.

**Lower scores = better** everywhere. Expected score, risk-adjusted score, and all composite scores are negative for good players. Don't accidentally flip sort direction.

**Pool 1 uses American odds** (+550, +1100, etc.). **Pool 2 uses fractional odds** (4/1, 9/1, etc.). Different conversion functions: `1/(odds/100+1)` vs `1/(odds+1)`.

**Cut probability model**: The backtester's logistic regression was replaced by a hand-calibrated sigmoid in model.py (lines 150-155) because the trained model gave absurd probabilities for mid/long-tier golfers. If retraining, verify cut probabilities for Tier C/D players are reasonable (not 4% for +15000 golfers).

**Augusta history data** (`AUGUSTA_HISTORY` in data_collector.py) was manually compiled and verified against masters.com/PGA Tour records through the 2025 Masters. When adding new golfers or updating, verify starts/cuts against actual tournament records.

**Pool 2 optimizer** (pool2_optimizer.py) uses its own scoring calibration separate from Pool 1's model.py — it calls `data_collector.get_augusta_history()` directly rather than going through model.py.
