import csv, statistics as st, re, sys, glob
d=sys.argv[1]; s=sys.argv[2]
f=open(f'{d}/frames_{s}.csv',encoding='utf-8-sig'); r=csv.reader(f); h=next(r); I={k:i for i,k in enumerate(h)}
bins={}; gaps=[]; t0=None
for row in r:
    try: t=float(row[I['TimeInMs']])/1000; ms=float(row[I['MsBetweenPresents']])
    except: continue
    if t0 is None: t0=t
    m=int((t-t0)//60); bins.setdefault(m,[]).append(ms)
    if ms>1000: gaps.append((round((t-t0)/60,1),round(ms/1000,1)))
print("gaps",gaps)
def load(fn):
    try: return list(csv.reader(open(fn)))[1:]
    except Exception: return []
v=[x for x in load(f'{d}/vram_{s}.csv') if len(x)>=3]; g=[x for x in load(f'{d}/gpu_{s}.csv') if len(x)>=8]
print("start vram",v[0][0] if v else '-', "gpu",g[0][0] if g else '-', "rows",len(v),len(g))
n=lambda q: float(re.sub(r'[^0-9.]','',q) or 0)
def sec(t): hh,mm,ss=t.split(':'); return int(hh)*3600+int(mm)*60+float(ss)
sv0=sec(v[0][0]) if v else 0
vb={}; 
for x in v: vb.setdefault(int((sec(x[0])-sv0)//60),[]).append((int(x[1]),int(x[2])))
gb={}; 
for x in g: gb.setdefault(int((sec(x[0].split()[1])-sv0)//60),[]).append((n(x[1]),n(x[3]),n(x[7])))
print("min fps 1%low >50ms temp clk vram_tot ded shared")
for m,ms in sorted(bins.items()):
    a=sorted(ms); low=1000/a[int(len(a)*.99)]; G=gb.get(m); V=vb.get(m)
    print(m, round(1000/st.mean(ms)), round(low), sum(1 for x in ms if x>50), *( (round(st.mean(x[0] for x in G)),round(st.mean(x[1] for x in G)),round(st.mean(x[2] for x in G))) if G else ('-','-','-')), *((round(st.mean(x[0] for x in V)),max(x[1] for x in V)) if V else ('-','-')))
