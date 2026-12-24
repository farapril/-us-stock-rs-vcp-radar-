#!/usr/bin/env python3
"""
Free Trend Template Lite — Mark Minervini 8/8 screener + QQQ/SPY regime filter.

MIT License — Copyright (c) 2026 April Zhang.

Educational / research use only. Not financial advice.
"""

from __future__ import annotations

import argparse
import sys
from typing import Iterable

import numpy as np
import pandas as pd
import yfinance as yf

DEFAULT_TICKERS = [
    "NVDA",
    "AAPL",
    "MSFT",
    "META",
    "AMZN",
    "GOOGL",
    "PLTR",
    "SPOT",
    "DUOL",
    "CRWD",
]

REGIME_TICKERS = ("QQQ", "SPY")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Mark Minervini 8-Point Trend Template lite screener "
            "with QQQ/SPY 200-SMA regime filter."
        )
    )
    parser.add_argument(
        "--tickers",
        type=str,
        default=",".join(DEFAULT_TICKERS),
        help=(
            "Comma-separated ticker list "
            f"(default: {','.join(DEFAULT_TICKERS)})"
        ),
    )
    return parser.parse_args(argv)


def normalize_tickers(raw: str) -> list[str]:
    tickers = [t.strip().upper() for t in raw.split(",") if t.strip()]
    # Preserve order, drop duplicates
    seen: set[str] = set()
    ordered: list[str] = []
    for t in tickers:
        if t not in seen:
            seen.add(t)
            ordered.append(t)
    return ordered


def download_history(tickers: Iterable[str]) -> dict[str, pd.DataFrame]:
    unique = list(dict.fromkeys(tickers))
    data = yf.download(
        unique,
        period="3y",
        interval="1d",
        auto_adjust=True,
        progress=False,
        threads=True,
        group_by="ticker",
    )
    frames: dict[str, pd.DataFrame] = {}
    if len(unique) == 1:
        ticker = unique[0]
        if isinstance(data, pd.DataFrame) and not data.empty:
            frames[ticker] = data.copy()
        return frames

    for ticker in unique:
        try:
            df = data[ticker].dropna(how="all").copy()
        except (KeyError, TypeError):
            continue
        if not df.empty and "Close" in df.columns:
            frames[ticker] = df
    return frames


def format_asof(ts) -> str:
    if ts is None or (isinstance(ts, float) and np.isnan(ts)):
        return "—"
    try:
        if pd.isna(ts):
            return "—"
    except TypeError:
        pass
    return pd.Timestamp(ts).strftime("%Y-%m-%d")


def valid_close_series(df: pd.DataFrame) -> tuple[pd.Series, dict]:
    """
    Return non-null Close series plus metadata about the latest Yahoo row.

    Yahoo sometimes publishes a session row with Volume but a null Close.
    Dropping those rows is required for indicators, but the AsOf date must
    stay visible so mixed-session scans are not silent.
    """
    raw = df["Close"]
    valid = raw.dropna()
    meta = {
        "as_of": valid.index[-1] if len(valid) else None,
        "raw_last": raw.index[-1] if len(raw) else None,
        "latest_close_missing": bool(len(raw) and pd.isna(raw.iloc[-1])),
    }
    return valid, meta


def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window=window, min_periods=window).mean()


def ibd_style_rs_score(close: pd.Series) -> float | None:
    """
    IBD-style weighted 12-month relative performance score for one name.

    Weights (approx. IBD RS methodology):
      40% most recent quarter, 20% each of the prior three quarters.
    Returns the stock's own weighted return (decimal), or None if insufficient data.
    """
    if len(close) < 252:
        return None
    c0 = float(close.iloc[-1])
    try:
        c63 = float(close.iloc[-63])
        c126 = float(close.iloc[-126])
        c189 = float(close.iloc[-189])
        c252 = float(close.iloc[-252])
    except (IndexError, ValueError):
        return None
    if min(c63, c126, c189, c252) <= 0:
        return None
    q1 = c0 / c63 - 1.0
    q2 = c0 / c126 - 1.0
    q3 = c0 / c189 - 1.0
    q4 = c0 / c252 - 1.0
    return 0.40 * q1 + 0.20 * q2 + 0.20 * q3 + 0.20 * q4


def rs_percentiles(closes: dict[str, pd.Series]) -> dict[str, float]:
    scores: dict[str, float] = {}
    for ticker, series in closes.items():
        score = ibd_style_rs_score(series)
        if score is not None:
            scores[ticker] = score
    if not scores:
        return {}
    values = np.array(list(scores.values()), dtype=float)
    # Percentile rank within the evaluated universe (0–100)
    order = values.argsort().argsort().astype(float)
    if len(values) == 1:
        pct = {list(scores.keys())[0]: 100.0}
        return pct
    percentiles = (order / (len(values) - 1)) * 100.0
    return {t: float(p) for t, p in zip(scores.keys(), percentiles)}


def evaluate_trend_template(
    df: pd.DataFrame, rs_percentile: float | None
) -> dict:
    close, meta = valid_close_series(df)
    as_of = meta["as_of"]
    if len(close) < 252:
        return {
            "ok": False,
            "reason": "insufficient history",
            "pass_count": 0,
            "checks": {},
            "close": None,
            "rs": rs_percentile,
            "as_of": as_of,
            "raw_last": meta["raw_last"],
            "latest_close_missing": meta["latest_close_missing"],
        }

    s50 = sma(close, 50)
    s150 = sma(close, 150)
    s200 = sma(close, 200)

    c = float(close.iloc[-1])
    v50 = float(s50.iloc[-1])
    v150 = float(s150.iloc[-1])
    v200 = float(s200.iloc[-1])

    # SMA200 rising for at least 21 trading days
    if len(s200.dropna()) < 22:
        sma200_rising = False
    else:
        sma200_rising = bool(s200.iloc[-1] > s200.iloc[-22])

    low_52w = float(close.iloc[-252:].min())
    high_52w = float(close.iloc[-252:].max())

    checks = {
        "1 Close>SMA150&200": c > v150 and c > v200,
        "2 SMA150>SMA200": v150 > v200,
        "3 SMA200 rising≥21d": sma200_rising,
        "4 SMA50>SMA150&200": v50 > v150 and v50 > v200,
        "5 Close>SMA50": c > v50,
        "6 ≥30% above 52W low": c >= low_52w * 1.30,
        "7 within 25% of 52W high": c >= high_52w * 0.75,
        "8 RS percentile≥70": (
            rs_percentile is not None and rs_percentile >= 70.0
        ),
    }
    pass_count = sum(1 for v in checks.values() if v)
    return {
        "ok": pass_count == 8,
        "reason": "",
        "pass_count": pass_count,
        "checks": checks,
        "close": c,
        "sma50": v50,
        "sma150": v150,
        "sma200": v200,
        "rs": rs_percentile,
        "low_52w": low_52w,
        "high_52w": high_52w,
        "as_of": as_of,
        "raw_last": meta["raw_last"],
        "latest_close_missing": meta["latest_close_missing"],
    }


def regime_status(frames: dict[str, pd.DataFrame]) -> tuple[str, list[dict]]:
    rows: list[dict] = []
    all_above = True
    for ticker in REGIME_TICKERS:
        df = frames.get(ticker)
        if df is None or df.empty:
            rows.append(
                {
                    "ticker": ticker,
                    "close": None,
                    "sma200": None,
                    "status": "NO DATA",
                    "as_of": None,
                    "raw_last": None,
                    "latest_close_missing": False,
                }
            )
            all_above = False
            continue
        close, meta = valid_close_series(df)
        if close.empty:
            rows.append(
                {
                    "ticker": ticker,
                    "close": None,
                    "sma200": None,
                    "status": "NO DATA",
                    "as_of": None,
                    "raw_last": meta["raw_last"],
                    "latest_close_missing": meta["latest_close_missing"],
                }
            )
            all_above = False
            continue
        s200 = sma(close, 200)
        c = float(close.iloc[-1])
        v200 = float(s200.iloc[-1]) if not np.isnan(s200.iloc[-1]) else None
        if v200 is None:
            status = "NO DATA"
            all_above = False
        elif c > v200:
            status = "ABOVE SMA200"
        else:
            status = "BELOW SMA200"
            all_above = False
        rows.append(
            {
                "ticker": ticker,
                "close": c,
                "sma200": v200,
                "status": status,
                "as_of": meta["as_of"],
                "raw_last": meta["raw_last"],
                "latest_close_missing": meta["latest_close_missing"],
            }
        )
    banner = "RISK-ON" if all_above else "RISK-OFF"
    return banner, rows


def collect_asof_rows(
    regime_rows: list[dict], results: list[tuple[str, dict]]
) -> list[dict]:
    rows: list[dict] = []
    for r in regime_rows:
        rows.append(
            {
                "ticker": r["ticker"],
                "as_of": r.get("as_of"),
                "raw_last": r.get("raw_last"),
                "latest_close_missing": r.get("latest_close_missing", False),
            }
        )
    for ticker, res in results:
        rows.append(
            {
                "ticker": ticker,
                "as_of": res.get("as_of"),
                "raw_last": res.get("raw_last"),
                "latest_close_missing": res.get("latest_close_missing", False),
            }
        )
    return rows


def print_mixed_asof_warning(asof_rows: list[dict]) -> None:
    dated = [r for r in asof_rows if r.get("as_of") is not None]
    if len(dated) < 2:
        return
    newest = max(pd.Timestamp(r["as_of"]) for r in dated)
    lagging = [
        r for r in dated if pd.Timestamp(r["as_of"]) < newest
    ]
    if not lagging:
        return

    print("WARNING: Mixed AsOf dates in this run.")
    print(
        f"  Newest valid session: {format_asof(newest)}. "
        "Some tickers lagged because Yahoo Finance returned a missing/null Close."
    )
    print("  Lagging tickers (last valid close used; do not treat as same-session):")
    for r in lagging:
        as_of = format_asof(r["as_of"])
        raw_last = format_asof(r.get("raw_last"))
        if r.get("latest_close_missing") and raw_last != "—" and raw_last != as_of:
            reason = (
                f"Yahoo row {raw_last} had a null Close; "
                f"using last valid close on {as_of}"
            )
        else:
            reason = f"last valid close is {as_of}"
        print(f"    {r['ticker']:<6} AsOf {as_of}  — {reason}")
    print()


def print_regime(banner: str, rows: list[dict]) -> None:
    width = 84
    print("=" * width)
    if banner == "RISK-ON":
        print("  MARKET REGIME: RISK-ON  (QQQ & SPY both above SMA200)")
    else:
        print("  MARKET REGIME: RISK-OFF (100% Cash posture — watchlist only)")
        print("  No new breakout entries until QQQ/SPY reclaim SMA200.")
    print("=" * width)
    print(f"{'Index':<8}{'AsOf':<12}{'Close':>12}{'SMA200':>12}{'Status':>20}")
    print("-" * width)
    for r in rows:
        close_s = f"{r['close']:.2f}" if r["close"] is not None else "—"
        sma_s = f"{r['sma200']:.2f}" if r["sma200"] is not None else "—"
        asof_s = format_asof(r.get("as_of"))
        print(
            f"{r['ticker']:<8}{asof_s:<12}{close_s:>12}{sma_s:>12}{r['status']:>20}"
        )
    print()


def print_results(results: list[tuple[str, dict]]) -> None:
    width = 96
    print("Mark Minervini 8-Point Trend Template")
    print("-" * width)
    header = (
        f"{'Ticker':<8}{'AsOf':<12}{'Close':>10}{'RS%':>8}{'Pass':>8}{'8/8':>6}  Detail"
    )
    print(header)
    print("-" * width)

    for ticker, res in results:
        asof_s = format_asof(res.get("as_of"))
        if res.get("reason") == "insufficient history" or res["close"] is None:
            print(
                f"{ticker:<8}{asof_s:<12}{'—':>10}{'—':>8}{'0/8':>8}{'NO':>6}  "
                "insufficient history"
            )
            continue
        rs = res["rs"]
        rs_s = f"{rs:.1f}" if rs is not None else "—"
        passed = f"{res['pass_count']}/8"
        flag = "YES" if res["ok"] else "NO"
        fails = [k for k, v in res["checks"].items() if not v]
        detail = "ALL PASS" if not fails else "; ".join(fails)
        # Truncate long detail for readability
        if len(detail) > 36:
            detail = detail[:33] + "..."
        print(
            f"{ticker:<8}{asof_s:<12}{res['close']:>10.2f}{rs_s:>8}{passed:>8}{flag:>6}  "
            f"{detail}"
        )

    print("-" * width)
    n_pass = sum(1 for _, r in results if r.get("ok"))
    print(f"Passed 8/8: {n_pass}/{len(results)}")
    print()
    print("Criteria legend:")
    print("  1 Close>SMA150&200 | 2 SMA150>SMA200 | 3 SMA200 rising≥21d")
    print("  4 SMA50>SMA150&200 | 5 Close>SMA50   | 6 ≥30% above 52W low")
    print("  7 within 25% of 52W high            | 8 RS percentile≥70 (list-relative)")
    print()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    tickers = normalize_tickers(args.tickers)
    if not tickers:
        print("Error: no tickers provided.", file=sys.stderr)
        return 1

    need = list(dict.fromkeys([*REGIME_TICKERS, *tickers]))
    print(f"Downloading daily data for {len(need)} symbols via yfinance...")
    frames = download_history(need)

    missing_regime = [t for t in REGIME_TICKERS if t not in frames]
    if missing_regime:
        print(
            f"Warning: missing regime data for {', '.join(missing_regime)}",
            file=sys.stderr,
        )

    banner, regime_rows = regime_status(frames)
    print()
    print_regime(banner, regime_rows)

    # RS percentile ranked within the requested ticker universe
    closes: dict[str, pd.Series] = {}
    for t in tickers:
        if t in frames:
            closes[t], _ = valid_close_series(frames[t])
    pct_map = rs_percentiles(closes)

    results: list[tuple[str, dict]] = []
    for t in tickers:
        if t not in frames:
            results.append(
                (
                    t,
                    {
                        "ok": False,
                        "reason": "insufficient history",
                        "pass_count": 0,
                        "checks": {},
                        "close": None,
                        "rs": None,
                        "as_of": None,
                        "raw_last": None,
                        "latest_close_missing": False,
                    },
                )
            )
            continue
        res = evaluate_trend_template(frames[t], pct_map.get(t))
        results.append((t, res))

    print_results(results)
    print_mixed_asof_warning(collect_asof_rows(regime_rows, results))
    print("Educational / research only. Not financial advice.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
