import numpy as np, pandas as pd, duckdb
from stage1_calc import *
S=10**12//(5*MIN)*(5*MIN); E=S+5*MIN
def f(rows): return pd.DataFrame(rows,columns=['ms','a','coin','p','s','sp','q','oid','cr','app','liq'])
def r(ms,a,q,sp,p=4000.,cr=True,coin=GOLD,oid=[0]): oid[0]+=1; return (ms,a,coin,p,abs(q),sp,q,oid[0],cr,False,False)
h=60*MIN
base=[r(S-5*h,'A',10,0),r(S-4*h,'B',-10,0),r(S-3*h,'silent',5,95),r(S-2*h,'maker',7,0,cr=False)]
# 1 buy 50 and sell 50: net change 0, turnover 100, silent account stays in the denominator, maker excluded
x=f(base+[r(E+MIN,'A',50,10),r(E+2*MIN,'B',-50,-10),r(E+3*MIN,'new',30,0)]); m=measure(x,S)
assert m['accounts']==3 and abs(m['dnet'])<1e-9 and m['turnover']==400000 and m['gross']==4000*120 and m['R']==0 and m['traded_after']==2, m
# 2 net change
m=measure(f(base+[r(E+MIN,'A',-10,10)]),S); assert abs(m['R']-10/120)<1e-12 and m['dnet']==-40000
# 3 fill exactly at the end of the window is outside, at E inside
m=measure(f(base+[r(E,'A',1,10),r(E+60*MIN,'A',9,11)]),S); assert m['dnet']==4000
# 4 gross zero -> NaN, never a win
z=measure(f([r(S-5*h,'A',10,-10),r(E+MIN,'A',5,0)]),S); assert z['gross']==0 and np.isnan(z['R'])
D=pd.DataFrame({'week':[1]*2,'shock':[np.nan,.5],'calm':[.1,.1]}); assert decide(D)['wins']==1
# 5 selection ignores everything from S on
y=f(base+[r(S,'late',5,0),r(E+MIN,'A',1,10)]); assert 'late' not in group(y,S)
# 6 drop top: largest position at either end. Here 'silent' (100 oz) goes first
m=measure(f(base+[r(E+MIN,'A',-10,10)]),S,drop_top=1); assert m['gross']==80000 and m['R']==.5
m=measure(f(base+[r(E+MIN,'A',500,10)]),S,drop_top=1); assert m['gross']==4000*110 and m['R']==0
# 7 P&L path: clients +10 oz at 4000, price 4000->4010 : broker real minus frozen = -100
m=measure(f(base+[r(E+1,'A',10,10),r(E+30*MIN,'maker',1,7,p=4010.,cr=False)]),S); assert abs(m['pnl_real_minus_frozen']+100)<1e-6 and abs(m['price_effect']-100*10)<1e-6,m
# 8 decision rule: 15 of 20 passes, every single week out needs 70%
D=pd.DataFrame({'week':list(range(20)),'shock':[.2]*15+[.05]*5,'calm':[.1]*20}); d=decide(D); assert d['main'] and all(d['weeks'].values())
D.loc[14,'shock']=.05; assert not decide(D)['main']
D=pd.DataFrame({'week':[0]*5+list(range(1,16)),'shock':[.2]*15+[.05]*5,'calm':[.1]*20}); d=decide(D); assert d['main'] and not d['weeks'][0]
# 9 the candle itself
m=measure(f(base+[r(S+MIN,'A',-10,10),r(E+MIN,'B',10,-10)]),S,candle=True); assert m['dnet']==-40000
# 10 wrong row order must stop the program
x=f(base+[r(E+MIN,'A',1,10)]).iloc[::-1]
try: check(x); raise SystemExit('order error not caught')
except AssertionError: pass
print('10 tests passed')
