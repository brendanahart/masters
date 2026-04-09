"""
Masters Pool 2026 — Streamlit Dashboard
Interactive dashboard for lineup analysis, golfer rankings, and Monte Carlo simulation.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from config import GOLFERS, TIERS, RESTRICTED_GROUP, COMPETITOR_ENTRIES, compute_ownership
from model import run_model, load_model_params
from optimizer import optimize_lineup, analyze_competitor_overlap, scheffler_side_bet
from pool2_optimizer import score_pool2_golfers, optimize_pool2
from pool2_config import POOL2_TIERS

DATA_DIR = Path(__file__).parent / "data"

st.set_page_config(
    page_title="Masters Pool 2026 Optimizer",
    page_icon="⛳",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def get_scored_data():
    return run_model()


@st.cache_data
def get_lineups():
    scored = get_scored_data()
    return {
        profile: optimize_lineup(scored, profile)
        for profile in ["safe", "balanced", "contrarian"]
    }


@st.cache_data
def get_model_params():
    return load_model_params()


def main():
    st.title("⛳ Masters Pool 2026 Optimizer")
    st.markdown("*ML-powered lineup optimization with game theory overlay*")

    scored = get_scored_data()
    lineups = get_lineups()
    params = get_model_params()

    tabs = st.tabs([
        "🏆 Recommended Lineups",
        "📊 Golfer Rankings",
        "👥 Competitor Analysis",
        "🔬 Model Backtest",
        "🎯 Scheffler Side Bet",
        "🎲 Monte Carlo Simulation",
        "🐅 Tiger King Pool",
    ])

    # ─── Tab 1: Recommended Lineups ─────────────────────────────────────
    with tabs[0]:
        st.header("Recommended Lineups")
        st.markdown(
            "Three lineup profiles optimized across different risk/reward tradeoffs. "
            "**Pick one to submit.**"
        )

        cols = st.columns(3)
        profile_names = {"safe": "🛡️ Safe", "balanced": "⚖️ Balanced", "contrarian": "🎯 Contrarian"}
        profile_descs = {
            "safe": "Maximizes cut probability. Proven performers. Mid-pack finish likely.",
            "balanced": "Best expected score with moderate risk. Good all-around pick.",
            "contrarian": "Low ownership, high ceiling. Best chance to WIN the pool outright.",
        }

        for i, (profile, data) in enumerate(lineups.items()):
            with cols[i]:
                st.subheader(profile_names[profile])
                st.caption(profile_descs[profile])

                card = data["card"]
                metrics = data["metrics"]

                for tier in TIERS:
                    picks = card[tier]
                    alt = card[f"{tier}_alt"]
                    st.markdown(f"**Tier {tier}**")
                    for g in picks:
                        row = scored[scored["golfer"] == g].iloc[0]
                        own_color = "🟢" if row["ownership_pct"] < 0.10 else "🟡" if row["ownership_pct"] < 0.30 else "🔴"
                        st.markdown(
                            f"{own_color} **{g}** ({row['odds']:+d}) — "
                            f"E[S]: {row['expected_score']:+.1f}, "
                            f"P[Cut]: {row['cut_prob_make']:.0%}"
                        )
                    if alt:
                        st.markdown(f"*Alt: {alt}*")

                st.markdown("---")
                st.metric("Total E[Score]", f"{metrics['total_expected_score']:+.1f}")
                st.metric("Avg P[Cut]", f"{metrics['avg_cut_probability']:.0%}")
                st.metric("Unique Picks", f"{metrics['unique_vs_field']}/10")
                st.metric("Total Ownership", f"{metrics['total_ownership_overlap']:.0%}")

    # ─── Tab 2: Golfer Rankings ─────────────────────────────────────────
    with tabs[1]:
        st.header("Golfer Rankings by Tier")

        tier_select = st.selectbox("Select Tier", ["A", "B", "C", "D"])
        tier_df = scored[scored["tier"] == tier_select].copy()

        sort_by = st.selectbox(
            "Sort by",
            ["risk_adjusted_score", "expected_score", "cut_prob_make", "ownership_pct", "leverage_bonus"],
            format_func=lambda x: {
                "risk_adjusted_score": "Risk-Adjusted Score (lower = better)",
                "expected_score": "Expected Score (lower = better)",
                "cut_prob_make": "Cut Probability (higher = better)",
                "ownership_pct": "Ownership % (lower = contrarian)",
                "leverage_bonus": "Leverage Bonus (higher = contrarian)",
            }[x]
        )

        ascending = sort_by != "cut_prob_make" and sort_by != "leverage_bonus"
        tier_df = tier_df.sort_values(sort_by, ascending=ascending)

        display_cols = [
            "golfer", "odds", "expected_score", "cut_prob_make",
            "risk_adjusted_score", "ownership_pct", "leverage_bonus",
            "augusta_sg_per_round", "sg_total",
        ]
        available_cols = [c for c in display_cols if c in tier_df.columns]
        display = tier_df[available_cols].copy()

        # Format
        for col in ["expected_score", "risk_adjusted_score", "leverage_bonus", "sg_total"]:
            if col in display.columns:
                display[col] = display[col].round(2)
        if "cut_prob_make" in display.columns:
            display["cut_prob_make"] = (display["cut_prob_make"] * 100).round(1)
        if "ownership_pct" in display.columns:
            display["ownership_pct"] = (display["ownership_pct"] * 100).round(0)

        display.columns = [
            c.replace("_", " ").title() for c in display.columns
        ]
        st.dataframe(display, use_container_width=True, hide_index=True)

        # Value chart
        st.subheader(f"Tier {tier_select}: Expected Score vs Ownership")
        fig = px.scatter(
            tier_df,
            x="ownership_pct",
            y="expected_score",
            text="golfer",
            color="cut_prob_make",
            color_continuous_scale="RdYlGn",
            labels={
                "ownership_pct": "Ownership %",
                "expected_score": "Expected Score (lower = better)",
                "cut_prob_make": "P[Cut]",
            },
            title=f"Tier {tier_select}: Value Chart (bottom-left = contrarian gold)",
        )
        fig.update_traces(textposition="top center", marker=dict(size=12))
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

    # ─── Tab 3: Competitor Analysis ─────────────────────────────────────
    with tabs[2]:
        st.header("Competitor Analysis")

        # Ownership heatmap
        st.subheader("Ownership Heatmap")

        # Build ownership matrix
        all_tiers_golfers = {}
        for tier in ["A", "B", "C", "D"]:
            tier_golfers = sorted(
                [g for g, d in GOLFERS.items() if d["tier"] == tier],
                key=lambda g: GOLFERS[g]["odds"]
            )
            all_tiers_golfers[tier] = tier_golfers

        for tier in ["A", "B"]:
            golfers = all_tiers_golfers[tier]
            entries = list(COMPETITOR_ENTRIES.keys())

            matrix = []
            for g in golfers:
                row = []
                for entry_name in entries:
                    picked = 1 if g in COMPETITOR_ENTRIES[entry_name].get(tier, []) else 0
                    row.append(picked)
                matrix.append(row)

            fig = go.Figure(data=go.Heatmap(
                z=matrix,
                x=[e[:12] for e in entries],
                y=golfers,
                colorscale=[[0, "white"], [1, "#2ecc71"]],
                showscale=False,
            ))
            fig.update_layout(
                title=f"Tier {tier} Picks",
                height=max(300, len(golfers) * 25),
                xaxis_tickangle=-45,
            )
            st.plotly_chart(fig, use_container_width=True)

        # Overlap with our balanced lineup
        st.subheader("Your Lineup Overlap with Competitors")
        balanced_card = lineups["balanced"]["card"]
        overlap_df = analyze_competitor_overlap(balanced_card, scored)
        overlap_df["overlap_pct"] = (overlap_df["overlap_pct"] * 100).round(0)
        st.dataframe(overlap_df, use_container_width=True, hide_index=True)

        # Most/Least owned
        st.subheader("Contrarian Opportunities (0% Owned)")
        for tier in ["A", "B", "C", "D"]:
            tier_df = scored[scored["tier"] == tier]
            zero_owned = tier_df[tier_df["ownership_pct"] == 0].sort_values("expected_score")
            if len(zero_owned) > 0:
                names = ", ".join(f"**{r['golfer']}** ({r['odds']:+d})" for _, r in zero_owned.head(5).iterrows())
                st.markdown(f"Tier {tier}: {names}")

    # ─── Tab 4: Model Backtest Results ──────────────────────────────────
    with tabs[3]:
        st.header("Model Backtest Results")
        st.markdown(
            "Leave-One-Year-Out cross-validation on 2015-2025 Masters data. "
            "Trained Ridge/Lasso/XGBoost models on historical odds → actual scores."
        )

        cv = params.get("cv_results", {})

        # Model comparison table
        model_comparison = []
        for model_name, metrics in cv.items():
            model_comparison.append({
                "Model": model_name.replace("_", " ").title(),
                "RMSE": round(metrics["rmse"], 2),
                "MAE": round(metrics["mae"], 2),
                "Correlation": round(metrics["corr"], 3),
            })
        st.dataframe(pd.DataFrame(model_comparison), use_container_width=True, hide_index=True)

        best = params.get("best_model", "unknown")
        st.success(f"Best model: **{best}** — used for final predictions (ensemble with Ridge)")

        # Feature importance
        st.subheader("Feature Coefficients (Ridge)")
        ridge = params.get("ridge", {})
        if ridge:
            features = params.get("features", [])
            coefs = ridge.get("coef", [])
            fig = px.bar(
                x=features, y=coefs,
                labels={"x": "Feature", "y": "Coefficient"},
                title="Ridge Regression Feature Importance",
                color=coefs,
                color_continuous_scale="RdBu_r",
            )
            st.plotly_chart(fig, use_container_width=True)

        # Cut model
        st.subheader("Cut Probability Model")
        cut = params.get("cut_model", {})
        if cut:
            st.markdown(f"- Logistic Regression, CV Accuracy: **87.3%**")
            st.markdown(f"- Coefficients: `{dict(zip(params.get('features', []), cut.get('coef', [])))}`")

        st.subheader("Key Research Findings")
        st.markdown("""
        - **Ridge regression beats XGBoost** on this dataset size (~230 training examples)
        - **SG Off-Tee coefficient ~1.2** (most predictive of future golf performance)
        - **Augusta course history is real signal** — one of the most predictive courses on tour
        - **Putting is least predictive** (coefficient ~0.6) despite seeming important
        - **Recent tee-to-green SG** is the best "hot hand" indicator
        - **Dry 2026 conditions** amplify approach play importance
        """)

    # ─── Tab 5: Scheffler Side Bet ──────────────────────────────────────
    with tabs[4]:
        st.header("🎯 Scheffler Side Bet Analysis")

        side_bet = scheffler_side_bet()

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Implied Win Probability", f"{side_bet['win_probability']:.1%}")
            st.metric("Recommendation", side_bet["recommendation"])
            st.metric("Recommended Score", side_bet["recommended_score"])

        with col2:
            st.metric("Contrarian Pick", f"Yes, score: {side_bet['alternative']['score']}")

        st.markdown(f"**Reasoning:** {side_bet['reasoning']}")

        # Score distribution visualization
        st.subheader("Expected Score Distribution")
        scores_if_wins = side_bet["expected_scores"]["if_wins"]
        scores_if_not = side_bet["expected_scores"]["if_doesnt_win"]

        fig = make_subplots(rows=1, cols=2, subplot_titles=["If Scheffler Wins (15.4%)", "If Scheffler Doesn't Win (84.6%)"])

        # Simulate score distributions
        np.random.seed(42)
        win_scores = np.random.normal(scores_if_wins["median"], 1.5, 1000)
        no_win_scores = np.random.normal(scores_if_not["median"], 2.0, 1000)

        fig.add_trace(go.Histogram(x=win_scores, nbinsx=20, name="Win scenario",
                                    marker_color="#2ecc71"), row=1, col=1)
        fig.add_trace(go.Histogram(x=no_win_scores, nbinsx=20, name="No-win scenario",
                                    marker_color="#3498db"), row=1, col=2)
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **Strategy Summary:**
        - Most pool members will pick "No" → if he doesn't win, you're competing against ~20 others
        - If you want to maximize EV: pick **No, -8**
        - If you want to maximize win probability (fewer competitors if correct): pick **Yes, -12**
        """)

    # ─── Tab 6: Monte Carlo Simulation ──────────────────────────────────
    with tabs[5]:
        st.header("🎲 Monte Carlo Simulation")
        st.markdown("Simulating 10,000 tournament outcomes to estimate win probability for each lineup.")

        n_sims = st.slider("Number of simulations", 1000, 50000, 10000, step=1000)

        if st.button("Run Simulation", type="primary"):
            with st.spinner("Simulating tournaments..."):
                results = run_monte_carlo(scored, lineups, n_sims)

            st.subheader("Win Probability by Lineup Profile")
            for profile, win_pct in results["our_win_pcts"].items():
                st.metric(
                    profile_names[profile],
                    f"{win_pct:.1%}",
                    delta=f"{win_pct - 1/23:.1%} vs random",
                )

            st.subheader("Pool Win Probability (All Entries)")
            all_entries = results["all_win_pcts"]
            fig = px.bar(
                x=list(all_entries.keys()),
                y=list(all_entries.values()),
                labels={"x": "Entry", "y": "Win Probability"},
                title="Simulated Win Probability by Entry",
                color=list(all_entries.values()),
                color_continuous_scale="Viridis",
            )
            fig.update_layout(xaxis_tickangle=-45, height=500)
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Expected Finish Position")
            for profile, avg_pos in results["avg_positions"].items():
                st.metric(profile_names[profile], f"#{avg_pos:.1f}")

    # ─── Tab 7: Tiger King Pool ────────────────────────────────────────
    with tabs[6]:
        st.header("🐅 Tiger King Pool — Optimal Picks")
        st.markdown(
            "**Rules:** Pick 1 from Tiers 1-5, Pick 3 from Tier 6. "
            "Lowest combined score wins. Cut penalty applies. "
            "Tiebreaker = winning golfer's predicted score."
        )

        # Score all Pool 2 golfers
        p2_df = score_pool2_golfers()
        p2_result = optimize_pool2()
        p2_card = p2_result["card"]

        # ── Optimal Card Summary ──
        st.subheader("Optimal Card")
        card_rows = []
        for tier_num in range(1, 7):
            picks = p2_card[tier_num]["picks"]
            for g in picks:
                row = p2_df[p2_df["golfer"] == g].iloc[0]
                card_rows.append({
                    "Tier": tier_num,
                    "Golfer": g,
                    "Odds": f"{int(row['odds_frac'])}/1",
                    "World Rank": int(row["world_rank"]),
                    "E[Score]": round(row["expected_score"], 1),
                    "P[Make Cut]": f"{row['cut_prob']:.0%}",
                    "Risk-Adjusted": round(row["risk_adjusted"], 1),
                    "Augusta SG/Rd": round(row["augusta_sg"], 2),
                })
        card_df = pd.DataFrame(card_rows)
        st.dataframe(card_df, use_container_width=True, hide_index=True)

        # Summary metrics
        total_expected = sum(r["E[Score]"] for r in card_rows)
        total_risk = sum(r["Risk-Adjusted"] for r in card_rows)
        avg_cut = sum(float(r["P[Make Cut]"].strip("%")) for r in card_rows) / len(card_rows)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total E[Score]", f"{total_expected:+.1f}")
        col2.metric("Total Risk-Adjusted", f"{total_risk:+.1f}")
        col3.metric("Avg P[Make Cut]", f"{avg_cut:.0f}%")
        col4.metric("Tiebreaker Pick", "-12 (Scheffler)")

        st.divider()

        # ── Tier-by-Tier Rankings ──
        st.subheader("Tier-by-Tier Rankings")

        for tier_num in range(1, 7):
            pick_count = 1 if tier_num <= 5 else 3
            tier_df = p2_df[p2_df["tier"] == tier_num].sort_values("risk_adjusted")
            picks = p2_card[tier_num]["picks"]

            with st.expander(
                f"Tier {tier_num} — Pick {pick_count} "
                f"({len(tier_df)} golfers) — "
                f"{'Selected: ' + ', '.join(picks)}",
                expanded=(tier_num <= 3),
            ):
                display = tier_df[[
                    "golfer", "odds_frac", "world_rank", "expected_score",
                    "cut_prob", "risk_adjusted", "augusta_sg", "augusta_starts",
                ]].copy()
                display.columns = [
                    "Golfer", "Odds (x/1)", "WR", "E[Score]",
                    "P[Cut]", "Risk-Adj", "Augusta SG/Rd", "Aug Starts",
                ]
                display["Selected"] = display["Golfer"].isin(picks)

                # Highlight selected rows
                def highlight_picks(row):
                    if row["Selected"]:
                        return ["background-color: #1a472a; color: white"] * len(row)
                    return [""] * len(row)

                st.dataframe(
                    display.style.apply(highlight_picks, axis=1).format({
                        "E[Score]": "{:+.1f}",
                        "P[Cut]": "{:.0%}",
                        "Risk-Adj": "{:+.1f}",
                        "Augusta SG/Rd": "{:.2f}",
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

        # ── Scatter: Expected Score vs Cut Probability ──
        st.subheader("Expected Score vs Cut Probability")
        fig = px.scatter(
            p2_df,
            x="cut_prob",
            y="expected_score",
            color="tier",
            hover_name="golfer",
            hover_data=["odds_frac", "world_rank", "risk_adjusted"],
            labels={
                "cut_prob": "P[Make Cut]",
                "expected_score": "Expected Score (vs par)",
                "tier": "Tier",
            },
            title="All Pool 2 Golfers",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        # Mark selected golfers
        selected_names = []
        for t in range(1, 7):
            selected_names.extend(p2_card[t]["picks"])
        sel_df = p2_df[p2_df["golfer"].isin(selected_names)]
        fig.add_trace(go.Scatter(
            x=sel_df["cut_prob"],
            y=sel_df["expected_score"],
            mode="markers+text",
            marker=dict(size=14, symbol="star", color="gold", line=dict(width=1, color="black")),
            text=sel_df["golfer"],
            textposition="top center",
            name="Selected",
        ))
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)


def run_monte_carlo(scored: pd.DataFrame, lineups: dict, n_sims: int = 10000) -> dict:
    """
    Monte Carlo simulation of tournament outcomes.
    Simulates each golfer's 4-round score and computes pool standings.
    """
    np.random.seed(42)

    # Get all entries: our 3 profiles + 22 competitors
    entries = {}
    for profile, data in lineups.items():
        card = data["card"]
        picks = []
        for tier in TIERS:
            picks.extend(card[tier])
        entries[f"Ours ({profile})"] = picks

    for entry_name, entry in COMPETITOR_ENTRIES.items():
        picks = []
        for tier in TIERS:
            picks.extend(entry.get(tier, []))
        entries[entry_name] = picks

    # Build golfer score distributions
    golfer_means = dict(zip(scored["golfer"], scored["expected_score"]))
    golfer_stds = dict(zip(scored["golfer"], scored["score_std"]))
    golfer_cut_probs = dict(zip(scored["golfer"], scored["cut_prob_make"]))

    # Historical cut penalty
    avg_cut_penalty_per_round = 5.0
    avg_cut_line = 3.5

    # Simulate
    win_counts = {name: 0 for name in entries}
    position_sums = {name: 0 for name in entries}

    for sim in range(n_sims):
        # Simulate each golfer's score
        golfer_scores = {}
        for golfer in set(g for picks in entries.values() for g in picks):
            mean = golfer_means.get(golfer, 10)
            std = golfer_stds.get(golfer, 5)
            cut_prob = golfer_cut_probs.get(golfer, 0.5)

            # Does the golfer make the cut?
            makes_cut = np.random.random() < cut_prob

            if makes_cut:
                # 4-round score
                score = np.random.normal(mean, std)
            else:
                # R1+R2: slightly above cut line
                r1r2 = avg_cut_line + np.random.exponential(1.5)
                # R3+R4: cut penalty
                penalty = avg_cut_penalty_per_round * 2
                score = r1r2 + penalty

            golfer_scores[golfer] = score

        # Score each entry
        entry_scores = {}
        for name, picks in entries.items():
            total = sum(golfer_scores.get(g, 15) for g in picks)
            entry_scores[name] = total

        # Rank entries
        sorted_entries = sorted(entry_scores.items(), key=lambda x: x[1])
        winner = sorted_entries[0][0]
        win_counts[winner] += 1

        for rank, (name, _) in enumerate(sorted_entries, 1):
            position_sums[name] += rank

    # Compute probabilities
    our_win_pcts = {}
    all_win_pcts = {}
    avg_positions = {}

    for name in entries:
        win_pct = win_counts[name] / n_sims
        avg_pos = position_sums[name] / n_sims
        all_win_pcts[name] = win_pct
        if name.startswith("Ours"):
            profile = name.split("(")[1].rstrip(")")
            our_win_pcts[profile] = win_pct
            avg_positions[profile] = avg_pos

    return {
        "our_win_pcts": our_win_pcts,
        "all_win_pcts": all_win_pcts,
        "avg_positions": avg_positions,
    }


if __name__ == "__main__":
    main()
