"""
Masters Pool 2026 — Scoring Model
Uses ML-trained weights from backtester to score each golfer.
Produces: E[S], P[make_cut], E[S_adj], upside, leverage.
"""

import json
import math
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from config import GOLFERS, compute_ownership

DATA_DIR = Path(__file__).parent / "data"


def load_model_params() -> dict:
    """Load trained model parameters from backtester output."""
    with open(DATA_DIR / "model_params.json") as f:
        return json.load(f)


def load_golfer_data() -> pd.DataFrame:
    """Load enriched golfer stats."""
    return pd.read_csv(DATA_DIR / "golfer_stats_enriched.csv")


def compute_features(row: pd.Series) -> np.ndarray:
    """Compute feature vector for a golfer matching backtester's feature set."""
    implied_prob = row["implied_prob"]
    log_prob = math.log(implied_prob)
    log_prob_sq = log_prob ** 2

    # Compute odds rank within tier (approximate)
    odds = row["odds"]
    odds_rank = row.get("odds_rank_in_tier", 5)  # will be set later

    return np.array([log_prob, log_prob_sq, odds_rank])


def score_golfers(df: pd.DataFrame, params: dict) -> pd.DataFrame:
    """
    Score all golfers using the trained model.
    Returns DataFrame with all scoring metrics.
    """
    # Compute odds rank within each tier
    df = df.copy()
    df["odds_rank_in_tier"] = df.groupby("tier")["odds"].rank(method="min")

    # Also compute global odds rank
    df["odds_rank_global"] = df["odds"].rank(method="min")

    # Load model parameters
    scaler_mean = np.array(params["scaler_mean"])
    scaler_scale = np.array(params["scaler_scale"])
    ridge_coef = np.array(params["ridge"]["coef"])
    ridge_intercept = params["ridge"]["intercept"]
    lasso_coef = np.array(params["lasso"]["coef"])
    lasso_intercept = params["lasso"]["intercept"]
    cut_coef = np.array(params["cut_model"]["coef"])
    cut_intercept = params["cut_model"]["intercept"]
    avg_cut_penalty = params["avg_cut_penalty_per_round"]

    # Build feature matrix
    features_list = []
    for _, row in df.iterrows():
        log_prob = math.log(row["implied_prob"])
        features_list.append([
            log_prob,
            log_prob ** 2,
            row["odds_rank_global"],
        ])
    X = np.array(features_list)

    # Scale features
    X_scaled = (X - scaler_mean) / scaler_scale

    # ─── Expected Score (ensemble of Ridge + Lasso) ──────────────────────
    ridge_pred = X_scaled @ ridge_coef + ridge_intercept
    lasso_pred = X_scaled @ lasso_coef + lasso_intercept

    # Ensemble: weight by inverse RMSE from CV
    ridge_rmse = params["cv_results"]["ridge"]["rmse"]
    lasso_rmse = params["cv_results"]["lasso"]["rmse"]
    w_ridge = (1 / ridge_rmse) / (1 / ridge_rmse + 1 / lasso_rmse)
    w_lasso = 1 - w_ridge

    base_expected = w_ridge * ridge_pred + w_lasso * lasso_pred

    # ─── Augusta History Adjustment ──────────────────────────────────────
    # Course history is a STRONG signal at Augusta (research-backed)
    # Adjust expected score based on historical Augusta SG per round
    augusta_adj = np.zeros(len(df))
    if "augusta_sg_per_round" in df.columns:
        augusta_sg = df["augusta_sg_per_round"].values
        # Each 1.0 SG/round at Augusta ≈ 4 strokes over tournament
        # But we regress: weight = min(starts, 5) / 5
        augusta_starts = df.get("augusta_starts", pd.Series(np.zeros(len(df)))).values
        weight = np.minimum(augusta_starts, 5) / 5
        # Max adjustment: ±3 strokes (don't let Augusta history dominate)
        augusta_adj = -weight * augusta_sg * 2.0  # negative = better
        augusta_adj = np.clip(augusta_adj, -3, 3)

    # ─── SG-Based Course Fit Adjustment ──────────────────────────────────
    # Augusta rewards: Approach > Off-tee > Around-green >> Putting
    # Dry 2026 conditions amplify approach play importance
    course_fit_adj = np.zeros(len(df))
    if all(col in df.columns for col in ["sg_approach", "sg_off_tee", "sg_around_green", "sg_putting"]):
        sg_app = df["sg_approach"].values
        sg_ott = df["sg_off_tee"].values
        sg_arg = df["sg_around_green"].values
        sg_putt = df["sg_putting"].values

        # Augusta-specific weights (DataGolf research + dry conditions)
        # Approach gets extra weight for 2026 dry conditions
        course_fit = (
            0.35 * sg_app +      # approach most important at Augusta, especially dry
            0.30 * sg_ott +      # distance/positioning matters
            0.20 * sg_arg +      # short game around severe greens
            0.15 * sg_putt       # putting least predictive of future perf
        )
        # Scale: 1 SG ≈ 1.5 strokes over 4 rounds (conservative)
        course_fit_adj = -course_fit * 1.5
        course_fit_adj = np.clip(course_fit_adj, -4, 4)

    # Final expected score
    df["expected_score"] = base_expected + augusta_adj * 0.3 + course_fit_adj * 0.2

    # ─── Cut Probability ─────────────────────────────────────────────────
    # The logistic regression model from backtester is too aggressive for
    # mid-tier players. Replace with a calibrated sigmoid based on
    # historical Masters cut rates by odds tier.
    #
    # Historical Masters cut rates (top 50 + ties make cut, ~55% of field):
    #   +550 to +2000:   ~95% make cut
    #   +2000 to +4000:  ~85% make cut
    #   +4500 to +6000:  ~70% make cut
    #   +6600 to +10000: ~55-60% make cut
    #   +10000 to +15000: ~45-50% make cut
    #   +15000 to +25000: ~35-45% make cut
    #   +25000 to +50000: ~25-35% make cut
    #   +50000 to +100000: ~15-25% make cut
    #   +100000+:         ~5-15% make cut
    #
    # Fit a smooth sigmoid: P(cut) = 1 / (1 + exp(a * log(odds) + b))
    # Calibrated to the above empirical rates.
    log_odds = np.log(df["odds"].values)
    # Calibration: P(cut) drops from ~95% at odds=1000 to ~10% at odds=200000
    # sigmoid midpoint at ~odds=12000 (log=9.4), slope controls steepness
    a_cut = 1.2   # steepness
    b_cut = -11.2  # midpoint shift (log(12000) ≈ 9.4, so -9.4*1.2 ≈ -11.2)
    df["cut_prob_make"] = 1 / (1 + np.exp(a_cut * log_odds + b_cut))

    # Adjust with Augusta history — small nudge, not override
    if "augusta_cut_pct" in df.columns and "augusta_starts" in df.columns:
        augusta_cut = df["augusta_cut_pct"].values
        augusta_starts = df["augusta_starts"].values
        # Only adjust if meaningful sample (3+ starts)
        # Max 20% weight — history is a nudge, not the driver
        weight = np.where(augusta_starts >= 3,
                         np.minimum(augusta_starts, 10) / 50,  # max 20%
                         0.0)
        df["cut_prob_make"] = (1 - weight) * df["cut_prob_make"] + weight * augusta_cut

    # ─── Risk-Adjusted Score ─────────────────────────────────────────────
    # If golfer misses cut: R1+R2 score + cut penalty for R3+R4
    miss_cut_penalty_per_round = avg_cut_penalty  # ~5 strokes per missed round

    # Estimate R1+R2 score if missing cut: slightly above cut line
    historical_avg_cut_line = 3.5  # average Masters cut line
    # Worse golfers (higher odds) will have worse R1+R2 when missing
    # Scale: favorites miss at cut+1, longshots miss at cut+3
    odds_penalty = np.log(df["odds"].values / 1000 + 1) * 0.8
    r1r2_if_miss = historical_avg_cut_line + 1 + odds_penalty

    # Total 4-round score if miss cut:
    # R1+R2 actual + (worst_post_cut - cut_line) * 2 remaining rounds
    total_if_miss = r1r2_if_miss + miss_cut_penalty_per_round * 2

    df["risk_adjusted_score"] = (
        df["cut_prob_make"] * df["expected_score"] +
        (1 - df["cut_prob_make"]) * total_if_miss
    )

    # ─── Score Variance (for upside calculation) ─────────────────────────
    # Higher odds = higher variance
    base_std = 4.7
    odds_factor = np.log(df["odds"].values / 1000 + 1) * 0.5 + 0.8
    df["score_std"] = base_std * odds_factor

    # Upside score: optimistic scenario (lower is better)
    df["upside_score"] = df["expected_score"] - 1.5 * df["score_std"]

    # ─── Leverage / Game Theory ──────────────────────────────────────────
    # In a 22-person pool, you need to BEAT everyone, not just do well.
    # Picking the same golfers as everyone else = guaranteed mediocrity.
    # Leverage bonus must be scaled per tier (Tier A ownership is much higher).
    if "ownership_pct" in df.columns:
        # Per-tier leverage: bonus for being under-owned relative to tier peers
        df["leverage_bonus"] = 0.0
        for tier in ["A", "B", "C", "D"]:
            mask = df["tier"] == tier
            if mask.sum() == 0:
                continue
            tier_own = df.loc[mask, "ownership_pct"]
            tier_avg = tier_own.mean()
            # Raw leverage: how much less owned than average
            raw_leverage = (tier_avg - tier_own).clip(lower=0)
            # Scale per tier: Tier A leverage is worth more because those golfers
            # contribute more absolute strokes. Scale so max bonus ≈ 4 strokes.
            tier_max = raw_leverage.max()
            if tier_max > 0:
                df.loc[mask, "leverage_bonus"] = raw_leverage / tier_max * 4.0
    else:
        df["leverage_bonus"] = 0

    # ─── Composite Scores for Optimizer ──────────────────────────────────
    df["score_safe"] = df["risk_adjusted_score"]

    # Balanced: use risk-adjusted but with less severe cut penalty
    # This prevents the optimizer from picking 0% cut longshots
    mild_penalty = miss_cut_penalty_per_round * 1.5  # less punitive
    mild_total_if_miss = r1r2_if_miss + mild_penalty * 2
    df["score_balanced"] = (
        df["cut_prob_make"] * df["expected_score"] +
        (1 - df["cut_prob_make"]) * mild_total_if_miss
    )

    # Contrarian: risk-adjusted minus leverage bonus
    df["score_contrarian"] = df["risk_adjusted_score"] - df["leverage_bonus"]

    return df


def print_tier_rankings(df: pd.DataFrame):
    """Print ranked golfers per tier with key metrics."""
    for tier in ["A", "B", "C", "D"]:
        tier_df = df[df["tier"] == tier].sort_values("risk_adjusted_score")
        print(f"\n{'='*80}")
        print(f"TIER {tier} RANKINGS (by risk-adjusted score)")
        print(f"{'='*80}")
        cols = ["golfer", "odds", "expected_score", "cut_prob_make",
                "risk_adjusted_score", "ownership_pct", "leverage_bonus",
                "augusta_sg_per_round"]
        display_df = tier_df[cols].copy()
        display_df.columns = ["Golfer", "Odds", "E[S]", "P[Cut]",
                              "Risk-Adj", "Own%", "Leverage", "Augusta SG"]
        display_df["E[S]"] = display_df["E[S]"].round(1)
        display_df["P[Cut]"] = display_df["P[Cut]"].round(2)
        display_df["Risk-Adj"] = display_df["Risk-Adj"].round(1)
        display_df["Own%"] = (display_df["Own%"] * 100).round(0).astype(int)
        display_df["Leverage"] = display_df["Leverage"].round(2)
        display_df["Augusta SG"] = display_df["Augusta SG"].round(2)
        print(display_df.to_string(index=False))


def run_model() -> pd.DataFrame:
    """Full model pipeline: load data, score, and return results."""
    params = load_model_params()
    df = load_golfer_data()
    scored = score_golfers(df, params)
    return scored


if __name__ == "__main__":
    scored = run_model()
    print_tier_rankings(scored)

    print("\n\n" + "=" * 80)
    print("TOP 20 OVERALL (by risk-adjusted score)")
    print("=" * 80)
    top = scored.nsmallest(20, "risk_adjusted_score")
    cols = ["golfer", "tier", "odds", "expected_score", "cut_prob_make",
            "risk_adjusted_score", "ownership_pct"]
    display = top[cols].copy()
    display.columns = ["Golfer", "Tier", "Odds", "E[S]", "P[Cut]", "Risk-Adj", "Own%"]
    display["E[S]"] = display["E[S]"].round(1)
    display["P[Cut]"] = display["P[Cut]"].round(2)
    display["Risk-Adj"] = display["Risk-Adj"].round(1)
    display["Own%"] = (display["Own%"] * 100).round(0).astype(int)
    print(display.to_string(index=False))
