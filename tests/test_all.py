import pathlib, re, subprocess, sys
import duckdb, numpy as np, pandas as pd, pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "frozen"), str(ROOT / "tools")]
from stage1_calc import GOLD, MIN, measure                                           # noqa: E402
import check                                                                         # noqa: E402

SQL = (ROOT / "sql" / "book_change.sql").read_text(encoding="utf-8")
S = 10**12 // (5 * MIN) * (5 * MIN)


def sql(f):
    con = duckdb.connect()
    con.register("t", f.assign(seq=range(len(f))))
    con.execute("create view fills as select seq, ms, a as account, coin, p as price, s as size, q as qty, sp as start_position, oid as order_id, cr as taker from t")
    cur = con.execute(SQL, {"s": S, "e": S + 5 * MIN, "w": S + 65 * MIN})
    return dict(zip([c[0] for c in cur.description], cur.fetchone()))


def market(seed, accounts=60, n=3000):
    """Random trades of a made-up market: two products, makers and takers, silent and very busy accounts."""
    r = np.random.default_rng(seed); pos = {}; rows = []
    ms = np.sort(r.integers(S - 25 * 60 * MIN, S + 90 * MIN, n)); taker = r.random(accounts)
    who = r.choice(accounts, n, p=r.dirichlet(np.full(accounts, 0.4)))
    for i, (t, a) in enumerate(zip(ms, who)):
        coin = GOLD if r.random() < 0.6 else "xyz:SILVER"; q = float(r.integers(1, 40)) * r.choice([-1, 1]); sp = pos.get((a, coin), 0.0)
        rows.append((int(t), f"account {a}", coin, 4000 + r.normal(0, 5), abs(q), sp, q, i // int(r.integers(1, 4)), bool(r.random() < taker[a]), False, False)); pos[a, coin] = sp + q
    return pd.DataFrame(rows, columns=["ms", "a", "coin", "p", "s", "sp", "q", "oid", "cr", "app", "liq"])


@pytest.mark.parametrize("seed", range(20))
def test_sql_equals_python(seed):
    f = market(seed); p, q = measure(f, S), sql(f)
    assert p["accounts"] == q["accounts"] > 0
    assert p["open_accounts"] == q["with_position"] and p["traded_after"] == q["changed_position"]
    for a, b in (("gross", "gross_usd"), ("net0", "net_before_usd"), ("dnet", "net_change_usd"), ("turnover", "turnover_usd"), ("R", "r")):
        assert p[a] == pytest.approx(q[b], rel=1e-9, abs=1e-6)


def test_locked_calculator_still_passes_its_own_tests():
    out = subprocess.run([sys.executable, "test_calc.py"], cwd=ROOT / "frozen", capture_output=True, text=True)
    assert out.returncode == 0 and "10 tests passed" in out.stdout


def test_locked_files_are_unchanged():
    assert all(ok for _, ok, _ in check.frozen())


def test_numbers_in_the_text():
    assert [(n, g) for n, g, w in check.numbers() if g != w] == []


def test_no_account_address_anywhere():
    for f in ROOT.rglob("*"):
        if f.suffix in {".md", ".csv", ".py", ".sql", ".txt"}:
            assert not re.search(r"0x[0-9a-fA-F]{8,}", f.read_text(encoding="utf-8")), f
