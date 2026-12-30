"""One pair of hours, calculated twice: with the frozen Python calculator and with SQL.

python tools/run_pair.py 6            pair 6, downloads what is missing (4 days, about 100 MB)
python tools/run_pair.py all          all 20 pairs (72 days, about 1.3 GB)
python tools/run_pair.py 6 --raw DIR  use files that are already on disk"""
import argparse, datetime as dt, pathlib, sys
import duckdb, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "frozen"), str(ROOT / "frozen" / "download")]
from stage1_calc import MIN, SIX, load, measure                                     # noqa: E402

SQL = (ROOT / "sql" / "book_change.sql").read_text(encoding="utf-8")


def with_sql(con, files, start):
    parts = " union all ".join(
        f"""select {i} * 10000000000 + rn as seq, epoch_ms("timestamp") as ms, address as account, coin, price::double as price,
                   size::double as size, case when side = 'buy' then size::double else -size::double end as qty,
                   start_position::double as start_position, order_id, crossed as taker
            from read_parquet('{f}') where coin in {SIX}""" for i, f in enumerate(files))
    con.execute(f"create or replace temp view fills as {parts}")
    cur = con.execute(SQL, {"s": start, "e": start + 5 * MIN, "w": start + 65 * MIN})
    return dict(zip([c[0] for c in cur.description], cur.fetchone()))


def day_files(raw, start):
    out = []
    for day in (start.date() - dt.timedelta(days=1), start.date()):                 # the selection needs the 24 hours before
        f = pathlib.Path(raw) / f"six_{day}.parquet" if raw else None
        if raw is None:
            from get_data import one
            f = pathlib.Path(one(str(day)) or sys.exit(f"could not download {day}"))
        out.append(f.as_posix())
    return out


def main():
    a = argparse.ArgumentParser(); a.add_argument("pair"); a.add_argument("--raw"); a = a.parse_args()
    days = pd.read_csv(ROOT / "frozen" / "stage1_days.csv", parse_dates=[1, 2, 5, 6]).query("role == 'main'").reset_index(drop=True)
    pick = days.index if a.pair == "all" else [int(a.pair)]
    con = duckdb.connect(); con.execute("set timezone='UTC'"); same = total = 0
    print(f"{'pair':>4} {'hour':6}{'start (UTC)':18}{'accounts':>9}{'book $M':>9}{'net change $M':>15}{'R, Python':>11}{'R, SQL':>9}")
    for i in pick:
        for kind in ("shock", "calm"):
            t = days.loc[i, f"{kind}_start_utc"]; start = int(t.timestamp() * 1000); files = day_files(a.raw, t)
            p, q = measure(load(con, files), start), with_sql(con, files, start)
            ok = p["accounts"] == q["accounts"] and p["traded_after"] == q["changed_position"] and abs(p["R"] - q["r"]) < 1e-9 and abs(p["dnet"] - q["net_change_usd"]) < 0.01
            same += ok; total += 1
            print(f"{i:4} {kind:6}{t:%Y-%m-%d %H:%M}  {p['accounts']:9,}{p['gross'] / 1e6:9.1f}{p['dnet'] / 1e6:15.2f}{p['R']:11.2%}{q['r']:9.2%}{'' if ok else '  DIFFERENT'}", flush=True)
    print(f"Python and SQL agree in {same} of {total} hours")


if __name__ == "__main__":
    main()
