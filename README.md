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

## Unverified - please read
This was developed against a local mock of the Groww API (the self-test passes), **not yet against your live account**. Three things were deliberately left to be confirmed on the first live run:
1. **How many depth levels the quote returns.** Groww's docs show one level per side in the quote; the streaming feed has five. The `--probe` command prints the real number.
   If only one level comes back, the next step is to add the streaming feed (5 levels) - tell the person maintaining this before starting a long run.
2. **The option-chain snapshot endpoint path** was written from memory. It switches itself off after 4 failures; the quotes keep recording.
3. **Token file location** (`/opt/risk-guard/state/token.live.json`) is taken from the risk guard's code. Change `--token-file` if yours differs.

Field names (`last_price`, `total_buy_quantity`, `open_interest`, ...) follow Groww's published quote documentation; `_first_<symbol>.json` shows what actually came back.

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
| `deploy/flow-push.service`, `deploy/flow-push.timer` | systemd timer that runs the upload automatically |

*Research tool only. Nothing here is investment advice, and it does not trade.*
