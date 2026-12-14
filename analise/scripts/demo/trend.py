import sys, glob, os, math, collections
from demoparser2 import DemoParser
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"; TR=64
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
MAXS={"ak47":215,"m4a1":225,"m4a1_silencer":225,"galilar":215,"famas":220,"aug":220,"sg556":210}
B=lambda rn: 0 if rn<=6 else (1 if rn<=12 else (2 if rn<=18 else 3))
agg=collections.defaultdict(list)
for D in sorted(glob.glob(R+r"\*.dem")):
    p=DemoParser(D)
    ev=dict(p.parse_events(["weapon_fire","player_death","round_start","round_freeze_end"]))
    rs=ev["round_start"].tick.tolist(); fe=ev["round_freeze_end"].tick.tolist()
    rnd=lambda t: sum(1 for s in rs if t>=s)
    wf=ev["weapon_fire"]; wf=wf[(wf.user_steamid.astype(str)==ME)].copy(); wf["w"]=wf.weapon.str.replace("weapon_",""); wf=wf[wf.w.isin(MAXS)]
    if wf.empty: continue
    # first shots of each spray
    t=wf.tick.values; first=wf[np.r_[True, np.diff(t)>32]]
    need=sorted({x for f in first.tick for x in range(f-64,f+1)})
    pos=p.parse_ticks(["X","Y","pitch","yaw"],ticks=need); pos=pos[pos.steamid.astype(str)==ME].set_index("tick")
    X=pos.X.to_dict(); Y=pos.Y.to_dict()
    sp=lambda k: math.hypot(X[k]-X[k-1],Y[k]-Y[k-1])*64 if k in X and k-1 in X else None
    for f in first.itertuples():
        mx=MAXS[f.w]; s=sp(f.tick)
        if s is None: continue
        rn=rnd(f.tick); b=B(rn)
        agg[("mov",b)].append(s>0.34*mx)
        # stop time: last tick before shot with speed>0.75*max, within 1s
        st=None
        for k in range(f.tick-1,f.tick-64,-1):
            v=sp(k)
            if v is not None and v>0.75*mx: st=(f.tick-k)/TR*1000; break
        if st is not None: agg[("stop",b)].append(st)
    # deaths: time since freeze end, opening
    kd=ev["player_death"]; kd=kd[kd.tick>=fe[0]]
    for r in kd.itertuples():
        rn=rnd(r.tick); fz=max([x for x in fe if x<=r.tick],default=None)
        if fz is None: continue
        if str(r.user_steamid)==ME: agg[("dtime",B(rn))].append((r.tick-fz)/TR)
    firsts=kd.sort_values("tick").assign(rn=lambda d:d.tick.apply(rnd)).groupby("rn").head(1)
    for r in firsts.itertuples():
        if str(r.user_steamid)==ME: agg[("oD",B(r.rn))].append(1)
        if str(r.attacker_steamid)==ME: agg[("oK",B(r.rn))].append(1)
    nr=len(rs)
    for rn in range(1,nr+1): agg[("rounds",B(rn))].append(1)
lab=["R1-6","R7-12","R13-18","R19+"]
for b in range(4):
    n=len(agg[("rounds",b)])
    mv=agg[("mov",b)]; stp=agg[("stop",b)]; dt=agg[("dtime",b)]
    print(lab[b],"rounds",n,"| 1o tiro andando %",round(100*np.mean(mv)) if mv else "-", f"(n={len(mv)})",
      "| tempo de parada mediana ms",round(np.median(stp)) if stp else "-",
      "| morre aos (mediana s)",round(np.median(dt),1) if dt else "-", "| mortes <20s %",round(100*np.mean(np.array(dt)<20)) if dt else "-",
      "| aberturas K/D por 10 rounds",round(10*len(agg[("oK",b)])/n,1),"/",round(10*len(agg[("oD",b)])/n,1))
