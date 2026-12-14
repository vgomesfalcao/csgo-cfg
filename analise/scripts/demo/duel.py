import sys, glob, math, collections, json
import numpy as np
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = "76561198981662944"; TR = 64; STEP = 2
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
D = glob.glob(R + "\\match730_" + sys.argv[1] + "_*.dem")[0]
p = DemoParser(D)
NADE = {"hegrenade", "inferno", "molotov", "incgrenade", "flashbang", "smokegrenade", "decoy", "knife", "world", "planted_c4"}
MAXS = {"ak47": 215, "m4a1": 225, "m4a1_silencer": 225, "galilar": 215, "famas": 220, "aug": 220, "sg556": 210, "awp": 200, "ssg08": 230, "deagle": 230}
ev = dict(p.parse_events(["player_death", "player_hurt", "weapon_fire", "round_freeze_end", "round_end", "player_blind"]))
info = p.parse_player_info(); info["sid"] = info.steamid.astype(str)
team = dict(zip(info.sid, info.team_number)); name = dict(zip(info.sid, info.name))
fe = ev["round_freeze_end"].tick.tolist(); rnd = lambda t: sum(1 for x in fe if t >= x)
kd = ev["player_death"].copy(); kd["a"] = kd.attacker_steamid.astype(str); kd["v"] = kd.user_steamid.astype(str)
h = ev["player_hurt"].copy(); h["a"] = h.attacker_steamid.astype(str); h["v"] = h.user_steamid.astype(str)
wf = ev["weapon_fire"].copy(); wf["s"] = wf.user_steamid.astype(str); wf["w"] = wf.weapon.str.replace("weapon_", "")
wf = wf[~wf.w.isin(NADE)]
# engagements: my kills and my deaths vs enemies
eng = []
for r in kd.itertuples():
    if r.a == ME and team.get(r.v) != team[ME]: eng.append(("KILL", r.tick, r.v, r))
    if r.v == ME and r.a in team and team.get(r.a) != team[ME]: eng.append(("MORTE", r.tick, r.a, r))
ticks = sorted({t for _, d, _, _ in eng for t in range(d - 320, d + 2, STEP)})
df = p.parse_ticks(["X", "Y", "Z", "yaw", "pitch", "approximate_spotted_by", "health", "ducking", "is_alive"], ticks=ticks)
df["sid"] = df.steamid.astype(str); P = {(r.tick, r.sid): r for r in df.itertuples()}
sees = lambda o, tg, tk: P.get((tk, tg)) is not None and o in {str(x) for x in (P[(tk, tg)].approximate_spotted_by or [])}
def xh(o, tg, tk):
    O, T = P.get((tk, o)), P.get((tk, tg))
    if O is None or T is None: return None, None
    ex, ey, ez = O.X, O.Y, O.Z + (46 if O.ducking else 64); tx, ty, tz = T.X, T.Y, T.Z + (46 if T.ducking else 64)
    dx, dy, dz = tx - ex, ty - ey, tz - ez
    hz = (O.yaw - math.degrees(math.atan2(dy, dx)) + 180) % 360 - 180
    vt = -O.pitch - math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return round(hz, 1), round(vt, 1)
def speed(s, tk):
    a, b = P.get((tk - tk % 2, s)), P.get((tk - tk % 2 - 6, s))
    return math.hypot(a.X - b.X, a.Y - b.Y) * TR / 6 if a is not None and b is not None else None
out = []
for kind, t, opp, r in sorted(eng, key=lambda x: x[1]):
    win = range(t - 320, t + 1, STEP)
    tMe = next((tk for tk in win if sees(ME, opp, tk)), None)
    tOp = next((tk for tk in win if sees(opp, ME, tk)), None)
    myf = wf[(wf.s == ME) & (wf.tick >= (tMe or t - 192)) & (wf.tick <= t)]
    opf = wf[(wf.s == opp) & (wf.tick >= (tOp or t - 192)) & (wf.tick <= t)]
    myh = h[(h.a == ME) & (h.v == opp) & (h.tick >= t - 320) & (h.tick <= t)]
    oph = h[(h.a == opp) & (h.v == ME) & (h.tick >= t - 320) & (h.tick <= t)]
    first_my = int(myf.tick.min()) if len(myf) else None
    first_op = int(opf.tick.min()) if len(opf) else None
    mov = [speed(ME, x) for x in myf.tick]
    mx = MAXS.get(myf.w.iloc[0], 230) if len(myf) else 230
    movp = round(100 * np.mean([m > 0.34 * mx for m in mov if m is not None])) if mov and any(m is not None for m in mov) else None
    d0 = P.get((tMe or t - 64, ME)); O0 = P.get((tMe or t - 64, opp))
    dist = round(math.hypot(d0.X - O0.X, d0.Y - O0.Y) / 52.5, 1) if d0 is not None and O0 is not None else None
    hz, vt = xh(ME, opp, tMe) if tMe else (None, None)
    myblind = bool(((ev["player_blind"].user_steamid.astype(str) == ME) & (ev["player_blind"].tick.between(t - 192, t)) & (ev["player_blind"].blind_duration > 0.7)).any())
    fz = max([x for x in fe if x <= t], default=t)
    out.append(dict(tipo=kind, round=rnd(t), seg=round((t - fz) / TR), tick=t, vs=name.get(opp, "?")[:14], arma_eu=(myf.w.iloc[0] if len(myf) else "-"), arma_ele=(opf.w.iloc[0] if len(opf) else r.weapon if kind == "MORTE" else "-"),
        quem_viu_1o=("eu" if tMe is not None and (tOp is None or tMe < tOp - 6) else "ele" if tOp is not None and (tMe is None or tOp < tMe - 6) else "junto" if tMe is not None else "eu nao vi"),
        reacao_ms=(round((first_my - tMe) / TR * 1000) if first_my and tMe and first_my >= tMe else None),
        quem_atirou_1o=("eu" if first_my and (not first_op or first_my < first_op) else "ele" if first_op else "-"),
        mira_lado=hz, mira_altura=vt, dist_m=dist, tiros_eu=len(myf), acertos_eu=len(myh), dano_eu=int(myh.dmg_health.sum()), hs_eu=int((myh.hitgroup == "head").sum()),
        tiros_ele=len(opf), acertos_ele=len(oph), dano_ele=int(oph.dmg_health.sum()), andando_pct=movp,
        minha_vida=(d0.health if d0 is not None else None), cego=myblind))
for o in out: print(json.dumps(o, ensure_ascii=False))
