# Nifty Live Bid/Ask & Futures Data Fetcher (order-flow recorder)

A small, **read-only** program that runs on your VPS during market hours and writes down, every few seconds, what the Nifty market looks like *right now*:
who is waiting to buy, who is waiting to sell, and how much. Groww does not provide this for past days, so the only way to ever study it is to record it live,
day after day. This repo is that recorder.

## Why it exists (plain English)
A price chart only shows what already happened. When a Nifty candle reverses, the chart cannot tell you *why*. The "why" is usually in the **order book**:
- **Bid / ask depth** - how many lots are queued to buy (bids) versus to sell (asks) at the best prices.
- **Total buy vs total sell quantity** - the overall weight of waiting orders on each side.
- **Open interest (OI) and volume** - whether new positions are being built or old ones closed, and how much traded.
- **Implied volatility (IV)** of the options - how nervous the market is.

If selling pressure builds in the order book *before* a rally turns down, that is something we could trade on. We could not test it, because past order-book data is not
available from Groww. After 4-6 weeks of this recorder running, we will have enough to test it properly (see "What we will do with the data").

## What it records
Trading days, about 09:15 - 15:30 India time:

| What | How often |
|---|---|
| Nifty current-month **future** | every 3 seconds |
| **At-the-money call and put** of the nearest weekly expiry | every 6 seconds |
| Strikes **+-1** from at-the-money (calls and puts) | every 10 seconds |
| Strikes **+-2 and +-3** (calls and puts) | every 30 seconds |
| **Option-chain snapshot** (OI by strike) | every 60 seconds *(optional - see "Unverified")* |

The set of strikes re-centres automatically as Nifty moves. Each row has: last price, volume, OI, OI change for the day, total buy quantity, total sell quantity, best bid/ask and their
quantities, last trade size and time, average price, implied volatility and **up to 5 price levels of depth on each side**.
Output: `data/flow/<date>/<symbol>.csv.gz` (about 2 MB per day compressed) plus `_first_<symbol>.json` (the first raw reply, kept so field names can be checked).

## What FUT price, OI and volume tell you
Each bar of the Nifty future gets one of four states from the direction of price and open interest. A bar only gets a state if price moved at least 0.04% and OI at least 0.02% (5-minute bars; 0.02% and 0.01% for 1-minute bars), otherwise it is NEUTRAL.

| FUT price | OI | State | What it means | Option-selling bias the lab tests |
|---|---|---|---|---|
| Up | Up | LONG_BUILDUP | new buyers entering, can sustain | sell puts |
| Up | Down | SHORT_COVERING | shorts closing, a squeeze that tends to fade when covering ends | sell puts |
| Down | Up | SHORT_BUILDUP | new sellers entering, can sustain | sell calls |
| Down | Down | LONG_UNWINDING | longs exiting, liquidation that tends to fade | sell calls |

Confirmations: a **volume surge** (the bar's volume against the mean of the previous 6 bars, 3x or more), **book imbalance** (top-5 bid quantity against ask quantity), the **total buy/sell quantity ratio**, and **strike-level OI** (writing = OI up while that option's premium falls).
A state is only known when its bar has closed, so it confirms a move after it has started, not before. On 7 Dec the 14:45 bar read NEUTRAL; the first signal was SHORT_COVERING at the 14:50 close with 10.6x volume.
These are hypotheses, not trading rules. The lab (below) tests them nightly against a control, and on 18 months of earlier history no state paid after costs when selling at-the-money options on its own.

## Safety - it cannot hurt your account or your risk guard
- **GET requests only.** It never places, modifies or cancels an order. There is no order code in it.
- **It never logs in for itself.** It re-uses the access token your risk guard already saved (`/opt/risk-guard/state/token.live.json`), read-only, and never deletes or creates one,
  so it cannot cause token limits or knock the risk guard out. If the token file is missing or old, the recorder simply waits.
- **Rate-capped.** Groww allows 300 live-data calls per minute in total (shared with the risk guard's price reads). The recorder caps itself at **100 per minute**,
  backs off for 20 seconds on any "429 too many requests", and slows itself down afterwards.
- **Easy off switch:** `systemctl stop groww-flow-recorder`. The risk guard is a separate service and is unaffected.
- It knows market holidays (no trades today -> it skips the day) and writes `health.json` every 30 seconds.

## Install on the VPS (as root) - always on, uploads to GitHub by itself
```bash
git clone https://github.com/dr8157/Nifty-Live-Bid-Ask-Futures-Data-Fetcher.git /root/flow-src
cd /root/flow-src && bash deploy/install.sh
```
The installer: copies the files, runs the self-test, installs and starts the recorder service (starts on boot, restarts if it crashes) and a **systemd timer** that uploads to GitHub
(weekdays 15:45 and 18:00, plus an 08:00 catch-up, and it also catches up after any VPS downtime), and creates a GitHub push key.
**The first run stops once** and prints a public key: add it in GitHub -> this repo -> Settings -> *Deploy keys* -> *Add deploy key* (tick **Allow write access**), then run `bash deploy/install.sh` again. That is the only manual step, ever.

Then, **during market hours once**, check the real Groww field names and depth (3 calls):
```bash
runuser -u riskguard -- python3 -I /opt/risk-recorder/groww_flow_recorder.py --out /opt/risk-recorder/data/flow --probe
```
Only the finished days are uploaded (`data/flow/<date>/*.csv.gz`); the day in progress stays on the VPS until it closes. If GitHub is unreachable the data stays safe on the VPS and goes up at the next timer run.

**Check it is alive:** `systemctl status groww-flow-recorder`, `systemctl list-timers flow-push.timer`, `cat /opt/risk-recorder/data/flow/health.json` (calls, errors, rate-limit hits, seconds since the last successful call) and `journalctl -u groww-flow-recorder -n 20`.
**Update it:** `cd /root/flow-src && git pull && bash deploy/install.sh`. **Upload by hand:** `/opt/risk-recorder/push_flow.sh`. **Upload log:** `journalctl -u flow-push -n 20`.

## Settings (all optional; defaults are fine)
`--underlyings NIFTY,SENSEX` (add Sensex), `--strikes 3` (strikes each side), `--rate-per-min 100`, `--fut-every 3`, `--atm-every 6`, `--near-every 10`, `--far-every 30`,
`--no-chain` (skip the chain snapshots), `--token-file PATH`, `--out PATH`.

## Verified on the live account (5 Dec 2026 probe)
- The quote returns **5 depth levels per side** (price, quantity and `orderCount`), `total_buy_quantity`, `total_sell_quantity`, open interest and OI change - everything the study needs.
- `last_trade_time` arrives in **epoch seconds** (the docs say milliseconds); the recorder accepts both. Column `last_trade_epoch` stores it raw.
- With the market closed the depth levels are zeros and bid/ask/average price are null - expected; they fill during market hours (first check: Monday 7 Dec).
- Index and option quotes work the same way. Index-future `implied_volatility` is null (options carry IV).

## Verified in market hours (7 Dec 2026, first full day)
- Depth fills during market hours: 5 levels each side with price, quantity and order count. The future produced about 2,000 rows (a snapshot roughly every 10 seconds on a busy day), each option about 420 rows (about every 36 seconds, slower than the settings above because of the rate cap).
- The option-chain snapshot endpoint works: 385 snapshots (about one a minute), each with OI, volume, LTP and greeks by strike. It has no depth.
- Strikes that were at-the-money earlier in the day stay as files, so by the close 12 call and 12 put files existed.

## What it does NOT record
- **Only the front-month future and the nearest weekly expiry** (7 strikes either side of at-the-money is the maximum at any moment, +-3 steps). Next-week and monthly options, Bank Nifty, Sensex (unless `--underlyings`), heavyweight stocks, FII/DII flows are not captured.
- **Depth beyond 5 levels**: not offered by the Groww feed.
- **Order add/cancel events and a true tick-by-tick tape**: only snapshots (seconds apart), so quick spoof-and-pull moves and exact trade-by-trade volume are invisible. A volume profile can only be approximated from volume changes against price.

## What we will do with the data
Once 4-6 weeks have been collected, we test on the recorded days whether, just before the exhaustion-candle setup reverses (a red 15-minute candle above VWAP and EMA 5, entry on the break of its low),
there is measurable selling pressure that the candle chart does not show:
- bid quantity vs offer quantity (order-book imbalance) and how fast the bid side thins out;
- total sell quantity vs total buy quantity building up;
- falling bid depth while price is still rising (buyers pulling away);
- OI change by strike (call writing above the market, put unwinding below it) from the option-chain snapshots;
- IV change on the at-the-money options.

Earlier tests on candle volume and futures OI alone (2026, 378 signals) found no reliable relationship, which is why real order-book data is needed. The result will be reported honestly
either way; a feature only becomes a trading rule if it also holds on days it was not fitted on.

## Files
| File | Purpose |
|---|---|
| `groww_flow_recorder.py` | the recorder (Python standard library only; `--selftest`, `--probe`) |
| `deploy/groww-flow-recorder.service` | systemd unit (runs as the `riskguard` user, restarts on failure) |
| `deploy/install.sh` | one-shot installer / updater |
| `deploy/push_flow.sh` | copies finished days into a clone of this repo and pushes (retries, catches up) |
| `deploy/flow-push.service`, `deploy/flow-push.timer` | systemd timer that runs the upload automatically (weekdays 15:45, 18:00, morning catch-up) |
| `pressure/` | the pressure lab: bar states, features, hypotheses P1-P21 and the nightly scoreboard (see below) |
| `reports/` | `latest.md`, `scoreboard.json` and `features/<day>.csv`, rewritten by the nightly workflow |
| `.github/workflows/pressure.yml` | runs the lab whenever new data lands in `data/flow/` |

*Research tool only. Nothing here is investment advice, and it does not trade.*

## Pressure lab (`pressure/`)
Classifies each 5-min / 1-min FUT bar as LONG_BUILDUP, SHORT_COVERING, SHORT_BUILDUP or LONG_UNWINDING (price x OI) with a volume ratio, then paper-trades pre-registered option-selling hypotheses (P1-P8) against a control (C1). Run `python3 pressure/nightly.py`; results in `reports/latest.md` and `reports/scoreboard.json`. A hypothesis is PROMISING only after 30+ trades, a t-stat above a bar that rises with the number of hypotheses tested, and both halves positive. Until then it reads COLLECTING.

### Extra features (`pressure/features.py`), written per bar to `reports/features/<day>.csv`
`oip` strike-level option-OI pressure (writing = OI up and premium down, within 250 points of the future), `va` position against the developing volume profile (built from volume changes against price, not a true tape), `dskew` order-book intent from successive top-5 snapshots (added vs pulled quantity). Snapshots are ~10 s apart and only 5 levels are visible, so quick add-and-cancel is invisible and `dskew` is noisy. Join the csv to another strategy's entry times to test whether a state improves it.
