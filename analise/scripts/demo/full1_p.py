import sys, glob, os, math, json, collections
from demoparser2 import DemoParser
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
ME=sys.argv[1]; TR=64
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
MAXS={"ak47":215,"m4a1":225,"m4a1_silencer":225,"galilar":215,"famas":220,"aug":220,"sg556":210,"awp":200,"ssg08":230,"deagle":230,"glock":240,"usp_silencer":240,"hkp2000":240,"p250":240,"tec9":240,"fiveseven":240,"cz75a":240,"elite":240,"mp9":240,"mac10":240,"mp7":220,"mp5sd":235,"ump45":230,"p90":230,"bizon":240,"xm1014":215,"nova":220,"mag7":225,"revolver":180,"sawedoff":210,"negev":150,"m249":195}
RIF={"ak47","m4a1","m4a1_silencer","galilar","famas","aug","sg556","awp","ssg08"}
for D in [glob.glob(R + "\\match730_" + x + "_*.dem")[0] for x in sys.argv[2:]]:
  try:
    p=DemoParser(D); mp=p.parse_header()["map_name"]
    ev=dict(p.parse_events(["player_death","player_hurt","round_end","round_freeze_end","round_start","player_blind","weapon_fire"],player=["last_place_name"]))
    rs=ev["round_start"].tick.tolist(); fe=ev["round_freeze_end"].tick.tolist(); re_=ev["round_end"]; NR=len(re_)
    rnd=lambda t: sum(1 for s in rs if t>=s)
    names=p.parse_player_info(); names["steamid"]=names.steamid.astype(str)
    if ME not in names.steamid.values: continue
    tmap=names.set_index("steamid").team_number.to_dict(); myteam=lambda s: tmap.get(s)
    tm=p.parse_ticks(["team_num"],ticks=[t-1 for t in re_.tick]); tm=tm[tm.steamid.astype(str)==ME]; T={r.tick+1:r.team_num for r in tm.itertuples()}
    won=[(r.winner in (3,"CT"))==(T.get(r.tick)==3) for r in re_.itertuples()]; wins=sum(won)
    kd=ev["player_death"].copy(); kd["round"]=kd.tick.apply(rnd); kd=kd[kd["round"]>0]
    kd["a"]=kd.attacker_steamid.astype(str); kd["v"]=kd.user_steamid.astype(str); kd["as"]=kd.assister_steamid.astype(str)
    kd["traded"]=kd.apply(lambda r: ((kd.v==r.a)&(kd.tick>r.tick)&(kd.tick<=r.tick+5*TR)).any(),axis=1)
    op=kd.sort_values("tick").groupby("round").head(1)
    hurt=ev["player_hurt"]; hurt=hurt.assign(a=hurt.attacker_steamid.astype(str),v=hurt.user_steamid.astype(str)); hurt=hurt[hurt.a.map(myteam)!=hurt.v.map(myteam)]
    def st(sid):
        k=kd[(kd.a==sid)&(kd.v.map(myteam)!=myteam(sid))]; d=kd[kd.v==sid]
        kast=sum(1 for r in range(1,NR+1) if ((kd[kd["round"]==r].a==sid).any() or (kd[kd["round"]==r]["as"]==sid).any() or not (kd[kd["round"]==r].v==sid).any() or kd[(kd["round"]==r)&(kd.v==sid)].traded.any()))
        return dict(K=len(k),D=len(d),A=int((kd["as"]==sid).sum()),ADR=round(hurt[hurt.a==sid].dmg_health.clip(upper=100).sum()/NR,1),HS=round(100*k.headshot.mean()) if len(k) else 0,KAST=round(100*kast/NR),oK=int((op.a==sid).sum()),oD=int((op.v==sid).sum()),untr=int((~d.traded).sum()),util=int(hurt[(hurt.a==sid)&hurt.weapon.isin(["hegrenade","inferno","molotov","incgrenade"])].dmg_health.sum()))
    allst={s:st(s) for s in names.steamid}; me=allst[ME]; mates=[allst[s] for s in names.steamid if myteam(s)==myteam(ME) and s!=ME]
    rank=sorted(allst.values(),key=lambda x:-x["ADR"]).index(me)+1
    bl=ev["player_blind"]; bl=bl.assign(a=bl.attacker_steamid.astype(str),v=bl.user_steamid.astype(str)); mb=bl[(bl.a==ME)&(bl.blind_duration>1)]
    fl=dict(en=int((mb.v.map(myteam)!=myteam(ME)).sum()),bad=int((mb.v.map(myteam)==myteam(ME)).sum()))
    dt=kd[kd.v==ME].tick.tolist(); unused=0
    if dt:
        inv=p.parse_ticks(["inventory"],ticks=[t-1 for t in dt]); inv=inv[inv.steamid.astype(str)==ME]
        unused=sum(1 for i in inv.inventory if any(g in " ".join(i) for g in ["Grenade","Flashbang","Molotov","Incendiary"]))
    wf=ev["weapon_fire"].copy(); wf["w"]=wf.weapon.str.replace("weapon_",""); wf=wf[wf.w.isin(MAXS)]; wf["sid"]=wf.user_steamid.astype(str)
    ticks=sorted(set(wf.tick)|set(wf.tick-2)); pos=p.parse_ticks(["X","Y"],ticks=ticks); pos["sid"]=pos.steamid.astype(str)
    P={(r.tick,r.sid):(r.X,r.Y) for r in pos.itertuples()}
    hit=set(zip(ev["player_hurt"].tick,ev["player_hurt"].attacker_steamid.astype(str)))
    c=collections.Counter()
    for r in wf.itertuples():
        a=P.get((r.tick,r.sid)); b=P.get((r.tick-2,r.sid))
        if not a or not b: continue
        mv=math.hypot(a[0]-b[0],a[1]-b[1])*32>0.34*MAXS[r.w]; g="me" if r.sid==ME else ("mt" if myteam(r.sid)==myteam(ME) else "en")
        h=any((t,r.sid) in hit for t in (r.tick,r.tick+1,r.tick+2)); rn=rnd(r.tick)
        c[g+"n"]+=1; c[g+"m"]+=mv
        if r.w in RIF: c[g+"rn"]+=1; c[g+"rm"]+=mv; c[g+"rh"]+=h
        if g=="me":
            s="a" if rn<=8 else ("b" if rn<=16 else "c"); c[s+"n"]+=1; c[s+"m"]+=mv
            if rn>=2: k="L" if not won[rn-2] else "W"; c[k+"n"]+=1; c[k+"m"]+=mv
    pc=lambda a,b: round(100*c[a]/c[b]) if c[b] else None
    print(json.dumps(dict(id=os.path.basename(D)[9:30],map=mp.replace("de_",""),score=f"{wins}-{NR-wins}",rank=rank,me=me,mt={k:round(sum(m[k] for m in mates)/len(mates),1) for k in me},fl=fl,unused=unused,
      mov=pc("mem","men"),mov_mt=pc("mtm","mtn"),rmov=pc("merm","mern"),rhit=pc("merh","mern"),rhit_mt=pc("mtrh","mtrn"),seg=[pc("am","an"),pc("bm","bn"),pc("cm","cn")],afterW=pc("Wm","Wn"),afterL=pc("Lm","Ln"),Wn=c["Wn"],Ln=c["Ln"]),ensure_ascii=False))
  except Exception as e: print("ERRO",os.path.basename(D),repr(e)[:200])
