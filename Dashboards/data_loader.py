"""Loads the cleaned dataset once and prepares shared lookups for every page."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "sp500_clean.parquet"
CSV = ROOT / "data" / "sp500_clean.csv"


def _load():
    if PARQUET.exists():
        df = pd.read_parquet(PARQUET)
    elif CSV.exists():
        df = pd.read_csv(CSV, parse_dates=["date"])
    else:
        raise FileNotFoundError(f"Cleaned data not found. Expected {PARQUET} or {CSV}. Run the notebook first.")
    return df.sort_values(["symbol", "date"]).reset_index(drop=True)


DF = _load()
GROUPS = {s: g for s, g in DF.groupby("symbol")}

SELECTED = ["AAPL", "MSFT", "AMZN", "JPM", "XOM", "JNJ"]
EXTRAS = ["GOOGL", "FB", "NFLX", "PFE", "KO", "PEP", "WMT", "DIS", "BAC", "WFC",
          "GS", "INTC", "CSCO", "ORCL", "IBM", "HD", "MCD", "NKE", "V", "BA"]
EXTRAS = [s for s in EXTRAS if s in GROUPS]
OPTIONS = [{"label": s, "value": s} for s in SELECTED + sorted(EXTRAS)]

DATE_MIN, DATE_MAX = DF["date"].min(), DF["date"].max()
N_SYMBOLS, N_RECORDS, N_DATES = DF["symbol"].nunique(), len(DF), DF["date"].nunique()

# Eligible universe: full history, no price anomaly / extreme-move flags (same rule as the notebook)
_obs = DF.groupby("symbol")["date"].nunique()
_flagged = set(DF.loc[DF.extreme_move | DF.price_anomaly, "symbol"])
ELIGIBLE = sorted(s for s in _obs[_obs == _obs.max()].index if s not in _flagged)
CLOSES_ELIG = DF[DF.symbol.isin(ELIGIBLE)].pivot(index="date", columns="symbol", values="close")
RET_ELIG = DF[DF.symbol.isin(ELIGIBLE)].pivot(index="date", columns="symbol", values="daily_return_pct")
MKT_RET = RET_ELIG.mean(axis=1).fillna(0.0)          # equal-weighted daily market return (%)

# Symbol distribution tables (for the overview page)
AVG_PRICE = DF.groupby("symbol")["close"].mean()
PRICE_BUCKETS = pd.cut(AVG_PRICE, [0, 25, 50, 100, 200, 1e9],
                       labels=["Under $25", "$25-50", "$50-100", "$100-200", "Over $200"]).value_counts().sort_index()
N_FULL = int((_obs == _obs.max()).sum())
N_PARTIAL = int(len(_obs) - N_FULL)


def parse_range(start, end):
    s = pd.Timestamp(start) if start else DATE_MIN
    e = pd.Timestamp(end) if end else DATE_MAX
    return (e, s) if s > e else (s, e)


def subset(symbols, start, end):
    """Rows for the chosen symbols and date range, ordered by symbol then date."""
    s, e = parse_range(start, end)
    if not symbols:
        return DF.iloc[0:0]
    d = pd.concat([GROUPS[x] for x in symbols if x in GROUPS])
    return d[(d["date"] >= s) & (d["date"] <= e)]