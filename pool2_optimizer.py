"""
Masters Pool 2 — "Tiger King" Pool Optimizer
Pick 1 from Tiers 1-5, Pick 3 from Tier 6. Lowest combined score wins.
"""

import itertools
import math

import numpy as np
import pandas as pd

from pool2_config import POOL2_TIERS, fractional_to_implied_prob
from data_collector import AUGUSTA_HISTORY, get_augusta_history


def score_pool2_golfers() -> pd.DataFrame:
    """Score all golfers for Pool 2 using our calibrated model."""

    # Load model params for odds-to-score calibration
    from scipy.optimize import curve_fit

    # Same calibration as Pool 1 but using fractional odds
    # Calibration points: implied_prob -> expected score vs par (4 rounds)
    probs = np.array([0.20, 0.05, 0.01, 0.005, 0.001, 0.0002])
    scores = np.array([-13, -7, +1, +4, +8, +14])

    def log_model(x, a, b):
        return a * np.log(x) + b
    popt, _ = curve_fit(log_model, probs, scores)
    a, b = popt

    rows = []
    for tier_num, tier_data in POOL2_TIERS.items():
        for golfer_name, odds_frac, world_rank in tier_data["golfers"]:
            implied_prob = fractional_to_implied_prob(odds_frac)
            expected_score = a * math.log(implied_prob) + b

            # Cut probability (calibrated sigmoid)
            log_odds = math.log(odds_frac)
            # P(cut) drops from ~95% at 4/1 to ~10% at 5000/1
            cut_prob = 1 / (1 + math.exp(1.0 * log_odds - 4.5))

            # Augusta history adjustment
            augusta = get_augusta_history(golfer_name)
            augusta_sg = augusta["augusta_sg_per_round"]
            augusta_starts = augusta["augusta_starts"]

            # Score adjustment from Augusta history
            weight = min(augusta_starts, 5) / 5
            augusta_adj = -weight * augusta_sg * 1.5  # ~1.5 strokes per SG/round
            augusta_adj = max(-3, min(3, augusta_adj))

            # Course fit from SG data (use expected from odds as proxy)
            adjusted_score = expected_score + augusta_adj * 0.3

            # Risk-adjusted score (accounting for cut penalty)
            cut_penalty_total = 10  # ~5 per round * 2 rounds
            cut_line_plus = 4.5  # R1+R2 if miss ≈ cut_line + 1
            total_if_miss = cut_line_plus + cut_penalty_total

            risk_adj = cut_prob * adjusted_score + (1 - cut_prob) * total_if_miss

            rows.append({
                "golfer": golfer_name,
                "tier": tier_num,
                "odds_frac": odds_frac,
                "implied_prob": implied_prob,
                "world_rank": world_rank,
                "expected_score": round(adjusted_score, 1),
                "cut_prob": round(cut_prob, 2),
                "risk_adjusted": round(risk_adj, 1),
                "augusta_sg": round(augusta_sg, 2),
                "augusta_starts": augusta_starts,
            })

    return pd.DataFrame(rows)


def optimize_pool2() -> dict:
    """Find optimal picks for Pool 2."""
    df = score_pool2_golfers()

    best_card = {}
    total_risk_adj = 0
    total_expected = 0
    total_cut_prob = 0

    print("=" * 70)
    print("POOL 2 ('TIGER KING') — OPTIMAL PICKS")
    print("Lowest combined score wins. Cut penalty applies.")
    print("=" * 70)

    # Tiers 1-5: pick best single golfer by risk-adjusted score
    for tier_num in range(1, 6):
        tier_df = df[df["tier"] == tier_num].sort_values("risk_adjusted")
        best = tier_df.iloc[0]

        best_card[tier_num] = {
            "picks": [best["golfer"]],
            "details": tier_df.to_dict("records"),
        }
        total_risk_adj += best["risk_adjusted"]
        total_expected += best["expected_score"]
        total_cut_prob += best["cut_prob"]

        print(f"\nTier {tier_num} (pick 1):")
        for _, r in tier_df.iterrows():
            marker = " <<<" if r["golfer"] == best["golfer"] else ""
            print(f"  {r['golfer']:25s}  {r['odds_frac']:>4d}/1  WR#{r['world_rank']:>3d}  "
                  f"E[S]={r['expected_score']:+.1f}  P[Cut]={r['cut_prob']:.0%}  "
                  f"RiskAdj={r['risk_adjusted']:+.1f}  AugSG={r['augusta_sg']:.2f}{marker}")

    # Tier 6: pick best 3 by risk-adjusted score
    tier6_df = df[df["tier"] == 6].sort_values("risk_adjusted")
    top3 = tier6_df.head(3)
    top3_names = top3["golfer"].tolist()

    # Also try optimization: enumerate top combos
    tier6_golfers = tier6_df.head(15)  # consider top 15 candidates
    best_combo_score = float("inf")
    best_combo = None

    for combo in itertools.combinations(tier6_golfers.itertuples(), 3):
        combo_score = sum(r.risk_adjusted for r in combo)
        if combo_score < best_combo_score:
            best_combo_score = combo_score
            best_combo = [r.golfer for r in combo]

    best_card[6] = {
        "picks": best_combo,
        "details": tier6_df.to_dict("records"),
    }
    total_risk_adj += best_combo_score
    combo_expected = sum(tier6_df[tier6_df["golfer"].isin(best_combo)]["expected_score"])
    combo_cut = tier6_df[tier6_df["golfer"].isin(best_combo)]["cut_prob"].mean()
    total_expected += combo_expected
    total_cut_prob += combo_cut * 3

    print(f"\nTier 6 (pick 3):")
    for _, r in tier6_df.head(20).iterrows():
        marker = " <<<" if r["golfer"] in best_combo else ""
        print(f"  {r['golfer']:25s}  {r['odds_frac']:>4d}/1  WR#{r['world_rank']:>3d}  "
              f"E[S]={r['expected_score']:+.1f}  P[Cut]={r['cut_prob']:.0%}  "
              f"RiskAdj={r['risk_adjusted']:+.1f}  AugSG={r['augusta_sg']:.2f}{marker}")

    # Summary
    n_picks = 8
    avg_cut = total_cut_prob / n_picks

    print(f"\n{'='*70}")
    print(f"OPTIMAL CARD:")
    print(f"{'='*70}")
    for tier_num in range(1, 7):
        picks = best_card[tier_num]["picks"]
        for g in picks:
            row = df[df["golfer"] == g].iloc[0]
            print(f"  Tier {tier_num}: {g:25s} ({row['odds_frac']}/1)  "
                  f"E[S]={row['expected_score']:+.1f}  P[Cut]={row['cut_prob']:.0%}")

    print(f"\n  Total E[Score]:      {total_expected:+.1f}")
    print(f"  Total Risk-Adjusted: {total_risk_adj:+.1f}")
    print(f"  Avg P[Make Cut]:     {avg_cut:.0%}")

    # Tiebreaker
    print(f"\n  Tiebreaker: Winning score prediction = -12")
    print(f"  (Scheffler favored at 4/1, his typical winning score at Augusta)")

    return {"card": best_card, "df": df, "total_risk_adj": total_risk_adj}


if __name__ == "__main__":
    optimize_pool2()
