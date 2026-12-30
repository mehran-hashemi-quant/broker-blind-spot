"""Recounts the numbers of the README and the report from data/ and compares the locked files with their SHA-256 list.

python tools/check.py"""
import hashlib, pathlib, sys
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"


def frozen():
    out = []
    for line in (ROOT / "frozen" / "MANIFEST_SHA256.txt").read_text().splitlines()[1:]:
        h, name = line.split()
        if name != "draw_days.py":                      # published as a cleaned copy, see docs/plan.md
            out.append((f"locked file {name}", hashlib.sha256((ROOT / "frozen" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == h, True))
    return out


def numbers():
    h = pd.read_csv(D / "hours.csv")
    s, c = (h[h.hour == k].set_index("pair") for k in ("shock", "calm"))
    big, x, w = pd.read_csv(D / "largest_account.csv"), s.loc[6], pd.read_csv(D / "most_extreme_hour.csv")
    med = lambda v: round(100 * float(np.median(v)), 1)
    price = w.set_index("minutes_after_news").gold_price
    weeks = [((s.r > c.r)[s.week != k].sum() >= np.ceil(0.7 * (s.week != k).sum() - 1e-9)) and s.r[s.week != k].median() >= 0.10 for k in s.week.unique()]
    one, others = w.one_account_usd.iloc[-1], w.all_others_usd.iloc[-1]
    return [
        ("pairs", len(s), 20), ("weeks", s.week.nunique(), 13),
        ("shocks up", int((s.gold_move_pct > 0).sum()), 10),
        ("condition 1: larger after the shock", int((s.r > c.r).sum()), 14),
        ("condition 2: median after the shock, %", med(s.r), 3.8), ("median calm, %", med(c.r), 1.0),
        ("condition 3: weeks that can be removed", sum(weeks), 0),
        ("condition 4: larger, without ten largest", int((s.r_without_10_largest > c.r_without_10_largest).sum()), 12),
        ("condition 4: median, without ten largest, %", med(s.r_without_10_largest), 3.1),
        ("accounts that changed, shock, %", med(s.changed_position / s.accounts), 7.8),
        ("accounts that changed, calm, %", med(c.changed_position / c.accounts), 4.2),
        ("volume of the changes, shock, %", med(s.turnover_usd / s.book_usd), 11.3),
        ("volume of the changes, calm, %", med(c.turnover_usd / c.book_usd), 2.8),
        ("smallest group after a shock", int(s.accounts.min()), 584), ("largest group after a shock", int(s.accounts.max()), 3817),
        ("shocks above 0.8%", int((s.gold_move_pct.abs() > 0.8).sum()), 3),
        ("largest account, typical hour, %", float(big.largest_account_share_of_turnover_pct.median()), 33.0),
        ("extreme hour: accounts", int(x.accounts), 1015), ("extreme hour: unchanged", int(x.accounts - x.changed_position), 846),
        ("extreme hour: change of the book, %", round(100 * x.r), 169),
        ("extreme hour: gold in five minutes, %", round(100 * (price[5] / price[0] - 1), 1), -1.5),
        ("extreme hour: net change, $M", round(x.net_change_usd / 1e6, 1), -10.4),
        ("extreme hour: one account, share of the change, %", round(100 * one / (one + others)), 92),
        ("extreme hour: all others, $M", round(others / 1e6, 1), -0.9),
        ("extreme hour: change without that account, %", round(100 * abs(others) / x.book_usd), 14),
        ("extreme hour: the two parts give the total", abs(one + others - x.net_change_usd) < 2, True),
    ]


if __name__ == "__main__":
    rows = frozen() + numbers()
    for name, got, want in rows:
        print(f"{'ok ' if got == want else 'NOT'}  {name}: {got}" + ("" if got == want else f"  (text says {want})"))
    good = sum(g == w for _, g, w in rows)
    print(f"{good} of {len(rows)} agree")
    sys.exit(0 if good == len(rows) else 1)
