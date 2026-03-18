"""
portfolio.py — Sample portfolio data and computation logic for the
Tax-Loss Harvesting Dashboard.

In production you would replace `POSITIONS` with a real data source
(CSV, database, brokerage API, etc.).  All harvesting math lives here
so the Dash layout stays clean.
"""

from __future__ import annotations

import pandas as pd

# ---------------------------------------------------------------------------
# Static portfolio — 12 positions with ticker, name, shares, and cost basis
# ---------------------------------------------------------------------------
POSITIONS = [
    {"ticker": "AAPL",  "name": "Apple Inc.",          "shares": 50,  "cost_basis": 178.40, "current_price": 205.30},
    {"ticker": "NVDA",  "name": "NVIDIA Corp.",         "shares": 20,  "cost_basis": 875.00, "current_price": 118.50},
    {"ticker": "MSFT",  "name": "Microsoft Corp.",      "shares": 30,  "cost_basis": 415.20, "current_price": 388.75},
    {"ticker": "AMZN",  "name": "Amazon.com Inc.",      "shares": 25,  "cost_basis": 195.60, "current_price": 210.40},
    {"ticker": "GOOGL", "name": "Alphabet Inc.",        "shares": 15,  "cost_basis": 172.80, "current_price": 158.20},
    {"ticker": "META",  "name": "Meta Platforms",       "shares": 18,  "cost_basis": 580.00, "current_price": 615.30},
    {"ticker": "TSLA",  "name": "Tesla Inc.",           "shares": 40,  "cost_basis": 248.90, "current_price": 177.50},
    {"ticker": "JPM",   "name": "JPMorgan Chase",       "shares": 22,  "cost_basis": 225.40, "current_price": 245.80},
    {"ticker": "XOM",   "name": "Exxon Mobil",          "shares": 35,  "cost_basis": 118.60, "current_price": 106.30},
    {"ticker": "BRK",   "name": "Berkshire Hathaway",   "shares": 8,   "cost_basis": 445.00, "current_price": 428.90},
    {"ticker": "UNH",   "name": "UnitedHealth Group",   "shares": 10,  "cost_basis": 556.00, "current_price": 498.40},
    {"ticker": "JNJ",   "name": "Johnson & Johnson",    "shares": 28,  "cost_basis": 168.90, "current_price": 155.60},
]

# Threshold (absolute $) below which a loss is flagged as "harvest"
HARVEST_THRESHOLD = -500


def load_portfolio() -> pd.DataFrame:
    """Return the portfolio as a fully computed DataFrame."""
    df = pd.DataFrame(POSITIONS)

    df["market_value"]   = df["shares"] * df["current_price"]
    df["cost_total"]     = df["shares"] * df["cost_basis"]
    df["unrealized_gl"]  = df["market_value"] - df["cost_total"]
    df["gl_pct"]         = (df["unrealized_gl"] / df["cost_total"]) * 100

    df["action"] = df["unrealized_gl"].apply(
        lambda gl: "harvest" if gl < HARVEST_THRESHOLD else ("watch" if gl < 0 else "hold")
    )

    return df


def summary_stats(df: pd.DataFrame, tax_rate: float) -> dict:
    """
    Compute portfolio-level summary metrics.

    Parameters
    ----------
    df : pd.DataFrame   — output of load_portfolio()
    tax_rate : float    — fractional tax rate, e.g. 0.32 for 32 %

    Returns
    -------
    dict with keys: total_value, total_gl, harvestable_loss, tax_savings,
                    n_harvest, n_watch, n_hold
    """
    harvest_df = df[df["action"] == "harvest"]
    harvestable_loss = harvest_df["unrealized_gl"].sum()

    return {
        "total_value":      df["market_value"].sum(),
        "total_gl":         df["unrealized_gl"].sum(),
        "harvestable_loss": harvestable_loss,
        "tax_savings":      abs(harvestable_loss) * tax_rate,
        "n_harvest":        (df["action"] == "harvest").sum(),
        "n_watch":          (df["action"] == "watch").sum(),
        "n_hold":           (df["action"] == "hold").sum(),
    }


def filter_portfolio(df: pd.DataFrame, view: str) -> pd.DataFrame:
    """
    Filter the portfolio DataFrame by view name.

    view options: "all" | "harvest" | "losses"
    """
    if view == "harvest":
        return df[df["action"] == "harvest"]
    if view == "losses":
        return df[df["unrealized_gl"] < 0]
    return df
