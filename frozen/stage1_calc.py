# Broker Blind Spot, Stage 1 calculator (frozen with the plan).
# fills: DataFrame with columns ms, a (account), coin, p, s, sp (start_position), q (signed size), oid, cr (taker), app (bool), liq (bool); in file order.
import numpy as np, pandas as pd
MIN=60_000; GOLD='xyz:GOLD'
SIX=('xyz:GOLD','xyz:SILVER','xyz:CL','xyz:BRENTOIL','xyz:SP500','xyz:XYZ100')

def load(con,paths):
    """Always in the archive's own row order (file_row_number). Without this the last fill of an account can be wrong."""
    out=[con.execute(f"""select epoch_ms("timestamp") ms,address a,coin,price::double p,size::double s,start_position::double sp,
        case when side='buy' then size::double else -size::double end q,order_id oid,crossed cr,builder is not null app,is_liquidation liq,rn
        from read_parquet('{x}') where coin in {SIX} order by rn""").df() for x in sorted(paths)]
    f=pd.concat(out,ignore_index=True); check(f); return f

def check(fills):
    g=fills[fills.coin==GOLD]; assert g.ms.is_monotonic_increasing,'gold fills are not in time order'
    e=g.sp+g.q; pv=e.groupby(g.a).shift(1); bad=((g.sp-pv).abs()>1e-6)&pv.notna(); assert not bad.any(),f'{int(bad.sum())} broken position links'

def group(fills,S,hours=24,rule='A'):
    """accounts chosen ONLY with fills in [S-24h, S). Must have at least one gold fill there, so the gold position is always known."""
    w=fills[(fills.ms>=S-hours*60*MIN)&(fills.ms<S)&fills.coin.isin(SIX)]
    u=w.p*w.s; g=w.assign(u=u,t=u*w.cr).groupby('a').agg(u=('u','sum'),t=('t','sum'),o=('oid','nunique'),app=('app','max'),gold=('coin',lambda c:(c==GOLD).any()))
    k=g.gold&(g.t/g.u>=0.5)&(g.o<=50)
    if rule=='B': k&=g.app
    if rule=='C': k&=g.u<100_000
    return set(g.index[k])

def position(gold,t):
    """gold position of every account seen before t: end of its last fill strictly before t. Silent accounts keep that position."""
    x=gold[gold.ms<t]; l=x.groupby('a').tail(1); return pd.Series((l.sp+l.q).values,index=l.a.values)

def measure(fills,S,minutes=60,rule='A',drop_top=0,hours=24,candle=False):
    """main: from the end of the shock candle (E) to E+60 min. candle=True: secondary, the candle itself (S to S+5 min)."""
    E=S if candle else S+5*MIN
    if candle: minutes=5
    W=E+minutes*MIN; gold=fills[fills.coin==GOLD]; assert gold.ms.is_monotonic_increasing
    ids=group(fills,S,hours,rule); q0=position(gold,E); q1=position(gold,W)
    q0=q0[q0.index.isin(ids)]; q1=q1.reindex(q0.index)
    if drop_top:   # the largest accounts by position at either end of the window, same rule for shock and calm
        big=np.maximum(q0.abs(),q1.abs()).sort_values(ascending=False,kind='stable'); keep=big.index[drop_top:]; q0,q1=q0[keep],q1[keep]
    P0=gold[gold.ms<E].p.iloc[-1]; P1=gold[gold.ms<W].p.iloc[-1]; d=q1-q0
    G=P0*q0.abs().sum(); dN=P0*d.sum(); T=P0*d.abs().sum()
    # broker = minus clients. path P&L: minute steps, real book minus frozen book
    grid=[E+i*MIN for i in range(minutes+1)]; pr=[gold[gold.ms<t].p.iloc[-1] for t in grid]
    x=gold[(gold.ms>=E)&(gold.ms<W)&gold.a.isin(q0.index)]; add=[x[x.ms<t].q.sum() for t in grid]
    path=-sum(add[i]*(pr[i+1]-pr[i]) for i in range(minutes))
    return dict(accounts=len(ids),open_accounts=int((q0.abs()>1e-9).sum()),traded_after=int((d.abs()>1e-9).sum()),P0=P0,gross=G,net0=P0*q0.sum(),
        dnet=dN,turnover=T,R=abs(dN)/G if G>0 else np.nan,price_effect=q0.sum()*(P1-P0),pnl_real_minus_frozen=path)

def price_check(fills,S,kind,direction=0):
    """Hyperliquid gold only. shock: same direction and >=0.30% in the candle. calm: no 5-minute move >=0.30% from S-2h to S+2h."""
    g=fills[fills.coin==GOLD]; last=lambda t:g[g.ms<t].p.iloc[-1]
    if kind=='shock': m=(last(S+5*MIN)/last(S)-1)*1e4; return bool(np.sign(m)==np.sign(direction) and abs(m)>=30),m
    m=max(abs(last(t+5*MIN)/last(t)-1)*1e4 for t in range(S-120*MIN,S+120*MIN+1,5*MIN)); return bool(m<30),m

def decide(R):
    """R: DataFrame week, shock, calm (R values). NaN (gross = 0) never counts as a win."""
    win=(R.shock>R.calm)&R.shock.notna()&R.calm.notna(); n=len(R)
    ok=lambda k,need=0.75:bool(win[k].sum()>=int(np.ceil(need*k.sum()-1e-9))and R.shock[k].fillna(0).median()>=0.10)
    allk=pd.Series(True,index=R.index)
    return dict(wins=int(win.sum()),n=n,median=float(R.shock.fillna(0).median()),main=ok(allk),weeks={w:ok(R.week!=w,0.70) for w in R.week.unique()})
