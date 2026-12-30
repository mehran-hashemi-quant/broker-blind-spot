-- What did the client book do in the hour after a gold move?  (DuckDB)
-- The same calculation as frozen/stage1_calc.py, written a second time in SQL as a cross-check.
--
-- Input view `fills`, one row per account and trade side:
--   seq             running number in the archive's own order (needed for the last position of an account)
--   ms              time in milliseconds, UTC
--   account, coin
--   price, size     size is always positive, in ounces for gold
--   qty             signed size: + buy, - sell
--   start_position  position of the account just before this trade
--   order_id
--   taker           true if the account took liquidity
--
-- Parameters: $s = start of the five-minute candle (ms), $e = its end, $w = end of the hour after it.

with clients as (                         -- client-like accounts, chosen ONLY with the 24 hours before the move
    select account
    from fills
    where ms >= $s - 24 * 3600 * 1000 and ms < $s
    group by account
    having sum(price * size) filter (taker) >= 0.5 * sum(price * size)     -- at least half of the volume takes liquidity
       and count(distinct order_id) <= 50                                  -- not a machine that trades all day
       and bool_or(coin = 'xyz:GOLD')                                      -- so its gold position is known
),
gold as (
    select * from fills where coin = 'xyz:GOLD'
),
mark as (                                 -- one fixed price: the last gold trade before the hour starts
    select arg_max(price, seq) as price from gold where ms < $e
),
position_before as (
    select account, arg_max(start_position + qty, seq) as oz from gold where ms < $e group by account
),
position_after as (
    select account, arg_max(start_position + qty, seq) as oz from gold where ms < $w group by account
),
book as (                                 -- silent accounts stay in the book with an unchanged position
    select c.account, b.oz as before_oz, a.oz as after_oz, a.oz - b.oz as change_oz
    from clients c
    join position_before b using (account)
    join position_after  a using (account)
)
select count(*)                                                    as accounts,
       count(*) filter (abs(before_oz) > 1e-9)                     as with_position,
       count(*) filter (abs(change_oz) > 1e-9)                     as changed_position,
       sum(abs(before_oz)) * (select price from mark)              as gross_usd,
       sum(before_oz)      * (select price from mark)              as net_before_usd,
       sum(change_oz)      * (select price from mark)              as net_change_usd,
       sum(abs(change_oz)) * (select price from mark)              as turnover_usd,
       abs(sum(change_oz)) / nullif(sum(abs(before_oz)), 0)        as r,          -- the number the test is about
       max(abs(change_oz)) / nullif(sum(abs(change_oz)), 0)        as largest_account_share_of_turnover
from book;
