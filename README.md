![Broker Blind Spot: a crowd on one side of a seesaw, one golden figure outweighs them](cover.jpg)

# Broker Blind Spot

**Gold jumps. A thousand clients can close, add or turn around. One hour later, how different is the book of whoever is on the other side?**

The simplest stress test keeps the client positions as they are and moves the price. I wanted to know how wrong that is, so I measured it:
20 gold shocks, the same hour on 20 calm days, and every trade of those hours from a public archive.

| | |
|---|---|
| **The typical shock** | The net client position in gold changed by **3.8%** of the book. My bar, set before looking, was 10%. **The idea did not pass** |
| **Why so little** | Clients traded **four times** as much as on a calm day, but most of it cancelled out |
| **The exception** | In one hour the net position changed by **169%** of the book. **One account out of 1,015** made 92% of that change |

![The most extreme hour: one account sells $9.5M in two minutes, 1,014 others together 0.9M](images/extreme_hour.png)

It was a Fed day. Gold fell 1.5% in five minutes. When the news came, this account had **no gold position at all**, so a list of the biggest
positions at that moment would not have shown it. That same morning it had been short $9.4M and had closed everything about two hours before the news.

## The test

Four conditions, written down and locked before the data of the test days was downloaded. All four had to hold. **None did.**

| Condition | Needed | Result |
|---|---:|---:|
| The book changes more after a shock than in the calm twin hour | 15 of 20 | 14 of 20 |
| Typical (median) net change after a shock | 10% | 3.8% |
| Still true when any single week is removed | every week | no week |
| Still true without the ten largest accounts | 15 of 20, 10% | 12 of 20, 3.1% |

![All 20 pairs: net change after a shock against the same hour of a calm day](images/pairs.png)

So for a typical hour, I found no evidence that keeping the positions fixed is a serious error. That does not prove a fixed book is always good enough,
and the extreme hour shows why.

The main calculation ran once. No threshold, day or group was changed afterwards. The later stages of the plan, a forecast and a hedge, depended on
this result, so they were not run.

## Why the book hardly moves

![Accounts that changed, volume traded, and what is left after buys and sells cancel](images/crowd.png)

After a shock almost twice as many accounts change their position, and they trade four times the usual volume. Some buy, some sell, and most of it
disappears in the sum. A busy order screen is not the same thing as a change of risk.

What does not cancel is size in one hand:

![Share of the largest account in each of the 20 hours](images/largest_account.png)

## What a dealing desk can check on its own clients

These points come from looking at the 20 hours after the test. They are questions for the next study, not proven rules.

1. **Look at the net change, not at the activity.** In these hours the two were very different.
2. **Keep yesterday's biggest position next to today's.** The account in the extreme hour showed zero in the current list and $9.4M in the list of the last 24 hours.
3. **Measure the share of the largest client** in each past shock. Here it was 33% in the typical hour and 80% in the extreme one.

The [SQL](sql/book_change.sql) needs one table with account, time, price, signed size and the position before each trade. It can run inside the firm, on its own data.

## How it was done

```mermaid
flowchart LR
    P[Gold prices only] --> D[Draw 20 shock hours<br>and 20 calm twins]
    D --> L[Lock plan, days and code<br>with SHA-256]
    L --> A[Download 72 days<br>93.8M trade records]
    A --> C[Check every file<br>and every position chain]
    C --> R[Run once]
    R --> S[Repeat in SQL:<br>40 of 40 hours equal]
```

- **Client-like account:** in the 24 hours before the shock, at least half of its volume takes liquidity, it has at most 50 orders, and it traded gold. 584 to 3,817 accounts per shock.
- **Net change:** all their gold positions one hour after the five-minute move, minus all positions at its end, at one fixed price, divided by the size of the book.
- **Checks:** 3,797,757 links between one gold trade of an account and its next one: no break. In every market and on every day, buys equal sells.
- **Two calculations:** the locked Python version and a separate SQL version give the same accounts, the same dollars and the same percentage in all 40 hours.

More: [full report with all 20 pairs](docs/report.md) · [the locked plan in English](docs/plan.md)

## Run it

```bash
pip install -r requirements.txt
python tools/check.py            # recounts the numbers on this page from data/
python tools/run_pair.py 6       # downloads 4 days and calculates the extreme hour twice: Python and SQL
python -m pytest -q              # tests, no download needed
```

```text
pair hour  start (UTC)        accounts  book $M  net change $M  R, Python   R, SQL
   6 shock 2026-06-17 18:00      1,015      6.2         -10.43    169.11%  169.11%
   6 calm  2026-05-27 18:00      1,145      9.6          -0.05      0.49%    0.49%
Python and SQL agree in 2 of 2 hours
```

| Folder | Content |
|---|---|
| `frozen/` | The locked files, unchanged, with their SHA-256 list |
| `sql/` | The second calculation, with comments |
| `data/` | Results per hour, without any account address |
| `tools/` | Run a pair, recount the numbers, how the days were drawn |
| `docs/` | Full report and plan |

## Limits

- These are accounts on a public exchange (gold perpetual on Hyperliquid), not clients of a CFD broker. The method carries over; the numbers may not.
- Three of the 20 shocks were larger than 0.8%. The study says little about a crash.
- An account with no gold trade in the 24 hours before the shock is not in the group.
- One exchange, March to July 2026. An account may hold the opposite position somewhere else.

## Data and licence

Trades: [Hyperliquid Reservoir](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir) by [Hydromancer](https://hydromancer.xyz), CC BY 4.0. The files in `data/`
are my aggregates of it, under the same licence. Code: MIT. No account address is published here, and I do not share them.

Not financial advice.

**Mehran Hashemi** · [more projects](https://github.com/mehran-hashemi-quant) · [LinkedIn](https://www.linkedin.com/in/mehran-hashemi-algo)
