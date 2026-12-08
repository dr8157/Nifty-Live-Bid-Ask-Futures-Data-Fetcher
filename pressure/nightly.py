"""Re-test every hypothesis on all recorded days and write reports/scoreboard.json and reports/latest.md.   python3 pressure/nightly.py [data/flow]"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import HYPS, CONTROL, LOT, run_day

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def verdict(g, n_tests):
    n = len(g)
    if n < 30: return "COLLECTING"
    t = g.pnl_pts.mean() / (g.pnl_pts.std(ddof=1) / np.sqrt(n)) if g.pnl_pts.std(ddof=1) > 0 else 0.0
    thr = 2.0 + 0.25 * np.log2(max(1, n_tests))            # stricter bar the more hypotheses are on the board
    half = np.array_split(g.sort_values("t").pnl_pts.values, 2)
    if t >= thr and all(h.mean() > 0 for h in half): return "PROMISING"
    if t <= -2.0: return "REJECTED (loses)"
    return "NO EDGE YET"


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "flow")
    days = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))); allr, daily = [], []
    for d in days:
        r, b = run_day(os.path.join(base, d))
        if len(r): allr.append(r)
        if b is not None:
            daily.append((d, b)); os.makedirs(os.path.join(ROOT, "reports", "features"), exist_ok=True)
            b[["close_t", "px", "dpx_pct", "doi_pct", "vol_ratio", "state", "imb", "oip", "va", "dskew"]].to_csv(os.path.join(ROOT, "reports", "features", f"{d}.csv"), index=False)   # overlay these on any other strategy's entries
    R = pd.concat(allr, ignore_index=True) if allr else pd.DataFrame(columns=["hyp", "pnl_pts", "t", "day"])
    n_tests = len(HYPS) + 1; score = []
    for h in HYPS + [CONTROL]:
        g = R[R.hyp == h["id"]]
        row = dict(id=h["id"], rule=f"{h['state'] or 'ANY'} + vol>={h['vr']}x ({h.get('freq', '5min')} bars)" + "".join(f" + {k}={h[k]}" for k in ("imb_min", "imb_max", "oip_min", "oip_max", "va", "dskew_min", "dskew_max") if k in h) + f" -> sell ATM {h['sell']}, hold {h['hold']}m", why=h["why"], n=int(len(g)), days=int(g.day.nunique()) if len(g) else 0)
        if len(g): row.update(win_pct=round(100 * (g.pnl_pts > 0).mean(), 1), avg_pts=round(g.pnl_pts.mean(), 2), avg_rs_per_lot=round(g.pnl_pts.mean() * LOT), sum_rs_per_lot=round(g.pnl_pts.sum() * LOT), worst_pts=round(g.pnl_pts.min(), 1))
        row["verdict"] = verdict(g, n_tests) if len(g) else "COLLECTING"; score.append(row)
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    json.dump(dict(days=days, tests_on_board=n_tests, scoreboard=score), open(os.path.join(ROOT, "reports", "scoreboard.json"), "w"), indent=1)
    L = [f"# Pressure lab, {len(days)} recorded day(s): {', '.join(days)}", "", "| id | rule | n | days | win % | avg pts | avg Rs/lot | verdict |", "|---|---|---|---|---|---|---|---|"]
    for s in score: L.append(f"| {s['id']} | {s['rule']} | {s['n']} | {s['days']} | {s.get('win_pct', '')} | {s.get('avg_pts', '')} | {s.get('avg_rs_per_lot', '')} | {s['verdict']} |")
    L += ["", "PROMISING needs at least 30 trades, a t-statistic above a bar that rises with the number of hypotheses on the board, and a positive result in both halves. Nothing here is a trading signal until it earns PROMISING over many days.", ""]
    for d, b in daily[-1:]:
        L += [f"## Futures pressure states on {d} (5-minute bars)", "", "| bar close | price | d px % | d OI % | vol x | state | book imb | strike-OI | profile | book intent |", "|---|---|---|---|---|---|---|---|---|---|"]
        for t, r in b.iterrows():
            if "13:30" <= r.close_t.strftime("%H:%M") <= "15:30": L.append(f"| {r.close_t:%H:%M} | {r.px:.1f} | {r.dpx_pct:+.2f} | {r.doi_pct:+.3f} | {r.vol_ratio:.1f} | {r.state} | {r.imb:+.2f} | {r.oip:+.2f} | {r.va} | {r.dskew:+.2f} |")
    open(os.path.join(ROOT, "reports", "latest.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
