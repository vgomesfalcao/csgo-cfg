import glob, sys, collections
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
p=DemoParser(glob.glob(R+r"\match730_003859500529646305405_*.dem")[0])
ev=dict(p.parse_events(["player_hurt","player_death","round_start","round_end","round_freeze_end"],player=["last_place_name"]))
rs=ev["round_start"].tick.tolist(); re_=ev["round_end"]; fe=ev["round_freeze_end"].tick.tolist()
rnd=lambda t: sum(1 for s in rs if t>=s)
tm=p.parse_ticks(["team_num"],ticks=[f+5 for f in fe]); tm["sid"]=tm.steamid.astype(str)
side={}; 
for r in tm.itertuples(): side[(rnd(r.tick),r.sid)]=r.team_num
info=p.parse_player_info(); info["sid"]=info.steamid.astype(str); name=dict(zip(info.sid,info.name)); team=dict(zip(info.sid,info.team_number))
h=ev["player_hurt"]; h=h.assign(a=h.attacker_steamid.astype(str),v=h.user_steamid.astype(str)); h=h[(h.a.map(team)!=h.v.map(team))&(h.a!=h.v)]
h["rn"]=h.tick.apply(rnd)
myT=[r for r in range(1,len(rs)+1) if side.get((r,ME))==2]; myCT=[r for r in range(1,len(rs)+1) if side.get((r,ME))==3]
print("rounds TR",myT," CT",myCT)
winners=list(re_.winner)
print("TR rounds won:",sum(1 for r in myT if r-1<len(winners) and winners[r-1] in (2,"T")),"/",len(myT))
for lab,rr in (("TR",myT),("CT",myCT)):
    tot=collections.Counter()
    for x in h[h.rn.isin(rr)].itertuples(): tot[x.a]+=min(x.dmg_health,100)
    print("==",lab,"ADR por jogador:")
    for s,v in sorted(tot.items(),key=lambda kv:-kv[1]): print(f"  {'*' if s==ME else ' '} {name.get(s,'?')[:16]:16} {'meu' if team.get(s)==team[ME] else 'ini'} ADR {round(v/len(rr))}")
kd=ev["player_death"]; kd=kd.assign(a=kd.attacker_steamid.astype(str),v=kd.user_steamid.astype(str)); kd["rn"]=kd.tick.apply(rnd)
print("== meus rounds de TR:")
for r in myT:
    fz=fe[r-1] if r-1<len(fe) else rs[r-1]
    d=h[(h.rn==r)&(h.a==ME)]; k=kd[(kd.rn==r)&(kd.a==ME)&(kd.v.map(team)!=team[ME])]; died=kd[(kd.rn==r)&(kd.v==ME)]
    places=sorted(set(d.user_last_place_name)) if len(d) else []
    first=kd[kd.rn==r].sort_values("tick").head(1)
    print(r, "W" if winners[r-1] in (2,"T") else "L", "dano",int(d.dmg_health.clip(upper=100).sum()), "kills",len(k), [ (w, round((t-fz)/64)) for w,t in zip(k.weapon,k.tick)], "armas_dano",sorted(set(d.weapon)), "onde",places, "morreu" if len(died) else "vivo", (round((died.tick.iloc[0]-fz)/64) if len(died) else ""), "1a kill do round:" , ("eu" if len(first) and first.a.iloc[0]==ME else "eu morri" if len(first) and first.v.iloc[0]==ME else "outro"))
