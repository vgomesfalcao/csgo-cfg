import glob, sys, math, json
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME="76561198981662944"; TR=64
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
p=DemoParser(glob.glob(R+r"\match730_003859500529646305405_*.dem")[0])
L=[json.loads(l) for l in open(r"C:\Tools\csrec\m1_duel.jsonl",encoding="utf-8") if l.startswith('{')]
info=p.parse_player_info(); sid={n[:14]:str(s) for n,s in zip(info.name,info.steamid)}
ticks=set()
for o in L:
    for d in range(-320,1,2): ticks.add(o['tick']+d)
df=p.parse_ticks(["X","Y","approximate_spotted_by","last_place_name","flash_duration"],ticks=sorted(ticks)); df["sid"]=df.steamid.astype(str)
P={(r.tick,r.sid):r for r in df.itertuples()}
sees=lambda o,tg,tk: P.get((tk,tg)) is not None and o in {str(x) for x in (P[(tk,tg)].approximate_spotted_by or [])}
def spd(s,tk):
    a,b=P.get((tk,s)),P.get((tk-6,s))
    return round(math.hypot(a.X-b.X,a.Y-b.Y)*TR/6) if a is not None and b is not None else None
for o in L:
    opp=sid.get(o['vs']); t=o['tick']
    ts=next((tk for tk in range(t-320,t+1,2) if sees(ME,opp,tk) or sees(opp,ME,tk)),None)
    if ts is None: continue
    me=P.get((ts,ME)); op=P.get((ts,opp))
    lat=round(o['dist_m']*math.tan(math.radians(abs(o['mira_lado']))),2) if o['mira_lado'] is not None and o['dist_m'] else None
    print(o['round'],"TR" if o['round']<=12 else "CT",o['tipo'],o['vs'][:10],f"{o['dist_m']}m","mira",(o['mira_lado'],o['mira_altura']),"=",lat,"m","| viu",o['quem_viu_1o'],"atirou",o['quem_atirou_1o'],"reac",o['reacao_ms'],"| eu",f"{o['tiros_eu']}/{o['acertos_eu']}","ele",f"{o['tiros_ele']}/{o['acertos_ele']}","andando",o['andando_pct'],"vida",o['minha_vida'],o['arma_eu'],"x",o['arma_ele'],"| eu",spd(ME,ts),"u/s em",me.last_place_name if me is not None else "?","| ele",spd(opp,ts),"u/s em",op.last_place_name if op is not None else "?","| eu cego" if me is not None and me.flash_duration and me.flash_duration>0.5 else "")
