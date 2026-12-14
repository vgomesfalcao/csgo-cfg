import glob, sys, collections
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
p=DemoParser(glob.glob(R+r"\match730_003859500529646305405_*.dem")[0])
ev=dict(p.parse_events(["player_hurt","player_death","round_start","round_end","round_freeze_end","bomb_planted"],player=["last_place_name"]))
rs=ev["round_start"].tick.tolist(); fe=ev["round_freeze_end"].tick.tolist(); re_=ev["round_end"]
rnd=lambda t: sum(1 for s in rs if t>=s)
info=p.parse_player_info(); info["sid"]=info.steamid.astype(str); team=dict(zip(info.sid,info.team_number))
h=ev["player_hurt"]; h=h.assign(a=h.attacker_steamid.astype(str),v=h.user_steamid.astype(str)); h["rn"]=h.tick.apply(rnd)
h=h[(h.a.map(team)!=h.v.map(team))&(h.a!=h.v)]
bp=ev["bomb_planted"]; bp["rn"]=bp.tick.apply(rnd)
kd=ev["player_death"]; kd=kd.assign(a=kd.attacker_steamid.astype(str),v=kd.user_steamid.astype(str)); kd["rn"]=kd.tick.apply(rnd)
ticks=[]
for r in range(13,24):
    f=fe[r-1]; ticks += [f+64*s for s in (10,25,40,55)]
pos=p.parse_ticks(["last_place_name","is_alive"],ticks=ticks); pos=pos[pos.steamid.astype(str)==ME]
P={(rnd(t),round((t-fe[rnd(t)-1])/64)):pl for t,pl,al in zip(pos.tick,pos.last_place_name,pos.is_alive) if al}
for r in range(13,24):
    f=fe[r-1]; w=re_.winner.iloc[r-1]
    b=bp[bp.rn==r]; site=(b.site.iloc[0] if 'site' in b and len(b) else None); bt=round((b.tick.iloc[0]-f)/64) if len(b) else None
    bplace=b.user_last_place_name.iloc[0] if len(b) else "-"
    d=int(h[(h.rn==r)&(h.a==ME)].dmg_health.clip(upper=100).sum()); k=len(kd[(kd.rn==r)&(kd.a==ME)])
    died=kd[(kd.rn==r)&(kd.v==ME)]; dt=round((died.tick.iloc[0]-f)/64) if len(died) else None; dplace=died.user_last_place_name.iloc[0] if len(died) else ""
    print(r,"CT venceu" if w in (3,"CT") else "TR venceu","| bomba:",bplace,(f"aos {bt}s" if bt is not None else "nao plantou"),"| minhas posicoes 10/25/40/55s:",[P.get((r,s),"morto") for s in (10,25,40,55)],"| dano",d,"kills",k,"| morri",dt,dplace)
