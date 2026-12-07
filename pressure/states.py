"""Market-pressure states from the recorded Nifty future: price change, open-interest change, volume surge, book imbalance, per bar.

The four classic states (price direction x open-interest direction):
  LONG_BUILDUP    price up,   OI up    new buyers are entering (can sustain)
  SHORT_COVERING  price up,   OI down  shorts are closing (squeeze: tends to fade once covering ends)
  SHORT_BUILDUP   price down, OI up    new sellers are entering (can sustain)
  LONG_UNWINDING  price down, OI down  longs are exiting (liquidation: tends to fade once selling ends)
A bar only gets a state if both moves are large enough (PX_MIN_PCT, OI_MIN_PCT), otherwise NEUTRAL. VOL_RATIO compares the bar's traded volume with the mean of the previous 6 bars."""
import gzip, os
import numpy as np, pandas as pd

PX_MIN_PCT = 0.04      # a 5-minute price move of at least 0.04% of the future (about 10 Nifty points)
OI_MIN_PCT = 0.02      # open interest change of at least 0.02% (about 40 lots out of ~186,000)


def load_fut(day_dir):
    p = [f for f in os.listdir(day_dir) if f.startswith("NIFTY") and f.endswith("FUT.csv.gz")]
    if not p: return None
    d = pd.read_csv(os.path.join(day_dir, p[0])); d["t"] = pd.to_datetime(d.ts).dt.tz_localize(None)
    d = d[(d.t.dt.strftime("%H:%M") >= "09:15") & (d.t.dt.strftime("%H:%M") <= "15:30") & (d.ltp > 0)].copy()
    d["bq"] = d[[f"b{i}q" for i in range(1, 6)]].sum(axis=1); d["sq"] = d[[f"s{i}q" for i in range(1, 6)]].sum(axis=1)
    d["imb"] = (d.bq - d.sq) / (d.bq + d.sq).replace(0, np.nan)
    return d


def bars(d, freq="5min", px_min=PX_MIN_PCT, oi_min=OI_MIN_PCT):
    g = d.set_index("t").resample(freq)
    b = pd.DataFrame({"px": g.ltp.last(), "vol_cum": g.vol.last(), "oi": g.oi.last(), "imb": g.imb.mean(), "tb": (g.tot_buy_qty.last() / g.tot_sell_qty.last()), "n": g.ltp.size()}).dropna(subset=["px"])
    b["oi"] = b.oi.ffill(); b["vol_cum"] = b.vol_cum.ffill()
    b["vol"] = b.vol_cum.diff(); b["vol_ratio"] = b.vol / b.vol.shift(1).rolling(6, min_periods=3).mean()
    b["dpx_pct"] = 100 * b.px.pct_change(); b["doi_pct"] = 100 * b.oi.pct_change()
    up, dn = b.dpx_pct >= px_min, b.dpx_pct <= -px_min; oup, odn = b.doi_pct >= oi_min, b.doi_pct <= -oi_min
    b["state"] = np.select([up & oup, up & odn, dn & oup, dn & odn], ["LONG_BUILDUP", "SHORT_COVERING", "SHORT_BUILDUP", "LONG_UNWINDING"], "NEUTRAL")
    b["close_t"] = b.index + pd.Timedelta(freq)          # a bar is known only when it has closed
    return b
