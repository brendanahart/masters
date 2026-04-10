# Masters Pool 2026 Optimizer

Data-driven lineup optimizer for two 2026 Masters golf pools. Uses ML-trained models (Ridge/Lasso regression on 2015-2025 Masters data), Augusta National course history, strokes gained analysis, and game theory (ownership leverage) to maximize win probability.

## Pools

**Pool 1 ("Andrew Hartman Pool")** — ~25 entries, $100 buy-in. Pick 3 from Tier A, 3 from Tier B, 2 from Tier C, 2 from Tier D (plus alternates). Max 1 of Rahm/McIlroy/DeChambeau. Scheffler excluded (side bet only). Cut penalty applies.

**Pool 2 ("Tiger King")** — Pick 1 from each of Tiers 1-5, pick 3 from Tier 6. Lowest combined score wins. Cut penalty applies. Tiebreaker = winning golfer's score.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the full pipeline:

```bash
python data_collector.py      # Build golfer stats from odds, SG data, Augusta history
python backtester.py          # Train models on 2015-2025 historical Masters data
python model.py               # Score all golfers
python optimizer.py           # Generate optimal Pool 1 lineups (safe/balanced/contrarian)
python pool2_optimizer.py     # Generate optimal Pool 2 card
```

Launch the interactive dashboard:

```bash
streamlit run dashboard.py
```

## Dashboard

Seven tabs covering both pools:

1. **Recommended Lineups** — Three risk profiles (safe, balanced, contrarian) with ownership analysis
2. **Golfer Rankings** — Tier-by-tier scoring with expected score, cut probability, risk-adjusted score
3. **Competitor Analysis** — Ownership heatmaps and overlap with 24 competitor entries
4. **Model Backtest** — Cross-validation results, feature importance, model vs odds-only baseline
5. **Scheffler Side Bet** — Win probability analysis and score prediction
6. **Monte Carlo Simulation** — 10K tournament simulations for win probability estimation
7. **Tiger King Pool** — Pool 2 optimal picks with tier-by-tier rankings

## Model

- **Training**: Ridge and Lasso regression with Leave-One-Year-Out cross-validation on ~900 golfer-tournament observations (2015-2025)
- **Features**: Log implied probability, log probability squared, odds rank
- **Augusta adjustment**: Historical strokes gained per round at Augusta, regressed for small sample sizes
- **Course fit**: SG component weighting tuned for Augusta (approach 35%, off-tee 30%, around-green 20%, putting 15%)
- **Cut probability**: Calibrated sigmoid based on historical Masters cut rates by odds tier
- **Risk-adjusted score**: Expected score weighted by cut probability, with penalty for missed cuts
- **Leverage**: Per-tier contrarian bonus based on competitor ownership data

## Data Sources

- Sportsbook odds (from pool spreadsheet)
- Augusta National historical performance (manually compiled, verified through 2025)
- Historical Masters results 2015-2025 (ESPN)
- Strokes gained statistics (estimated from odds when scraping unavailable)
- Competitor entries (24 entries from pool spreadsheet)
