# Full report

Run on 30 December 2026 with the locked plan, days and calculator. [Back to the summary](../README.md)

## Result

| Condition, all four needed | Needed | Result |
|---|---:|---:|
| 1. Change after the shock larger than in the calm twin | 15 of 20 | 14 of 20 |
| 2. Median net change after the shock | 10% | 3.8% (calm 1.0%) |
| 3. With any one of the 13 weeks removed: 70% of the pairs and a median of 10% | every week | no week |
| 4. Without the ten largest accounts: conditions 1 and 2 again | 15 of 20, 10% | 12 of 20, 3.1% |

**Decision: not passed.** There is not enough evidence that the gold book of these accounts becomes importantly different in the hour after a shock.
This does not prove that a fixed book is always good enough.

## All 20 pairs

R is the net change of the gold position of all accounts in the hour after the five-minute move, divided by the size of their book.

| Pair | Shock, 2026 UTC | Gold | Accounts | Changed | Book $M | Net $M | R shock | R calm | Larger | R, no top 10 | Largest |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| 0 | 8&nbsp;Jun&nbsp;05:30 | −0.58% | 584 | 56 | 3.9 | +0.31 | **7.9%** | 0.5% | yes | 5.2% | 47% |
| 1 | 6&nbsp;Apr&nbsp;02:15 | +0.48% | 670 | 42 | 4.1 | −0.21 | **5.1%** | 0.7% | yes | 15.0% | 18% |
| 2 | 14&nbsp;Jul&nbsp;12:30 | +1.65% | 1,077 | 112 | 9.3 | −0.66 | **7.1%** | 1.9% | yes | 4.6% | 27% |
| 3 | 30&nbsp;Apr&nbsp;08:00 | +0.59% | 971 | 49 | 11.1 | −0.02 | **0.2%** | 1.2% | no | 11.3% | 41% |
| 4 | 10&nbsp;Jun&nbsp;01:00 | −0.53% | 1,221 | 63 | 11.7 | −0.11 | **1.0%** | 0.6% | yes | 5.2% | 19% |
| 5 | 12&nbsp;Jun&nbsp;01:00 | −0.52% | 1,504 | 65 | 15.5 | −0.05 | **0.3%** | 0.7% | no | 1.0% | 15% |
| 6 | 17&nbsp;Jun&nbsp;18:00 | −1.46% | 1,015 | 169 | 6.2 | −10.43 | **169.1%** | 0.5% | yes | 8.0% | 80% |
| 7 | 19&nbsp;Mar&nbsp;07:40 | −0.61% | 2,401 | 223 | 8.6 | −0.20 | **2.3%** | 1.1% | yes | 0.6% | 19% |
| 8 | 19&nbsp;Jun&nbsp;12:50 | +0.59% | 1,211 | 76 | 7.8 | −0.31 | **4.0%** | 11.8% | no | 1.8% | 33% |
| 9 | 28&nbsp;May&nbsp;14:10 | +0.61% | 1,075 | 82 | 15.0 | −0.52 | **3.5%** | 8.9% | no | 3.1% | 33% |
| 10 | 31&nbsp;Mar&nbsp;01:15 | +0.53% | 1,158 | 124 | 5.9 | −0.33 | **5.5%** | 1.8% | yes | 0.9% | 18% |
| 11 | 11&nbsp;Jun&nbsp;17:25 | +0.51% | 1,650 | 201 | 19.6 | +2.38 | **12.2%** | 0.4% | yes | 0.0% | 24% |
| 12 | 30&nbsp;Mar&nbsp;02:40 | +0.56% | 687 | 55 | 6.4 | −0.23 | **3.6%** | 1.0% | yes | 3.0% | 59% |
| 13 | 24&nbsp;Mar&nbsp;00:25 | −0.61% | 3,817 | 151 | 17.5 | −0.43 | **2.5%** | 0.5% | yes | 1.0% | 33% |
| 14 | 24&nbsp;Jun&nbsp;01:00 | −0.55% | 1,106 | 37 | 10.8 | −0.06 | **0.6%** | 2.0% | no | 1.6% | 32% |
| 15 | 5&nbsp;Jun&nbsp;12:50 | −0.57% | 859 | 91 | 5.9 | +0.55 | **9.4%** | 2.9% | yes | 6.5% | 46% |
| 16 | 8&nbsp;Jul&nbsp;08:15 | −0.63% | 918 | 96 | 5.6 | −0.30 | **5.4%** | 0.3% | yes | 6.1% | 44% |
| 17 | 2&nbsp;Apr&nbsp;01:00 | −0.89% | 1,585 | 258 | 9.6 | −0.37 | **3.9%** | 1.0% | yes | 8.5% | 18% |
| 18 | 25&nbsp;Jun&nbsp;15:20 | +0.58% | 1,194 | 67 | 7.1 | +0.25 | **3.5%** | 0.5% | yes | 1.2% | 36% |
| 19 | 19&nbsp;May&nbsp;13:50 | +0.48% | 932 | 57 | 26.3 | +0.25 | **0.9%** | 5.7% | no | 2.8% | 46% |

*Gold: the five-minute move on the exchange itself. The 0.5% rule used another gold feed, so two rows show 0.48%. R, no top 10: without the ten largest accounts. Largest: share of the largest account in all position changes in the group in that hour. The calm hours are in [`data/hours.csv`](../data/hours.csv).*

## The most extreme hour

Pair 6, the Fed decision of 17 June 2026.

- 1,015 client-like accounts. 846 ended the hour with the position they started with, 168 others changed theirs, and one sold $9.5M.
- The 168 together: $2.3M of position changes, which left a net sale of $0.9M.
- The one account held no gold at the time of the news. It had been short $9.4M that morning and closed all of it about two hours before.
- Without this account the net change is 14% of the book instead of 169%.
- $9.5M is the amount at the traded prices. At the one fixed price used in the test it is $9.6M, and 92% of the net change of $10.4M.
- Whether the position was hedged somewhere else cannot be seen here.

## Other numbers from the plan

These were listed in the plan as descriptions. They play no part in the decision.

| Typical hour of 20 | Calm | After a shock |
|---|---:|---:|
| Accounts that changed their gold position | 4.2% | 7.8% |
| Volume of the changes, as a share of the book | 2.8% | 11.3% |
| Net change | 1.0% | 3.8% |

- **During the five-minute move itself:** median net change 1.3%, calm 0.1%. In 16 of 20 cases it went in the direction of the price. In the hour after there was no clear direction: 11 of 20.
- **Cost of ignoring the change:** the profit or loss of the other side in that hour differs by 0.7 per 10,000 of the book in the median, compared with a fixed book.
- **Other markets,** in the same hours as the gold shocks:

| Market | Pairs | Larger after the shock | Median after the shock | Median calm |
|---|---:|---:|---:|---:|
| Gold | 20 | 14 | 3.8% | 1.0% |
| Silver | 20 | 11 | 4.1% | 2.4% |
| US crude oil | 20 | 12 | 3.3% | 2.8% |
| Brent crude oil | 20 | 14 | 1.5% | 0.6% |
| S&P 500 | 18 | 8 | 1.1% | 0.9% |
| US 100 index (XYZ100) | 20 | 10 | 2.4% | 1.1% |

The S&P 500 market opened on 18 March 2026, so two pairs are missing there.

## Data checks, done before the test

| Check | Result |
|---|---|
| Files | 72 of 72 days, 93,835,694 records, 3,902,066 of them gold |
| Empty fields, impossible prices or sizes | 0 |
| Time running backwards, or a record outside its day | 0 |
| Buys and sells per market and day | Equal, as they must be: every trade is recorded once for each side |
| Position after one gold trade = position before the next one of the same account | 3,797,757 links, 0 breaks |
| Shocks confirmed on the exchange's own price | 20 of 20. No pair had to be replaced |
| Second calculation in SQL (after the test) | 40 of 40 hours equal |

## Changes and mistakes, in the open

- **One rule was changed before the download.** The first plan asked for 75% of the remaining pairs after removing a week. With 15 wins of 20 and most weeks holding one pair,
  that could never pass, so it contradicted condition 1. It became 70%, which makes passing easier. The result fails under both rules.
- **A row-order error was found in a rehearsal** on a day that is not in the test. Rows came back in a different order, which gave some accounts a wrong last position.
  The calculator now sorts by the archive's row number and stops if a position chain is broken.
- **One day had been seen before,** 5 May 2026, to learn the file format. It is excluded from the draw.
- **During the data check I saw the number of gold trades** in the hour after each shock, before the main run. That is not the tested number, but it was seen.
- **The hashes prove which files were locked, not when.** There is no outside time stamp.
- The remarks about single large accounts came after the result. They need a new plan and unseen days before they count as a finding.
