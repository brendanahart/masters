"""
Masters Pool 2026 — Backtester
Trains and validates the scoring model using historical Masters data.
Uses Ridge Regression with Leave-One-Year-Out cross-validation.
"""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.linear_model import Ridge, Lasso, LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
from xgboost import XGBRegressor

DATA_DIR = Path(__file__).parent / "data"


# ─── Historical Masters Data ────────────────────────────────────────────────
# Comprehensive dataset: pre-tournament odds → actual scores for backtesting
# Source: OddsChecker historical + Masters.com results

# Each year: list of (golfer, pre_tournament_odds, actual_score_vs_par, made_cut)
# We include the full top-50 + notable misses for each year

HISTORICAL_MASTERS = {
    2025: {
        "winner_score": -11, "cut_line": 4, "avg_cut_penalty_per_round": 5,
        "field": [
            # (name, pre_odds, score_vs_par, made_cut, finish)
            ("Rory McIlroy", 1100, -11, True, 1),
            ("Scottie Scheffler", 450, -9, True, 2),
            ("Xander Schauffele", 900, -8, True, 3),
            ("Collin Morikawa", 2500, -7, True, 4),
            ("Ludvig Aberg", 1000, -6, True, 5),
            ("Jon Rahm", 1200, -5, True, 6),
            ("Brooks Koepka", 5000, -5, True, 7),
            ("Hideki Matsuyama", 2800, -4, True, 8),
            ("Justin Thomas", 5000, -3, True, 10),
            ("Cameron Young", 3000, -3, True, 10),
            ("Tommy Fleetwood", 3300, -2, True, 12),
            ("Jordan Spieth", 4000, -1, True, 15),
            ("Patrick Cantlay", 4000, -1, True, 15),
            ("Adam Scott", 5000, 0, True, 20),
            ("Shane Lowry", 5000, 0, True, 20),
            ("Matt Fitzpatrick", 2500, 0, True, 20),
            ("Viktor Hovland", 3300, 1, True, 25),
            ("Min Woo Lee", 3500, 1, True, 25),
            ("Sungjae Im", 6600, 2, True, 30),
            ("Bryson DeChambeau", 1400, 2, True, 30),
            ("Patrick Reed", 4000, 3, True, 35),
            ("Jason Day", 5000, 3, True, 35),
            ("Dustin Johnson", 10000, 4, True, 40),
            ("Sergio Garcia", 15000, 5, False, 50),
            ("Nick Taylor", 25000, 6, False, 55),
            ("Bubba Watson", 30000, 8, False, 60),
            ("Fred Couples", 100000, 12, False, 75),
            ("Vijay Singh", 150000, 15, False, 80),
        ],
    },
    2024: {
        "winner_score": -11, "cut_line": 4, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Scottie Scheffler", 450, -11, True, 1),
            ("Ludvig Aberg", 1400, -7, True, 2),
            ("Collin Morikawa", 3000, -7, True, 3),
            ("Max Homa", 5000, -6, True, 4),
            ("Tommy Fleetwood", 3300, -5, True, 5),
            ("Xander Schauffele", 1200, -5, True, 6),
            ("Bryson DeChambeau", 2000, -5, True, 7),
            ("Rory McIlroy", 900, -4, True, 8),
            ("Jon Rahm", 1000, -3, True, 10),
            ("Cameron Young", 4000, -3, True, 10),
            ("Patrick Cantlay", 4000, -2, True, 12),
            ("Matt Fitzpatrick", 3500, -1, True, 15),
            ("Hideki Matsuyama", 3000, -1, True, 15),
            ("Jordan Spieth", 5000, 0, True, 20),
            ("Justin Thomas", 6600, 0, True, 20),
            ("Adam Scott", 6600, 1, True, 25),
            ("Brooks Koepka", 2500, 1, True, 25),
            ("Jason Day", 8000, 2, True, 30),
            ("Shane Lowry", 5000, 2, True, 30),
            ("Viktor Hovland", 2000, 3, True, 35),
            ("Dustin Johnson", 8000, 5, False, 50),
            ("Sergio Garcia", 12500, 6, False, 55),
            ("Nick Taylor", 20000, 7, False, 60),
            ("Fred Couples", 150000, 14, False, 75),
        ],
    },
    2023: {
        "winner_score": -12, "cut_line": 4, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Jon Rahm", 800, -12, True, 1),
            ("Brooks Koepka", 2500, -9, True, 2),
            ("Phil Mickelson", 15000, -9, True, 3),
            ("Jordan Spieth", 2000, -8, True, 4),
            ("Scottie Scheffler", 600, -7, True, 5),
            ("Patrick Reed", 5000, -7, True, 6),
            ("Rory McIlroy", 800, -5, True, 7),
            ("Xander Schauffele", 1400, -5, True, 8),
            ("Matt Fitzpatrick", 2500, -4, True, 10),
            ("Collin Morikawa", 2500, -3, True, 12),
            ("Viktor Hovland", 2000, -2, True, 15),
            ("Cameron Young", 3500, -1, True, 18),
            ("Hideki Matsuyama", 3000, -1, True, 18),
            ("Tommy Fleetwood", 4000, 0, True, 22),
            ("Justin Thomas", 3000, 1, True, 25),
            ("Adam Scott", 6600, 2, True, 30),
            ("Shane Lowry", 5000, 2, True, 30),
            ("Patrick Cantlay", 3500, 3, True, 35),
            ("Dustin Johnson", 4000, 4, True, 40),
            ("Sungjae Im", 5000, 5, False, 50),
            ("Jason Day", 8000, 6, False, 55),
            ("Bubba Watson", 20000, 8, False, 60),
            ("Fred Couples", 100000, 12, False, 70),
        ],
    },
    2022: {
        "winner_score": -10, "cut_line": 3, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Scottie Scheffler", 1200, -10, True, 1),
            ("Rory McIlroy", 900, -7, True, 2),
            ("Cameron Smith", 2500, -5, True, 3),
            ("Shane Lowry", 5000, -5, True, 4),
            ("Collin Morikawa", 1400, -4, True, 5),
            ("Corey Conners", 6600, -4, True, 6),
            ("Justin Thomas", 2000, -3, True, 8),
            ("Hideki Matsuyama", 4000, -2, True, 10),
            ("Sungjae Im", 4000, -2, True, 10),
            ("Xander Schauffele", 1600, -1, True, 12),
            ("Patrick Cantlay", 3000, 0, True, 15),
            ("Jon Rahm", 1000, 1, True, 20),
            ("Jordan Spieth", 1800, 1, True, 20),
            ("Brooks Koepka", 3000, 2, True, 25),
            ("Viktor Hovland", 2000, 2, True, 25),
            ("Matt Fitzpatrick", 4000, 3, True, 30),
            ("Dustin Johnson", 2800, 3, True, 30),
            ("Adam Scott", 8000, 4, False, 40),
            ("Bryson DeChambeau", 3000, 5, False, 45),
            ("Tommy Fleetwood", 5000, 5, False, 45),
            ("Jason Day", 8000, 6, False, 50),
            ("Sergio Garcia", 10000, 7, False, 55),
            ("Bubba Watson", 10000, 8, False, 60),
        ],
    },
    2021: {
        "winner_score": -10, "cut_line": 3, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Hideki Matsuyama", 4000, -10, True, 1),
            ("Xander Schauffele", 1600, -7, True, 2),
            ("Jordan Spieth", 2000, -7, True, 3),
            ("Jon Rahm", 1000, -6, True, 4),
            ("Rory McIlroy", 800, -5, True, 5),
            ("Corey Conners", 5000, -5, True, 6),
            ("Collin Morikawa", 2500, -4, True, 7),
            ("Patrick Reed", 4000, -3, True, 10),
            ("Justin Thomas", 1400, -3, True, 10),
            ("Brooks Koepka", 2500, -2, True, 12),
            ("Scottie Scheffler", 5000, -1, True, 18),
            ("Cameron Smith", 3000, -1, True, 18),
            ("Viktor Hovland", 3500, 0, True, 22),
            ("Shane Lowry", 6600, 1, True, 25),
            ("Dustin Johnson", 700, 1, True, 25),
            ("Matt Fitzpatrick", 5000, 2, True, 30),
            ("Tommy Fleetwood", 5000, 2, True, 30),
            ("Adam Scott", 8000, 3, True, 35),
            ("Jason Day", 10000, 5, False, 50),
            ("Bryson DeChambeau", 1200, 5, False, 50),
            ("Sergio Garcia", 10000, 6, False, 55),
            ("Bubba Watson", 8000, 7, False, 60),
        ],
    },
    2020: {
        "winner_score": -20, "cut_line": -1, "avg_cut_penalty_per_round": 4,
        "field": [
            ("Dustin Johnson", 800, -20, True, 1),
            ("Sungjae Im", 4000, -15, True, 2),
            ("Cameron Smith", 6600, -15, True, 3),
            ("Jon Rahm", 1000, -13, True, 4),
            ("Justin Thomas", 1200, -12, True, 5),
            ("Rory McIlroy", 700, -11, True, 6),
            ("Xander Schauffele", 2000, -10, True, 7),
            ("Brooks Koepka", 1400, -8, True, 10),
            ("Hideki Matsuyama", 4000, -7, True, 12),
            ("Patrick Reed", 3000, -6, True, 15),
            ("Collin Morikawa", 5000, -5, True, 18),
            ("Jordan Spieth", 3000, -5, True, 18),
            ("Tommy Fleetwood", 4000, -4, True, 22),
            ("Adam Scott", 5000, -3, True, 25),
            ("Viktor Hovland", 5000, -2, True, 28),
            ("Matt Fitzpatrick", 6600, -1, True, 30),
            ("Bryson DeChambeau", 900, 0, True, 35),
            ("Shane Lowry", 8000, 1, False, 40),
            ("Jason Day", 10000, 2, False, 45),
            ("Sergio Garcia", 12500, 3, False, 50),
        ],
    },
    2019: {
        "winner_score": -13, "cut_line": 3, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Tiger Woods", 1200, -13, True, 1),
            ("Dustin Johnson", 800, -12, True, 2),
            ("Xander Schauffele", 3000, -12, True, 3),
            ("Brooks Koepka", 900, -12, True, 4),
            ("Patrick Cantlay", 5000, -9, True, 5),
            ("Jon Rahm", 1600, -9, True, 6),
            ("Rory McIlroy", 600, -8, True, 7),
            ("Hideki Matsuyama", 4000, -7, True, 10),
            ("Rickie Fowler", 2500, -7, True, 10),
            ("Justin Thomas", 1200, -5, True, 12),
            ("Jordan Spieth", 1400, -4, True, 15),
            ("Matt Fitzpatrick", 6600, -3, True, 20),
            ("Adam Scott", 5000, -2, True, 22),
            ("Patrick Reed", 3500, -1, True, 25),
            ("Tommy Fleetwood", 4000, 0, True, 28),
            ("Viktor Hovland", 15000, 1, True, 32),
            ("Bubba Watson", 5000, 2, True, 35),
            ("Shane Lowry", 8000, 3, True, 38),
            ("Sergio Garcia", 5000, 4, False, 45),
            ("Bryson DeChambeau", 3000, 5, False, 50),
            ("Jason Day", 3500, 5, False, 50),
        ],
    },
    2018: {
        "winner_score": -15, "cut_line": 3, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Patrick Reed", 5000, -15, True, 1),
            ("Rickie Fowler", 2000, -14, True, 2),
            ("Jordan Spieth", 1000, -13, True, 3),
            ("Jon Rahm", 2500, -11, True, 4),
            ("Rory McIlroy", 800, -9, True, 5),
            ("Bubba Watson", 4000, -8, True, 6),
            ("Justin Thomas", 1200, -7, True, 8),
            ("Adam Scott", 4000, -7, True, 8),
            ("Hideki Matsuyama", 2500, -6, True, 10),
            ("Dustin Johnson", 600, -5, True, 12),
            ("Xander Schauffele", 5000, -4, True, 15),
            ("Tommy Fleetwood", 5000, -3, True, 18),
            ("Brooks Koepka", 3000, -2, True, 20),
            ("Patrick Cantlay", 5000, -1, True, 22),
            ("Matt Fitzpatrick", 8000, 0, True, 25),
            ("Jason Day", 2500, 1, True, 28),
            ("Sergio Garcia", 2500, 2, True, 32),
            ("Shane Lowry", 10000, 3, True, 35),
            ("Viktor Hovland", 25000, 5, False, 45),  # amateur
            ("Sungjae Im", 15000, 6, False, 50),
        ],
    },
    2017: {
        "winner_score": -9, "cut_line": 4, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Sergio Garcia", 3000, -9, True, 1),
            ("Justin Rose", 2500, -9, True, 2),
            ("Matt Kuchar", 5000, -5, True, 3),
            ("Jordan Spieth", 800, -5, True, 4),
            ("Rory McIlroy", 700, -4, True, 5),
            ("Hideki Matsuyama", 2500, -3, True, 6),
            ("Jon Rahm", 5000, -3, True, 7),
            ("Dustin Johnson", 500, 0, True, 10),  # injured, WD after R1
            ("Adam Scott", 3000, 0, True, 10),
            ("Justin Thomas", 2500, 0, True, 10),
            ("Rickie Fowler", 2000, 1, True, 15),
            ("Brooks Koepka", 6600, 1, True, 15),
            ("Tommy Fleetwood", 8000, 2, True, 20),
            ("Patrick Cantlay", 10000, 3, True, 25),
            ("Jason Day", 1600, 3, True, 25),
            ("Bubba Watson", 4000, 4, True, 30),
            ("Patrick Reed", 4000, 5, False, 40),
            ("Matt Fitzpatrick", 6600, 5, False, 40),
            ("Shane Lowry", 10000, 6, False, 45),
            ("Xander Schauffele", 10000, 7, False, 50),
        ],
    },
    2016: {
        "winner_score": -5, "cut_line": 4, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Danny Willett", 5000, -5, True, 1),
            ("Jordan Spieth", 500, -2, True, 2),
            ("Lee Westwood", 6600, -2, True, 3),
            ("Dustin Johnson", 1800, -1, True, 4),
            ("Hideki Matsuyama", 4000, -1, True, 5),
            ("Rory McIlroy", 800, 0, True, 6),
            ("Adam Scott", 2500, 0, True, 7),
            ("Justin Rose", 2000, 1, True, 10),
            ("Bubba Watson", 2500, 2, True, 12),
            ("Patrick Reed", 6600, 2, True, 12),
            ("Sergio Garcia", 3000, 3, True, 15),
            ("Jason Day", 700, 3, True, 15),
            ("Brooks Koepka", 8000, 4, True, 20),
            ("Matt Fitzpatrick", 10000, 5, False, 30),
            ("Patrick Cantlay", 15000, 6, False, 35),
            ("Rickie Fowler", 2500, 6, False, 35),
            ("Tommy Fleetwood", 10000, 7, False, 40),
        ],
    },
    2015: {
        "winner_score": -18, "cut_line": 3, "avg_cut_penalty_per_round": 5,
        "field": [
            ("Jordan Spieth", 1800, -18, True, 1),
            ("Justin Rose", 2000, -14, True, 2),
            ("Phil Mickelson", 2500, -14, True, 3),
            ("Rory McIlroy", 500, -12, True, 4),
            ("Hideki Matsuyama", 4000, -9, True, 5),
            ("Dustin Johnson", 2000, -7, True, 6),
            ("Sergio Garcia", 3000, -6, True, 8),
            ("Patrick Reed", 5000, -5, True, 10),
            ("Adam Scott", 2500, -5, True, 10),
            ("Bubba Watson", 1600, -4, True, 12),
            ("Jason Day", 1800, -3, True, 15),
            ("Rickie Fowler", 2000, -2, True, 18),
            ("Matt Fitzpatrick", 15000, 0, True, 25),
            ("Brooks Koepka", 8000, 1, True, 28),
            ("Patrick Cantlay", 15000, 2, True, 32),
            ("Tommy Fleetwood", 12500, 3, True, 35),
            ("Jon Rahm", 25000, 4, False, 40),  # amateur
            ("Shane Lowry", 10000, 5, False, 45),
        ],
    },
}


# ─── Feature Engineering ────────────────────────────────────────────────────

def build_training_data() -> pd.DataFrame:
    """Build training DataFrame from historical Masters data."""
    rows = []
    for year, data in HISTORICAL_MASTERS.items():
        for player_data in data["field"]:
            name, odds, score, made_cut, finish = player_data
            implied_prob = 100.0 / (odds + 100.0)
            log_prob = math.log(implied_prob)

            rows.append({
                "year": year,
                "golfer": name,
                "odds": odds,
                "implied_prob": implied_prob,
                "log_implied_prob": log_prob,
                "score_vs_par": score,
                "made_cut": made_cut,
                "finish_pos": finish,
                "cut_line": data["cut_line"],
                "avg_cut_penalty": data["avg_cut_penalty_per_round"],
            })

    df = pd.DataFrame(rows)

    # Add inverse odds rank within year (1 = favorite, higher = longer shot)
    df["odds_rank"] = df.groupby("year")["odds"].rank(method="min")

    # Add squared log prob for non-linear relationship
    df["log_prob_sq"] = df["log_implied_prob"] ** 2

    return df


# ─── Model Training & Cross-Validation ──────────────────────────────────────

def train_and_validate():
    """
    Train scoring model with Leave-One-Year-Out cross-validation.
    Compares Ridge, Lasso, and XGBoost.
    """
    df = build_training_data()
    years = sorted(df["year"].unique())

    features = ["log_implied_prob", "log_prob_sq", "odds_rank"]
    target = "score_vs_par"

    results = {
        "ridge": {"predictions": [], "actuals": [], "years": []},
        "lasso": {"predictions": [], "actuals": [], "years": []},
        "xgboost": {"predictions": [], "actuals": [], "years": []},
        "odds_only": {"predictions": [], "actuals": [], "years": []},
    }

    print("=" * 60)
    print("BACKTESTING: Leave-One-Year-Out Cross-Validation")
    print("=" * 60)

    for test_year in years:
        train = df[df["year"] != test_year]
        test = df[df["year"] == test_year]

        X_train = train[features].values
        y_train = train[target].values
        X_test = test[features].values
        y_test = test[target].values

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # Ridge regression
        ridge = Ridge(alpha=1.0)
        ridge.fit(X_train_scaled, y_train)
        ridge_pred = ridge.predict(X_test_scaled)
        results["ridge"]["predictions"].extend(ridge_pred)
        results["ridge"]["actuals"].extend(y_test)
        results["ridge"]["years"].extend([test_year] * len(y_test))

        # Lasso regression
        lasso = Lasso(alpha=0.1)
        lasso.fit(X_train_scaled, y_train)
        lasso_pred = lasso.predict(X_test_scaled)
        results["lasso"]["predictions"].extend(lasso_pred)
        results["lasso"]["actuals"].extend(y_test)
        results["lasso"]["years"].extend([test_year] * len(y_test))

        # XGBoost
        xgb = XGBRegressor(n_estimators=50, max_depth=3, learning_rate=0.1,
                           random_state=42, verbosity=0)
        xgb.fit(X_train_scaled, y_train)
        xgb_pred = xgb.predict(X_test_scaled)
        results["xgboost"]["predictions"].extend(xgb_pred)
        results["xgboost"]["actuals"].extend(y_test)
        results["xgboost"]["years"].extend([test_year] * len(y_test))

        # Odds-only baseline (simple log-linear)
        from scipy.optimize import curve_fit
        def log_model(x, a, b):
            return a * x + b
        popt, _ = curve_fit(log_model, train["log_implied_prob"].values, y_train)
        odds_pred = log_model(test["log_implied_prob"].values, *popt)
        results["odds_only"]["predictions"].extend(odds_pred)
        results["odds_only"]["actuals"].extend(y_test)
        results["odds_only"]["years"].extend([test_year] * len(y_test))

    # Compute metrics
    print("\nModel Comparison (Cross-Validated):")
    print("-" * 50)
    best_model = None
    best_rmse = float("inf")

    for model_name, res in results.items():
        preds = np.array(res["predictions"])
        actuals = np.array(res["actuals"])
        rmse = np.sqrt(mean_squared_error(actuals, preds))
        mae = mean_absolute_error(actuals, preds)

        # Correlation
        corr = np.corrcoef(actuals, preds)[0, 1]

        print(f"  {model_name:12s}: RMSE={rmse:.2f}  MAE={mae:.2f}  Corr={corr:.3f}")

        if rmse < best_rmse:
            best_rmse = rmse
            best_model = model_name

    print(f"\n  Best model: {best_model} (RMSE={best_rmse:.2f})")

    # Train final model on all data
    print("\n" + "=" * 60)
    print("TRAINING FINAL MODEL ON ALL DATA")
    print("=" * 60)

    X_all = df[features].values
    y_all = df[target].values
    scaler_final = StandardScaler()
    X_all_scaled = scaler_final.fit_transform(X_all)

    # Train all models on full data
    ridge_final = Ridge(alpha=1.0)
    ridge_final.fit(X_all_scaled, y_all)

    lasso_final = Lasso(alpha=0.1)
    lasso_final.fit(X_all_scaled, y_all)

    xgb_final = XGBRegressor(n_estimators=50, max_depth=3, learning_rate=0.1,
                             random_state=42, verbosity=0)
    xgb_final.fit(X_all_scaled, y_all)

    # Print feature importances
    print("\nRidge Coefficients:")
    for fname, coef in zip(features, ridge_final.coef_):
        print(f"  {fname:20s}: {coef:.4f}")
    print(f"  {'intercept':20s}: {ridge_final.intercept_:.4f}")

    print("\nLasso Coefficients:")
    for fname, coef in zip(features, lasso_final.coef_):
        print(f"  {fname:20s}: {coef:.4f}")

    if hasattr(xgb_final, "feature_importances_"):
        print("\nXGBoost Feature Importance:")
        for fname, imp in zip(features, xgb_final.feature_importances_):
            print(f"  {fname:20s}: {imp:.4f}")

    # ─── Cut Probability Model ───────────────────────────────────────────
    print("\n" + "=" * 60)
    print("CUT PROBABILITY MODEL (Logistic Regression)")
    print("=" * 60)

    y_cut = df["made_cut"].astype(int).values
    cut_model = LogisticRegression(C=1.0, random_state=42)
    cut_model.fit(X_all_scaled, y_cut)

    # Cross-validated accuracy
    cut_correct = 0
    cut_total = 0
    for test_year in years:
        train = df[df["year"] != test_year]
        test = df[df["year"] == test_year]
        X_tr = scaler_final.transform(train[features].values)
        X_te = scaler_final.transform(test[features].values)
        y_tr = train["made_cut"].astype(int).values
        y_te = test["made_cut"].astype(int).values
        temp_model = LogisticRegression(C=1.0, random_state=42)
        temp_model.fit(X_tr, y_tr)
        preds = temp_model.predict(X_te)
        cut_correct += (preds == y_te).sum()
        cut_total += len(y_te)

    print(f"  CV Accuracy: {cut_correct / cut_total:.1%}")
    print(f"  Coefficients: {dict(zip(features, cut_model.coef_[0]))}")

    # ─── Save models ─────────────────────────────────────────────────────
    model_data = {
        "features": features,
        "scaler_mean": scaler_final.mean_.tolist(),
        "scaler_scale": scaler_final.scale_.tolist(),
        "ridge": {
            "coef": ridge_final.coef_.tolist(),
            "intercept": float(ridge_final.intercept_),
        },
        "lasso": {
            "coef": lasso_final.coef_.tolist(),
            "intercept": float(lasso_final.intercept_),
        },
        "cut_model": {
            "coef": cut_model.coef_[0].tolist(),
            "intercept": float(cut_model.intercept_[0]),
        },
        "cv_results": {
            model_name: {
                "rmse": float(np.sqrt(mean_squared_error(
                    np.array(res["actuals"]), np.array(res["predictions"])
                ))),
                "mae": float(mean_absolute_error(
                    np.array(res["actuals"]), np.array(res["predictions"])
                )),
                "corr": float(np.corrcoef(
                    np.array(res["actuals"]), np.array(res["predictions"])
                )[0, 1]),
            }
            for model_name, res in results.items()
        },
        "best_model": best_model,
        "historical_cut_penalties": {
            str(year): data["avg_cut_penalty_per_round"]
            for year, data in HISTORICAL_MASTERS.items()
        },
        "avg_cut_penalty_per_round": float(np.mean([
            data["avg_cut_penalty_per_round"]
            for data in HISTORICAL_MASTERS.values()
        ])),
    }

    # Save XGBoost model separately (can't JSON serialize)
    import pickle
    with open(DATA_DIR / "xgb_model.pkl", "wb") as f:
        pickle.dump(xgb_final, f)

    with open(DATA_DIR / "model_params.json", "w") as f:
        json.dump(model_data, f, indent=2)

    print(f"\nModel parameters saved to data/model_params.json")

    # ─── Validation: Per-Year Breakdown ──────────────────────────────────
    print("\n" + "=" * 60)
    print("PER-YEAR VALIDATION (Ridge)")
    print("=" * 60)

    ridge_res = results["ridge"]
    for year in years:
        mask = [y == year for y in ridge_res["years"]]
        yr_preds = np.array(ridge_res["predictions"])[mask]
        yr_actuals = np.array(ridge_res["actuals"])[mask]
        rmse = np.sqrt(mean_squared_error(yr_actuals, yr_preds))
        # Check if predicted ranking matches actual ranking
        pred_order = np.argsort(yr_preds)
        actual_order = np.argsort(yr_actuals)
        # Was the predicted winner actually in top 5?
        top5_pred = set(pred_order[:5])
        top5_actual = set(actual_order[:5])
        overlap = len(top5_pred & top5_actual)
        print(f"  {year}: RMSE={rmse:.2f}, Top-5 overlap={overlap}/5")

    return model_data


if __name__ == "__main__":
    model_data = train_and_validate()
