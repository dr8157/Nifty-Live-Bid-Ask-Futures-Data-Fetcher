"""Hypothesis lab: each hypothesis is a pre-registered rule 'when the future shows pressure state X with volume surge, sell the at-the-money option'.
Outcomes are measured on the recorded option quotes: sell at the best bid, buy back at the best ask, net of brokerage, STT and a safety margin."""
import os, re
import numpy as np, pandas as pd
from states import bars, load_fut

LOT = 65
HYPS = [   # id, state, min vol ratio, side to sell, hold minutes.   Fixed in advance: adding one later counts as a new test in the tally.
    dict(id="P1", state="SHORT_COVERING", vr=3, sell="PE", hold=15, why="squeeze up, puts decay"),
    dict(id="P2", state="LONG_BUILDUP", vr=3, sell="PE", hold=15, why="fresh buying, puts decay"),
    dict(id="P3", state="SHORT_BUILDUP", vr=3, sell="CE", hold=15, why="fresh selling, calls decay"),
    dict(id="P4", state="LONG_UNWINDING", vr=3, sell="CE", hold=15, why="liquidation down, calls decay"),
    dict(id="P5", state="SHORT_COVERING", vr=3, sell="PE", hold=30, why="P1 with a 30 minute hold"),
    dict(id="P6", state="SHORT_COVERING", vr=2, sell="PE", hold=15, why="P1 with a lower volume bar"),
    dict(id="P7", state="SHORT_COVERING", vr=3, sell="PE", hold=15, freq="1min", why="P1 on 1-minute bars: earlier, noisier"),
    dict(id="P8", state="SHORT_BUILDUP", vr=3, sell="CE", hold=15, freq="1min", why="P3 on 1-minute bars"),
    dict(id="P9", state="SHORT_COVERING", vr=3, sell="PE", hold=15, imb_min=0.0, why="P1 only when the top-5 book leans to buyers"),
    dict(id="P10", state="SHORT_COVERING", vr=3, sell="PE", hold=15, imb_max=0.0, why="P1 only when the top-5 book leans to sellers (opposite of P9, registered together)"),
    dict(id="P11", state="SHORT_BUILDUP", vr=3, sell="CE", hold=15, imb_max=0.0, why="P3 only when the book leans to sellers"),
]
THRESH = {"5min": (0.04, 0.02), "1min": (0.02, 0.01)}      # (min price move %, min OI change %) for a bar to get a state
CONTROL = dict(id="C1", state=None, vr=0, sell="PE", hold=15, why="control: sell the ATM put at every bar close (what luck looks like)")


def option_files(day_dir):
    out = {}
    for f in os.listdir(day_dir):
        m = re.match(r"^NIFTY\w{5}(\d{5})(CE|PE)\.csv\.gz$", f)
        if m: out[(m.group(2), int(m.group(1)))] = f
    return out


def load_opts(day_dir):
    files = option_files(day_dir); o = {}
    for k, f in files.items():
        d = pd.read_csv(os.path.join(day_dir, f)); d["t"] = pd.to_datetime(d.ts).dt.tz_localize(None); o[k] = d[d.t.dt.strftime("%H:%M") >= "09:15"].reset_index(drop=True)
    return o


def quote_at(df, t, side, max_wait=120):
    """first row at or after t (within max_wait seconds): bid for a sale, ask for a purchase; falls back to ltp -/+ 0.5"""
    i = df.t.searchsorted(t)
    if i >= len(df): return None
    r = df.iloc[i]
    if (r.t - t).total_seconds() > max_wait: return None
    if side == "sell": return float(r.b1p) if r.b1p > 0 else float(r.ltp) - 0.5
    return float(r.s1p) if r.s1p > 0 else float(r.ltp) + 0.5


def atm_pair(o, t):
    best = None
    for k in sorted({k for (ty, k) in o}):
        ce, pe = o.get(("CE", k)), o.get(("PE", k))
        if ce is None or pe is None: continue
        i, j = ce.t.searchsorted(t), pe.t.searchsorted(t)
        if i >= len(ce) or j >= len(pe) or (ce.t.iloc[i] - t).total_seconds() > 120 or (pe.t.iloc[j] - t).total_seconds() > 120: continue
        diff = abs(ce.ltp.iloc[i] - pe.ltp.iloc[j])
        if best is None or diff < best[0]: best = (diff, k)
    return None if best is None else best[1]


def run_day(day_dir, hyps=HYPS + [CONTROL], freq="5min"):
    fut = load_fut(day_dir)
    if fut is None: return pd.DataFrame(), None
    B = {f: bars(fut, f, *THRESH[f]) for f in {h.get("freq", freq) for h in hyps}}; b = B[freq]; o = load_opts(day_dir); rows = []
    for h in hyps:
        for t, r in B[h.get("freq", freq)].iterrows():
            ct = r.close_t
            if ct.strftime("%H:%M") < "09:30" or ct.strftime("%H:%M") > "15:00" or (ct + pd.Timedelta(minutes=h["hold"])).strftime("%H:%M") > "15:25": continue
            if h["state"] and (r.state != h["state"] or not (r.vol_ratio >= h["vr"])): continue
            if "imb_min" in h and not (r.imb >= h["imb_min"]): continue
            if "imb_max" in h and not (r.imb <= h["imb_max"]): continue
            k = atm_pair(o, ct)
            if k is None: continue
            df = o[(h["sell"], k)]; ent = quote_at(df, ct + pd.Timedelta(seconds=10), "sell"); ex = quote_at(df, ct + pd.Timedelta(minutes=h["hold"]), "buy")
            if ent is None or ex is None or ent < 8: continue
            cost = 0.7 + 0.001 * ent                    # brokerage both ways per unit + STT on the sale
            rows.append(dict(day=os.path.basename(day_dir), hyp=h["id"], t=ct, strike=k, side=h["sell"], state=r.state, vol_ratio=r.vol_ratio, entry=ent, exit=ex, pnl_pts=ent - ex - cost))
    return pd.DataFrame(rows), b
