import sys, glob, math, collections
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"
MAXS={"ak47":215,"m4a1":225,"m4a1_silencer":225,"galilar":215,"famas":220,"aug":220,"sg556":210,"awp":200,"ssg08":230,"deagle":230,"glock":240,"usp_silencer":240,"hkp2000":240,"p250":240,"tec9":240,"fiveseven":240,"cz75a":240,"mp9":240,"mac10":240,"mp7":220,"ump45":230,"p90":230,"xm1014":215,"nova":220,"mag7":225}
for D in sys.argv[1:]:
    p=DemoParser(D); h=p.parse_header()
    ev=dict(p.parse_events(["weapon_fire","player_death","player_hurt","round_start","round_end"]))
    rs=ev["round_start"].tick.tolist(); re_=ev["round_end"]
    last=int(p.parse_ticks(["X"],ticks=None).tick.max()) if False else int(re_.tick.max())
    print("##",h["map_name"],"rounds",len(re_),"dur_min",round(last/64/60,1),"round_start_min",[round(t/64/60,1) for t in rs])
    rnd=lambda t: sum(1 for s in rs if t>=s)
    wf=ev["weapon_fire"].copy(); wf["w"]=wf.weapon.str.replace("weapon_",""); wf=wf[(wf.user_steamid.astype(str)==ME)&wf.w.isin(MAXS)]
    pos=p.parse_ticks(["X","Y","team_num"],ticks=sorted(set(wf.tick)|set(wf.tick-2)|set(re_.tick-1))); pos=pos[pos.steamid.astype(str)==ME]
    P={r.tick:(r.X,r.Y) for r in pos.itertuples()}; T={r.tick:r.team_num for r in pos.itertuples()}
    c=collections.defaultdict(collections.Counter)
    for r in wf.itertuples():
        a=P.get(r.tick); b=P.get(r.tick-2)
        if a and b: rn=rnd(r.tick); c[rn]["n"]+=1; c[rn]["m"]+=math.hypot(a[0]-b[0],a[1]-b[1])*32>0.34*MAXS[r.w]
    kd=ev["player_death"]; hu=ev["player_hurt"]
    for i,r in enumerate(re_.itertuples(),1):
        won=(r.winner in (3,"CT"))==(T.get(r.tick-1)==3)
        k=int(((kd.attacker_steamid.astype(str)==ME)&(kd.tick.apply(rnd)==i)&(kd.user_steamid.astype(str)!=ME)).sum())
        d=kd[(kd.user_steamid.astype(str)==ME)&(kd.tick.apply(rnd)==i)]
        dmg=int(hu[(hu.attacker_steamid.astype(str)==ME)&(hu.tick.apply(rnd)==i)&(hu.user_steamid.astype(str)!=ME)].dmg_health.clip(upper=100).sum())
        print(i, round(rs[i-1]/64/60,1), "W" if won else "L", f"K{k}", "D" if len(d) else "-", f"dmg{dmg}", f"mov{round(100*c[i]['m']/c[i]['n']) if c[i]['n'] else '-'}%({c[i]['n']})")
