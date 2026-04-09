"""
Masters Pool 2026 — Lineup Optimizer
Finds optimal 10-golfer lineups across 3 risk profiles.
"""

import itertools
from typing import List, Tuple

import numpy as np
import pandas as pd

from config import GOLFERS, TIERS, RESTRICTED_GROUP, validate_card, compute_ownership
from model import run_model


def get_tier_df(scored: pd.DataFrame, tier: str) -> pd.DataFrame:
    """Get scored golfers for a specific tier."""
    return scored[scored["tier"] == tier].copy()


def generate_tier_combos(
    tier_df: pd.DataFrame,
    n_pick: int,
    tier: str,
    score_col: str,
) -> List[Tuple]:
    """
    Generate all valid combinations for a tier, scored by the given column.
    Returns list of (total_score, golfer_names, details).
    """
    golfers = tier_df["golfer"].tolist()
    scores = dict(zip(tier_df["golfer"], tier_df[score_col]))
    all_scores = {row["golfer"]: row for _, row in tier_df.iterrows()}

    combos = []
    for combo in itertools.combinations(golfers, n_pick):
        # Check restricted group constraint for Tier A
        if tier == "A":
            restricted_count = sum(1 for g in combo if g in RESTRICTED_GROUP)
            if restricted_count > 1:
                continue

        total = sum(scores[g] for g in combo)
        combos.append((total, combo))

    # Sort by total score (lower is better)
    combos.sort(key=lambda x: x[0])
    return combos


def select_alternate(
    tier_df: pd.DataFrame,
    main_picks: tuple,
    score_col: str = "risk_adjusted_score",
) -> str:
    """Select the best alternate not in the main picks."""
    available = tier_df[~tier_df["golfer"].isin(main_picks)]
    if len(available) == 0:
        return None
    return available.sort_values(score_col).iloc[0]["golfer"]


def optimize_lineup(scored: pd.DataFrame, profile: str = "balanced") -> dict:
    """
    Find the optimal lineup for a given risk profile.

    Profiles:
    - "safe": minimize sum of risk-adjusted scores (maximizes cut probability)
    - "balanced": minimize expected score weighted by cut probability
    - "contrarian": minimize expected score minus leverage bonus
    """
    score_cols = {
        "safe": "risk_adjusted_score",
        "balanced": "score_balanced",
        "contrarian": "score_contrarian",
    }
    score_col = score_cols[profile]

    # Generate top combos per tier
    TOP_K = 50  # top K combos per tier

    tier_combos = {}
    for tier, rules in TIERS.items():
        tier_df = get_tier_df(scored, tier)
        combos = generate_tier_combos(tier_df, rules["pick"], tier, score_col)
        tier_combos[tier] = combos[:TOP_K]

    # Cross-tier optimization: find best overall lineup
    # 50^4 = 6.25M combinations — enumerate with numpy
    best_total = float("inf")
    best_lineup = None

    # Pre-compute tier scores as arrays for vectorized comparison
    a_scores = np.array([c[0] for c in tier_combos["A"]])
    b_scores = np.array([c[0] for c in tier_combos["B"]])
    c_scores = np.array([c[0] for c in tier_combos["C"]])
    d_scores = np.array([c[0] for c in tier_combos["D"]])

    # Enumerate all cross-tier combinations
    for ai, (a_score, a_golfers) in enumerate(tier_combos["A"]):
        for bi, (b_score, b_golfers) in enumerate(tier_combos["B"]):
            ab_total = a_score + b_score
            if ab_total >= best_total:
                continue  # prune
            for ci, (c_score, c_golfers) in enumerate(tier_combos["C"]):
                abc_total = ab_total + c_score
                if abc_total >= best_total:
                    continue  # prune
                for di, (d_score, d_golfers) in enumerate(tier_combos["D"]):
                    total = abc_total + d_score
                    if total < best_total:
                        best_total = total
                        best_lineup = {
                            "A": a_golfers,
                            "B": b_golfers,
                            "C": c_golfers,
                            "D": d_golfers,
                        }

    # Select alternates
    card = {}
    for tier in TIERS:
        tier_df = get_tier_df(scored, tier)
        card[tier] = list(best_lineup[tier])
        card[f"{tier}_alt"] = select_alternate(tier_df, best_lineup[tier], score_col)

    # Validate
    violations = validate_card(card)
    if violations:
        print(f"  WARNING: Card violations for {profile}: {violations}")

    # Compute card metrics
    all_picks = []
    for tier in TIERS:
        all_picks.extend(card[tier])

    picks_df = scored[scored["golfer"].isin(all_picks)]
    metrics = {
        "profile": profile,
        "total_expected_score": picks_df["expected_score"].sum(),
        "total_risk_adjusted": picks_df["risk_adjusted_score"].sum(),
        "avg_cut_probability": picks_df["cut_prob_make"].mean(),
        "total_ownership_overlap": picks_df["ownership_pct"].sum(),
        "avg_leverage_bonus": picks_df["leverage_bonus"].mean(),
        "unique_vs_field": sum(1 for g in all_picks if
                               scored.loc[scored["golfer"] == g, "ownership_pct"].values[0] < 0.10),
    }

    return {"card": card, "metrics": metrics}


def analyze_competitor_overlap(card: dict, scored: pd.DataFrame) -> pd.DataFrame:
    """Analyze overlap between our card and each competitor's card."""
    from config import COMPETITOR_ENTRIES

    our_picks = set()
    for tier in TIERS:
        our_picks.update(card[tier])

    rows = []
    for entry_name, entry in COMPETITOR_ENTRIES.items():
        their_picks = set()
        for tier in TIERS:
            their_picks.update(entry.get(tier, []))

        overlap = our_picks & their_picks
        rows.append({
            "competitor": entry_name,
            "overlap_count": len(overlap),
            "overlap_golfers": ", ".join(sorted(overlap)),
            "overlap_pct": len(overlap) / len(our_picks),
        })

    return pd.DataFrame(rows).sort_values("overlap_count", ascending=False)


def scheffler_side_bet() -> dict:
    """
    Analyze Scheffler side bet: Win Y/N + expected score.

    Based on:
    - Implied win probability: ~15.4% (from +550 odds)
    - Historical Masters scores for favorites
    - 2026 dry conditions favoring his game
    """
    win_prob = 100 / (550 + 100)  # 15.4%

    # Historical Scheffler Masters scores:
    # 2024: -11 (won), 2023: -7 (T5), 2022: -10 (won), 2021: -1 (T18)
    # Average: -7.25
    # His Augusta SG/round: 2.965 → ~12 strokes over 4 rounds vs field
    # Expected score: around -11 to -13 in dry/fast conditions

    # Distribution of expected scores
    expected_if_plays_well = -13  # top scenario (dry conditions suit him)
    expected_average = -10  # typical Scheffler at Augusta
    expected_if_struggles = -5  # floor (still makes cut)

    # For the side bet: must be correct on Win Y/N first
    # Since he doesn't win 84.6% of the time, picking "No" is safer
    # But if you pick "No" and he wins, you're eliminated
    # If you pick "Yes" and he doesn't win, you're eliminated

    # EV analysis:
    # Pick "No": 84.6% chance of being eligible. Need closest score.
    #   His non-winning score: typically -5 to -10 (avg ~-7)
    # Pick "Yes": 15.4% chance of being eligible. Need closest score.
    #   His winning score: typically -10 to -15 (avg ~-12)

    # Strategy: In a ~25 person pool, ~4 will pick Yes, ~21 No
    # Picking Yes: 15.4% eligible, competing against ~3 others = 15.4% * 25% = 3.85% win
    # Picking No: 84.6% eligible, competing against ~20 others = 84.6% * 5% = 4.23% win
    # Slightly better to pick No, but very close

    # Optimal scores:
    optimal_if_yes = -12  # median winning score at Augusta for top player
    optimal_if_no = -8   # median non-winning score for a top-5 finish

    return {
        "win_probability": win_prob,
        "recommendation": "No (he doesn't win)",
        "recommended_score": -8,
        "reasoning": (
            f"Scheffler's implied win prob is {win_prob:.1%}. "
            "Picking 'No' gives you 84.6% chance of being eligible. "
            "In a 25-person pool, most will pick 'No', so you're competing "
            "against ~20 others. His typical non-winning Masters score is -7 to -9. "
            "Pick -8 as the median. If contrarian: pick 'Yes' with -12."
        ),
        "alternative": {"pick": "Yes", "score": -12},
        "expected_scores": {
            "if_wins": {"low": -15, "median": -12, "high": -10},
            "if_doesnt_win": {"low": -10, "median": -7, "high": -3},
        },
    }


def run_optimizer():
    """Run full optimization pipeline."""
    print("=" * 80)
    print("MASTERS POOL 2026 — LINEUP OPTIMIZER")
    print("=" * 80)

    # Score all golfers
    print("\nScoring golfers...")
    scored = run_model()

    # Generate 3 lineup profiles
    profiles = ["safe", "balanced", "contrarian"]
    lineups = {}

    for profile in profiles:
        print(f"\nOptimizing {profile} lineup...")
        result = optimize_lineup(scored, profile)
        lineups[profile] = result

        card = result["card"]
        metrics = result["metrics"]

        print(f"\n{'─'*60}")
        print(f"  {profile.upper()} LINEUP")
        print(f"{'─'*60}")

        for tier in TIERS:
            picks = card[tier]
            alt = card[f"{tier}_alt"]
            tier_details = []
            for g in picks:
                row = scored[scored["golfer"] == g].iloc[0]
                tier_details.append(
                    f"    {g:25s} ({row['odds']:+d})  E[S]={row['expected_score']:+.1f}  "
                    f"P[Cut]={row['cut_prob_make']:.0%}  Own={row['ownership_pct']:.0%}"
                )
            print(f"\n  Tier {tier}:")
            for d in tier_details:
                print(d)
            if alt:
                alt_row = scored[scored["golfer"] == alt].iloc[0]
                print(f"    ALT: {alt:20s} ({alt_row['odds']:+d})")

        print(f"\n  Metrics:")
        print(f"    Total E[Score]:      {metrics['total_expected_score']:+.1f}")
        print(f"    Total Risk-Adjusted: {metrics['total_risk_adjusted']:+.1f}")
        print(f"    Avg P[Make Cut]:     {metrics['avg_cut_probability']:.0%}")
        print(f"    Total Ownership:     {metrics['total_ownership_overlap']:.0%}")
        print(f"    Unique Picks (<10%): {metrics['unique_vs_field']}/10")

    # Competitor overlap analysis
    print(f"\n{'='*80}")
    print("COMPETITOR OVERLAP ANALYSIS (Balanced Lineup)")
    print(f"{'='*80}")
    overlap = analyze_competitor_overlap(lineups["balanced"]["card"], scored)
    print(overlap.to_string(index=False))

    # Scheffler side bet
    print(f"\n{'='*80}")
    print("SCHEFFLER SIDE BET ANALYSIS")
    print(f"{'='*80}")
    side_bet = scheffler_side_bet()
    print(f"  Win Probability: {side_bet['win_probability']:.1%}")
    print(f"  Recommendation: {side_bet['recommendation']}")
    print(f"  Recommended Score: {side_bet['recommended_score']}")
    print(f"  Reasoning: {side_bet['reasoning']}")
    print(f"  Contrarian Alt: Pick '{side_bet['alternative']['pick']}' with score {side_bet['alternative']['score']}")

    return lineups, scored, side_bet


if __name__ == "__main__":
    lineups, scored, side_bet = run_optimizer()
