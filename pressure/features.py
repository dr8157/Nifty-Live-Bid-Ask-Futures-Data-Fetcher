"""Extra per-bar features, all built only from data known at the bar close:
  oip     strike-level option-OI pressure: +1 = put writing dominates near the money (supports price), -1 = call writing dominates.
          A rise in a strike's OI only counts as WRITING when that option's premium fell over the bar; if the premium rose it is buying.
  va      where price sits against the developing volume profile (value area = 70% of the volume traded so far): ABOVE / INSIDE / BELOW.
  dskew   order-book intent from successive top-5 snapshots: quantity ADDED to the bid minus PULLED from the bid, against the same on the ask.
          A removal counts as 'pulled' only if price did not trade down to (bids) or up to (asks) that level, otherwise it was 'executed'.
Limits: snapshots are ~10 s apart (option files ~36 s), only 5 levels are visible, and a quick add-and-cancel between two snapshots is invisible."""
import numpy as np, pandas as pd

NEAR = 250        # option strikes within +-250 points of the future count as 'near the money'
BUCKET = 5        # volume profile price bucket, in Nifty points


def _at(df, t, col):
    i = df.t.searchsorted(t, side="right") - 1
    return float(df[col].iloc[i]) if i >= 0 else np.nan


def strike_oi(o, fut_px, edges):
    """o: {(CE|PE, strike): df}.  returns Series oip aligned to bar close times in edges (list of (t0, t1, px))."""
    out = []
    for t0, t1, px in edges:
        w = {"CE": 0.0, "PE": 0.0}
        for (side, k), df in o.items():
            if abs(k - px) > NEAR: continue
            d_oi = _at(df, t1, "oi") - _at(df, t0, "oi"); d_pr = _at(df, t1, "ltp") - _at(df, t0, "ltp")
            if np.isfinite(d_oi) and np.isfinite(d_pr) and d_oi > 0 and d_pr < 0: w[side] += d_oi      # OI up and premium down = writing
        tot = w["CE"] + w["PE"]
        out.append((w["PE"] - w["CE"]) / tot if tot > 0 else np.nan)
    return np.array(out)


def volume_profile_pos(fut, closes, min_minutes=30):
    d = fut[["t", "ltp", "vol"]].copy(); d["dv"] = d.vol.diff().clip(lower=0).fillna(0); d["bk"] = (d.ltp / BUCKET).round() * BUCKET
    res = []; start = d.t.iloc[0]
    for ct in closes:
        s = d[d.t <= ct]
        if (ct - start).total_seconds() < 60 * min_minutes or s.dv.sum() <= 0: res.append("NA"); continue
        prof = s.groupby("bk").dv.sum().sort_index(); poc = prof.idxmax(); tot = prof.sum(); lo = hi = poc; acc = prof[poc]; ks = list(prof.index)
        i = ks.index(poc); a = b = i
        while acc < 0.7 * tot and (a > 0 or b < len(ks) - 1):
            up = prof[ks[b + 1]] if b < len(ks) - 1 else -1; dn = prof[ks[a - 1]] if a > 0 else -1
            if up >= dn: b += 1; acc += up
            else: a -= 1; acc += dn
        val, vah = ks[a], ks[b]; px = s.ltp.iloc[-1]
        res.append("ABOVE" if px > vah + BUCKET / 2 else "BELOW" if px < val - BUCKET / 2 else "INSIDE")
    return np.array(res)


def depth_skew(fut, edges):
    P = fut[[f"b{i}p" for i in range(1, 6)]].values; Q = fut[[f"b{i}q" for i in range(1, 6)]].values
    AP = fut[[f"s{i}p" for i in range(1, 6)]].values; AQ = fut[[f"s{i}q" for i in range(1, 6)]].values
    L = fut.ltp.values; T = fut.t.values; n = len(fut); bid = np.zeros(n); ask = np.zeros(n); tot = np.zeros(n)
    for i in range(1, n):
        for side in (0, 1):
            p0, q0, p1, q1 = (P[i - 1], Q[i - 1], P[i], Q[i]) if side == 0 else (AP[i - 1], AQ[i - 1], AP[i], AQ[i])
            m0 = {float(p): float(q) for p, q in zip(p0, q0) if p > 0}; net = 0.0
            for p, q in zip(p1, q1):
                if p <= 0 or p not in m0: continue
                dq = q - m0[p]
                if dq > 0: net += dq                                              # added
                elif dq < 0:
                    traded = (L[i] <= p) if side == 0 else (L[i] >= p)
                    if not traded: net += dq                                       # pulled without price reaching it
                    tot[i] += abs(dq)
            tot[i] += max(net, 0)
            if side == 0: bid[i] = net
            else: ask[i] = net
    s = pd.DataFrame({"t": fut.t.values, "bid": bid, "ask": ask, "tot": tot})
    out = []
    for t0, t1, _ in edges:
        w = s[(s.t > t0) & (s.t <= t1)]; den = w.bid.abs().sum() + w.ask.abs().sum()
        out.append((w.bid.sum() - w.ask.sum()) / den if den > 0 else np.nan)
    return np.array(out)


def add_features(b, fut, o):
    """b: bars frame (index = bar open, close_t). returns b with oip, va, dskew columns."""
    freq = b.close_t.iloc[0] - b.index[0]
    edges = [(i, c, p) for i, c, p in zip(b.index, b.close_t, b.px)]
    b = b.copy(); b["oip"] = strike_oi(o, None, edges); b["va"] = volume_profile_pos(fut, list(b.close_t)); b["dskew"] = depth_skew(fut, edges)
    return b
