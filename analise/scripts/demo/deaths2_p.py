import sys, glob, os, math, json, collections
import numpy as np
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = sys.argv[1]; TR = 64; STEP = 2
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
NADE = {"hegrenade", "inferno", "molotov", "incgrenade", "flashbang", "smokegrenade", "decoy", "world", "knife"}

def run(D):
    p = DemoParser(D)
    ev = dict(p.parse_events(["player_death", "player_hurt", "player_blind", "weapon_reload", "weapon_fire", "round_freeze_end", "round_end"]))
    info = p.parse_player_info(); info["sid"] = info.steamid.astype(str)
    team = dict(zip(info.sid, info.team_number))
    if ME not in team: return []
    fe = ev["round_freeze_end"].tick.tolist()
    rnd = lambda t: sum(1 for x in fe if t >= x)
    kd = ev["player_death"].copy(); kd["a"] = kd.attacker_steamid.astype(str); kd["v"] = kd.user_steamid.astype(str)
    kd = kd[kd.tick >= (fe[0] if fe else 0)]
    first_death = {}
    for r in kd.sort_values("tick").itertuples():
        first_death.setdefault(rnd(r.tick), r.tick)
    mine = kd[(kd.v.map(team) == team[ME]) & (kd.a.map(team) != team[ME]) & (kd.a != "nan") & (kd.a != kd.v)]
    ticks = sorted({t for d in mine.tick for t in range(d - 320, d + 1, STEP)})
    if not ticks: return []
    df = p.parse_ticks(["X", "Y", "Z", "yaw", "pitch", "is_alive", "approximate_spotted_by", "health"], ticks=ticks)
    df["sid"] = df.steamid.astype(str)
    P = {(r.tick, r.sid): r for r in df.itertuples()}
    h = ev["player_hurt"].copy(); h["a"] = h.attacker_steamid.astype(str); h["v"] = h.user_steamid.astype(str)
    bl = ev["player_blind"].copy(); bl["v"] = bl.user_steamid.astype(str)
    rl = ev["weapon_reload"].copy(); rl["s"] = rl.user_steamid.astype(str)
    wf = ev["weapon_fire"].copy(); wf["s"] = wf.user_steamid.astype(str)
    wf = wf[~wf.weapon.str.replace("weapon_", "").isin(NADE)]
    out = []
    for r in mine.itertuples():
        t, V, K = r.tick, r.v, r.a
        win = range(t - 192, t + 1, STEP)
        sees = lambda obs, tgt, tk: (P.get((tk, tgt)) is not None) and obs in {str(x) for x in (P[(tk, tgt)].approximate_spotted_by or [])}
        tV = next((tk for tk in win if sees(V, K, tk)), None)   # V sees K
        tK = next((tk for tk in win if sees(K, V, tk)), None)   # K sees V
        f = {}
        f["nao_viu_matador"] = tV is None
        f["inimigo_viu_antes"] = tV is not None and tK is not None and tV - tK > 6   # >~100ms later
        f["viu_antes_ou_junto"] = tV is not None and (tK is None or tV - tK <= 6)
        fires = wf[(wf.s == V) & (wf.tick >= t - 192) & (wf.tick <= t)]
        hitK = h[(h.a == V) & (h.v == K) & (h.tick >= t - 320) & (h.tick <= t)]
        f["nao_atirou"] = len(fires) == 0
        f["atirou_nao_acertou_matador"] = len(fires) > 0 and len(hitK) == 0
        f["acertou_mas_perdeu"] = len(hitK) > 0
        # moving in last ~200ms
        a, b = P.get((t - 2, V)), P.get((t - 14, V))
        sp = math.hypot(a.X - b.X, a.Y - b.Y) * TR / 12 if a is not None and b is not None else None
        f["andando"] = sp is not None and sp > 90
        f["cego"] = bool(((bl.v == V) & (bl.tick >= t - 192) & (bl.tick <= t) & (bl.blind_duration > 0.7)).any())
        f["recarregando"] = bool(((rl.s == V) & (rl.tick >= t - 160) & (rl.tick <= t)).any())
        f["2+_inimigos_deram_dano"] = h[(h.v == V) & (h.tick >= t - 320) & (h.tick <= t) & (h.a.map(team) != team[ME])].a.nunique() >= 2
        me_row = P.get((t - 2, V))
        mates = [P.get((t - 2, s)) for s in team if team[s] == team[ME] and s != V]
        dists = [math.hypot(m.X - me_row.X, m.Y - me_row.Y) for m in mates if m is not None and m.is_alive] if me_row is not None else []
        f["isolado_>20m"] = bool(dists) and min(dists) > 1050
        # repeek / stayed after own kill or damage in prior 1.5-8s
        prev = kd[(kd.a == V) & (kd.tick >= t - 512) & (kd.tick <= t - 96)]
        stayed = False
        for q in prev.itertuples():
            pq = P.get((q.tick - q.tick % 2, V)) or P.get((q.tick - q.tick % 2 - 2, V))
            if pq is not None and me_row is not None and math.hypot(pq.X - me_row.X, pq.Y - me_row.Y) < 250: stayed = True
        f["ficou_no_lugar_apos_kill"] = stayed
        st = P.get((tV if tV is not None else t - 64, V))
        f["vida_<70_no_duelo"] = st is not None and st.health < 70
        f["primeira_morte_do_round"] = first_death.get(rnd(t)) == t
        def spd(s, tk):
            if tk is None: return None
            a, b = P.get((tk, s)), P.get((tk - 6, s))
            return math.hypot(a.X - b.X, a.Y - b.Y) * TR / 6 if a is not None and b is not None else None
        ts = min(x for x in (tV, tK) if x is not None) if (tV or tK) else None
        sv, sk = spd(V, ts), spd(K, ts)
        f["eu_correndo_ele_parado"] = sv is not None and sk is not None and sv > 150 and sk < 60
        ff = wf[(wf.s == V) & (wf.tick >= (ts or t - 192)) & (wf.tick <= t)].tick.min()
        fk = wf[(wf.s == K) & (wf.tick >= (ts or t - 192)) & (wf.tick <= t)].tick.min()
        f["ele_atirou_primeiro"] = bool(fk == fk) and (not (ff == ff) or fk < ff)
        hk = h[(h.a == K) & (h.v == V) & (h.tick >= (ts or t - 192)) & (h.tick <= t)].tick.min()
        f["atirei_logo_apos_levar_tiro"] = bool(ff == ff) and (hk == hk) and 0 <= ff - hk <= 8
        rn = rnd(t); fz = max([x for x in fe if x <= t], default=t)
        out.append(dict(g="me" if V == ME else "mt", round=rn, sec=round((t - fz) / TR), tick=t, killer=K, w=r.weapon, flags=f))
    return out

for D in [glob.glob(R + "\\match730_" + x + "_*.dem")[0] for x in sys.argv[2:]]:
    try: rows = run(D)
    except Exception as e: print("ERR", os.path.basename(D), repr(e)[:200], flush=True); continue
    mid = os.path.basename(D)[9:30]
    for x in rows: print(json.dumps({"id": mid, **x}, default=lambda o: bool(o) if hasattr(o, "dtype") else str(o)), flush=True)
