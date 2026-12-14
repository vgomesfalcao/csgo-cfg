import sys, glob, os
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
for mid in sys.argv[1:]:
    D=glob.glob(R+"\\match730_"+mid+"_*.dem")[0]; p=DemoParser(D)
    ev=dict(p.parse_events(["player_death","player_hurt","round_end"])); NR=len(ev["round_end"])
    info=p.parse_player_info(); info["sid"]=info.steamid.astype(str); team=dict(zip(info.sid,info.team_number)); name=dict(zip(info.sid,info.name))
    rk=p.parse_ticks(["rank"],ticks=[20000]); rk["sid"]=rk.steamid.astype(str); rating=dict(zip(rk.sid,rk["rank"]))
    tm=p.parse_ticks(["team_num"],ticks=[int(ev["round_end"].tick.iloc[-1])-1]); tm["sid"]=tm.steamid.astype(str); T=dict(zip(tm.sid,tm.team_num))
    last=ev["round_end"].iloc[-1]; mywin=(last.winner in (3,"CT"))==(T.get(ME)==3)
    kd=ev["player_death"]; kd=kd.assign(a=kd.attacker_steamid.astype(str),v=kd.user_steamid.astype(str))
    h=ev["player_hurt"]; h=h.assign(a=h.attacker_steamid.astype(str),v=h.user_steamid.astype(str)); h=h[h.a.map(team)!=h.v.map(team)]
    rows=[]
    for s in team:
        k=int(((kd.a==s)&(kd.v.map(team)!=team[s])).sum()); d=int((kd.v==s).sum())
        adr=h[h.a==s].dmg_health.clip(upper=100).sum()/NR
        rows.append((team[s]==team[ME],s==ME,name[s][:16].encode('ascii','replace').decode(),rating.get(s,0),k,d,round(adr)))
    rows.sort(key=lambda x:(-x[0],-x[6]))
    print("##",p.parse_header()["map_name"],"rounds",NR,"VITORIA" if mywin else "DERROTA")
    for r in rows: print(("MEU " if r[0] else "INIM")+(" *" if r[1] else "  "),f"{r[2]:16} rating {r[3]:5} K{r[4]:>2} D{r[5]:>2} ADR {r[6]}")
    for side in (True,False):
        g=[r for r in rows if r[0]==side and not r[1]]; rt=[r[3] for r in g if r[3]>0]
        print(" média","colegas" if side else "inimigos","rating",round(sum(rt)/len(rt)) if rt else None,"ADR",round(sum(r[6] for r in g)/len(g)),"K/D",round(sum(r[4] for r in g)/max(1,sum(r[5] for r in g)),2))
