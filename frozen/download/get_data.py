"""Broker Blind Spot - Stage 1 data. Reads only the needed columns and six markets from the public archive
Hydromancer/hyperliquid-reservoir (CC BY 4.0, https://hydromancer.xyz). No account, no key, nothing is uploaded.
python get_data.py test   -> one known day (2026-05-05), compared with numbers counted from the full file
python get_data.py all    -> the days in days.txt. Safe to stop and start again."""
import sys, os, time, csv, hashlib, datetime as dt
import duckdb
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(os.path.dirname(HERE),'raw'); os.makedirs(OUT,exist_ok=True)
SRC=os.environ.get('BBS_SRC','hf://datasets/Hydromancer/hyperliquid-reservoir/fills_perp/xyz')
COINS="('xyz:GOLD','xyz:SILVER','xyz:CL','xyz:BRENTOIL','xyz:SP500','xyz:XYZ100')"
COLS='coin,side,"timestamp",direction,price,size,start_position,address,crossed,order_id,builder,is_liquidation,liquidation_method'
LAST=dt.date(2026,7,23)                      # nothing after the build period is ever requested
EXPECT=dict(rows=1273124,accounts=8919,size=24285518.2606,orders='524181823361593093')
def con():
    c=duckdb.connect(); c.execute("set timezone='UTC'"); c.execute("set enable_progress_bar=false")
    if SRC.startswith('hf:'): c.execute('install httpfs'); c.execute('load httpfs'); c.execute('set http_timeout=120'); c.execute('set http_retries=8')
    return c
def one(day):
    d=dt.date.fromisoformat(day); assert d<=LAST,f'{day} is outside the allowed period'
    f=os.path.join(OUT,f'six_{day}.parquet')
    if os.path.exists(f): print(day,'already here'); return f
    p=f+'.part'
    for k in range(1,6):
        try:
            if os.path.exists(p): os.remove(p)
            t=time.time(); c=con()
            c.execute(f"copy (select {COLS},file_row_number rn from read_parquet('{SRC}/fills_perp_xyz_{day}.parquet',file_row_number=true) where coin in {COINS} order by rn) to '{p.replace(chr(39),chr(39)*2)}' (format parquet,compression zstd)")
            n=c.execute(f"select count(*) from read_parquet('{p}')").fetchone()[0]; c.close(); assert n>0,'empty file'
            os.replace(p,f); h=hashlib.sha256(open(f,'rb').read()).hexdigest()
            log=os.path.join(OUT,'download_log.csv'); new=not os.path.exists(log)
            with open(log,'a',newline='') as g:
                w=csv.writer(g); new and w.writerow(['day','rows','bytes','sha256','seconds','utc']); w.writerow([day,n,os.path.getsize(f),h,round(time.time()-t),dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')])
            print(day,f'{n:,} rows',f'{os.path.getsize(f)/1e6:.0f} MB',f'{time.time()-t:.0f} s',flush=True); return f
        except Exception as e:
            print(day,f'try {k} failed:',str(e)[:300],flush=True); time.sleep(10*k)
    return None
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'test'
    if mode=='test':
        f=one('2026-05-05')
        if not f: sys.exit('TEST FAILED: could not read the archive')
        r=con().execute(f"select count(*),count(distinct address),round(sum(size::double),4),sum(order_id::hugeint)::varchar from read_parquet('{f}')").fetchone()
        ok=r[0]==EXPECT['rows'] and r[1]==EXPECT['accounts'] and abs(r[2]-EXPECT['size'])<0.01 and r[3]==EXPECT['orders']
        print('found   ',r); print('expected',tuple(EXPECT.values())); print('TEST PASSED' if ok else 'TEST FAILED')
    else:
        days=open(os.path.join(HERE,'days.txt')).read().split(); bad=[d for d in days if not one(d)]
        print(f'{len(days)-len(bad)} of {len(days)} days are complete.'); print('ALL DONE' if not bad else 'NOT DONE YET, run it again. Missing: '+' '.join(bad))
