"""How the 20 shock hours and their calm twins were drawn. PRICES ONLY: no account data is read here.

This is the frozen script with two changes: file paths are arguments, and the layout is easier to read.
The price input is one-minute gold prices of a broker feed and of a second gold market. Those files are not mine to publish,
so this script is here to be read. Its result, frozen/stage1_days.csv, is the input of everything else.

python tools/draw_days.py gold_m1.pkl second_market_m1.pkl 2026-03-12 days.csv"""
import sys
import numpy as np, pandas as pd

SEEN = {pd.Timestamp("2026-05-05")}                     # opened earlier to learn the file format, so never a test day
END = pd.Timestamp("2026-07-24")


def five(x):
    f, n = x.resample("5min").last(), x.resample("5min").count()
    return f.where(n >= 4)                              # at least 4 of 5 minutes present


def main(gold, second, start, out):
    start = pd.Timestamp(start)
    s, b = (pd.read_pickle(f) for f in (gold, second))
    s, b = (x[~x.index.duplicated()].sort_index() for x in (s, b))
    f5, b5 = five(s), five(b)
    r, rb = (f5 / f5.shift(1) - 1) * 1e4, (b5 / b5.shift(1) - 1) * 1e4        # bar t: move from t to t + 5 minutes
    r = r[start - pd.Timedelta("30D"):END]

    def complete(t, h=2):
        w = r[t - pd.Timedelta(hours=h):t + pd.Timedelta(hours=h)]
        return len(w) == 2 * h * 12 + 1 and w.notna().all()

    events, last = [], None                             # a shock: 0.5% or more in five minutes, none in the 4 hours before
    for t, v in r[r.abs() >= 50].items():
        if t >= start and (last is None or t - last >= pd.Timedelta("4h")):
            events.append((t, v))
        last = t
    e = pd.DataFrame(events, columns=["shock_start", "move_bp"])
    e["other_bp"] = e.shock_start.map(rb)
    e["ok2"] = (np.sign(e.other_bp) == np.sign(e.move_bp)) & (e.other_bp.abs() >= 30)      # seen on a second market too
    e["full"] = e.shock_start.map(complete)
    h = e.shock_start.dt.hour * 60 + e.shock_start.dt.minute
    e["h"] = (h <= 22 * 60 + 50) & (e.shock_start.dt.dayofweek < 5)
    e = e[e.ok2 & e.full & e.h & ~e.shock_start.dt.normalize().isin(SEEN)].drop_duplicates(subset=["shock_start"])
    e["day"] = e.shock_start.dt.normalize()
    e = e.drop_duplicates("day")
    shock_days = SEEN | set(pd.to_datetime([t.normalize() for t in r[r.abs() >= 50].index]))

    def twins(t):                                       # same weekday and hour, 1 to 4 weeks away, a day without any shock
        for k in (-7, 7, -14, 14, -21, 21, -28, 28):
            c = t + pd.Timedelta(days=k)
            if c < start or c >= END or c.normalize() in shock_days or not complete(c):
                continue
            if r[c - pd.Timedelta("2h"):c + pd.Timedelta("2h")].abs().max() < 30:
                yield c

    rng, used, rows, m5 = np.random.default_rng(20261230), set(), [], pd.Timedelta("5min")
    for i in rng.permutation(len(e)):
        x = e.iloc[i]
        if x.day in used:
            continue
        c = next((c for c in twins(x.shock_start) if c.normalize() not in used), None)
        if c is None:
            continue
        used |= {x.day, c.normalize()}
        rows.append((x.shock_start, x.shock_start + m5, round(x.move_bp), round(x.other_bp), c, c + m5))
    o = pd.DataFrame(rows, columns=["shock_start_utc", "shock_end_utc", "move_bp", "second_market_bp", "calm_start_utc", "calm_end_utc"])
    o.insert(0, "role", ["main" if i < 20 else "reserve" for i in range(len(o))])
    o.to_csv(out, index=False)


if __name__ == "__main__":
    main(*sys.argv[1:5])
