# US Stock RS + VCP Radar (Python)

Free open-source Python screener for [Mark Minervini's 8-point Trend Template](https://www.minervini.com/), **list-relative RS ranking**, and a **QQQ/SPY 200-SMA regime filter**.

> **Live Daily Dashboard:** [https://rs-vcp-radar.apps.grok.bot](https://rs-vcp-radar.apps.grok.bot)

`free_trend_template_lite.py` in this repo checks the 8 Trend Template rules, ranks RS **within the scanned ticker list**, and prints a RISK-ON / RISK-OFF banner from QQQ and SPY vs SMA200. It does **not** compute VCP tightness scores.

The [live radar](https://rs-vcp-radar.apps.grok.bot) and the paid Full Toolkit add the 56-stock universe, **0–100 VCP tightness** scoring, walk-forward backtesting, and daily RS rotation signals.

---

## Verified Market Regime & Scan Snapshot (2026-12-18 US close)

| Index | Close | SMA200 | Status |
|-------|------:|-------:|--------|
| **QQQ** | 677.90 | 686.35 | Below SMA200 |
| **SPY** | 727.39 | 731.55 | Below SMA200 |

**Regime: RISK-OFF (100% Cash)** — watchlist only; no new breakout entries until QQQ/SPY reclaim SMA200.

- **10 / 56** US growth stocks pass all **8/8** Mark Minervini Trend Template criteria
- Top 3 setups by VCP tightness score:

| Rank | Ticker | RS Rank | VCP Score |
|-----:|--------|--------:|----------:|
| 1 | **SPOT** | 71.4 | 62.9 |
| 2 | **DUOL** | 83.9 | 51.4 |
| 3 | **PLTR** | 80.4 | 37.6 |

---

## Verified 6-Year Walk-Forward Backtest

**Window:** `2021-01-04` → `2026-12-18`  
**Execution:** Day-T close signal → Day-T+1 open  
**Costs:** 0.10% one-way fee + slippage  

### 30-Stock US Growth Universe (`Monthly_RS_Top2_Buf4`)

| Metric | Result |
|--------|--------|
| CAGR | **97.27%** |
| Total return | **+5,604.47%** |
| Max drawdown | **-47.79%** |
| Sharpe | **1.45** |
| Trade legs / year | **26.4** |
| 2022 bear market | **-13.12%** |

> **Important:** The 30-stock result above is **explicitly inflated by hindsight / survivorship bias**. Treat it as an upper-bound illustration, not a live expectation.

### 15-Stock Pre-2020 MegaCap Survivorship-Bias Control Group

| Benchmark / Strategy | CAGR | Notes |
|----------------------|-----:|-------|
| **15-Stock Pre-2020 MegaCap Control** | **39.69%** | **28.29%** under funding stress |
| Equal-weight buy-and-hold (same 15) | **30.19%** | — |
| QQQ buy-and-hold | **14.73%** | MaxDD **-35.12%**, Sharpe **0.71** |
| SPY buy-and-hold | **13.60%** | MaxDD **-24.50%**, Sharpe **0.84** |

All figures above are from the same verified 6-year walk-forward study. No other metrics are claimed.

---

## Quick Start (Free Open-Source Lite)

```bash
pip install -r requirements.txt
python3 free_trend_template_lite.py
```

Optional custom ticker list:

```bash
python3 free_trend_template_lite.py --tickers NVDA,AAPL,MSFT,META,AMZN
```

The lite script:

1. Checks **QQQ** & **SPY** vs their **200-day SMA** and prints a **RISK-ON / RISK-OFF** banner, including each index **AsOf** date  
2. Evaluates Mark Minervini’s **8-Point Trend Template** on 10 sample US stocks  
3. Ranks **RS percentile within that scanned list** (not a full-market IBD universe rank)  
4. Prints a terminal table with each ticker’s **AsOf** date (`YYYY-MM-DD`)  
5. Warns if Yahoo Finance returns a null latest `Close` and the run mixes sessions

Default sample universe: `NVDA`, `AAPL`, `MSFT`, `META`, `AMZN`, `GOOGL`, `PLTR`, `SPOT`, `DUOL`, `CRWD`.

VCP tightness scoring is **not** part of the free Lite script. Use the live radar or Full Toolkit for VCP scores.

---

## Free Lite vs Full Toolkit v1

| Feature | **Free Open-Source Lite (this repo)** | **Full Toolkit v1 ($29 one-time)** |
|---------|----------------------------------------|-------------------------------------|
| Universe | 10 sample stocks | Full **56-stock** US growth universe + custom `--tickers` CSV export |
| Minervini Trend Template | **8/8** criteria | **8/8** criteria |
| RS ranking | List-relative percentile among scanned tickers | Full-universe RS rank used by the radar / toolkit |
| Regime filter | QQQ/SPY **200-SMA** RISK-ON / RISK-OFF | Same + integrated into daily workflow |
| VCP scorer | Not included | **0–100** VCP tightness & volume dry-up scorer |
| Backtester | — | **6-year** walk-forward with fees/slippage + **survivorship-bias control** |
| RS rotation | — | Daily **RS rotation** signal generator |
| macOS UX | — | One-click `run_mac.command` |
| Docs | English README | Bilingual **EN/CN** docs |
| Updates | MIT, fork freely | Free **v1.x** updates |

---

## Get Full Toolkit v1 — $29 one-time

**Instant download (Payhip + PayPal):** [https://payhip.com/b/4wRkF](https://payhip.com/b/4wRkF)

1. Open the Payhip page and check out with **PayPal**  
2. Download `us_stock_rs_minervini_toolkit_v1.zip` instantly (~24 KB) after payment  
3. Questions? DM [@aprilzhangweb3](https://x.com/aprilzhangweb3) on X

Includes the full 56-stock scanner, VCP scorer, walk-forward backtester, RS rotation signals, macOS one-click runner, bilingual docs, and free v1.x updates.

---

## Mark Minervini 8-Point Trend Template (implemented in lite)

1. Close > SMA150 and SMA200  
2. SMA150 > SMA200  
3. SMA200 rising for ≥ 21 trading days  
4. SMA50 > SMA150 and SMA200  
5. Close > SMA50  
6. Close ≥ 30% above the 52-week low  
7. Close within 25% of the 52-week high  
8. IBD-style weighted 12-month RS percentile ≥ 70, ranked **within the scanned ticker list**

Plus the **QQQ/SPY vs SMA200** market regime gate used for RISK-ON / RISK-OFF.

---

## Disclaimer

This repository is for **education and research only**. It is **not financial advice**, not a solicitation to buy or sell any security, and not a guarantee of future performance. Backtest results (especially the 30-stock universe) can be inflated by hindsight and survivorship bias. Markets involve substantial risk of loss. You are solely responsible for your own trading decisions.

---

## License

MIT License — Copyright (c) 2026 April Zhang. See [LICENSE](LICENSE).
