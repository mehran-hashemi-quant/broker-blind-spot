# The locked plan, in English

The original is in Persian: [`frozen/Plan_Broker_Blind_Spot.md`](../frozen/Plan_Broker_Blind_Spot.md), locked on 29 December 2026, 20:46 UTC, before the test days were downloaded.
This is a translation of the parts that decide the result. If the two differ, the original counts. [Back to the summary](../README.md)

## Question

After a price shock, how much does the client book change, and how far is a stress test with fixed positions from what really happened?

## Test days, chosen from prices only

- 20 pairs of a shock hour and a calm hour on 40 different days, 10 shocks up and 10 down, in 13 weeks. Three reserve pairs.
- **Shock:** gold moves at least 0.5% in one five-minute candle. S is the start of the candle, E its end. Each shock must also be visible on a second gold market.
- **Calm twin:** same weekday and same time, one to four weeks away, on a day without any shock.
- **Check on the exchange's own price before any account is calculated:** the shock must move at least 0.3% in the same direction, and the calm day may have no five-minute move of 0.3% from
  two hours before to two hours after. A pair that fails is replaced by the next reserve pair. With fewer than 18 pairs the result is "unclear".

## Client-like accounts

Chosen only with the trades of the 24 hours before S:

- **Group A, the main group:** over six markets, at least half of the volume takes liquidity, at most 50 orders, and at least one gold trade. The last condition makes the gold position of every member known,
  including those who do nothing afterwards.
- Groups B (orders sent through an app) and C (less than $100,000 traded) are parts of A and only a sensitivity check.

## Main number

For every account in group A, q is its gold position in ounces (long positive, short negative). P is the last gold price before E and stays fixed.

```
net change   ΔN = P × | Σ q(E+60 min) − Σ q(E) |
book         G  = P × Σ |q(E)|
R = ΔN / G
```

If one client buys 50 and another sells 50, ΔN is zero. If G is zero, the pair does not count as a win.

## Passing needs all four

1. R after the shock is larger than R of the calm hour in at least 15 of 20 pairs (for another number of pairs: 75%, rounded up).
2. The median R after the shock is at least 10%.
3. With any single week removed, at least 70% of the remaining pairs still win and the median stays at 10% or more.
4. Without the ten accounts with the largest position at E or at E+60, conditions 1 and 2 hold again.

15 of 20 is a decision rule, not a statistical proof, because the days may not be fully independent.
**If it does not pass:** "not enough evidence", and the next stages are not run. That does not prove that a fixed book is good enough.

## Later stages, only after a pass

Separate the changes into forced closures, stop-losses, take-profits and the rest. Then forecast the change on days from 24 July to 17 November 2026 and test a hedge. **Not run.** Those days are still unopened.

## Files

| File | |
|---|---|
| `frozen/MANIFEST_SHA256.txt` | SHA-256 of all seven locked files |
| `frozen/stage1_days.csv` | The 20 pairs and 3 reserves |
| `frozen/stage1_calc.py`, `frozen/test_calc.py` | Calculator and its 10 tests |
| `frozen/download/` | Download script and list of the 72 days |
| `tools/draw_days.py` | How the days were drawn. The locked copy holds file paths of my own computer, so this is a cleaned copy. It gives the same `stage1_days.csv`, byte for byte |
