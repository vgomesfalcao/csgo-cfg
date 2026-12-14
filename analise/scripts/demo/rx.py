import sys, glob, math, json
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = "76561198981662944"; TR = 64
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
D = glob.glob(R + "\\match730_003858272697280626925_*.dem")[0]
p = DemoParser(D)
DEATH = int(sys.argv[1]); T0 = DEATH - 64 * 8
info = p.parse_player_info(); info["sid"] = info.steamid.astype(str)
team = dict(zip(info.sid, info.team_number)); name = dict(zip(info.sid, info.name))
OPP = [s for s in name if name[s].startswith(sys.argv[2])][0]
ev = dict(p.parse_events(["player_hurt", "weapon_fire", "player_death", "round_freeze_end"], player=["last_place_name"]))
fz = max(t for t in ev["round_freeze_end"].tick if t <= DEATH)
df = p.parse_ticks(["X", "Y", "Z", "yaw", "pitch", "approximate_spotted_by", "health", "ducking", "is_alive", "last_place_name", "active_weapon_name", "is_scoped"], ticks=list(range(T0, DEATH + 2)))
df["sid"] = df.steamid.astype(str); P = {(r.tick, r.sid): r for r in df.itertuples()}
def rel(o, tg, tk):
    O, T = P.get((tk, o)), P.get((tk, tg))
    if O is None or T is None: return None
    ex, ey, ez = O.X, O.Y, O.Z + (46 if O.ducking else 64); tx, ty, tz = T.X, T.Y, T.Z + (46 if T.ducking else 64)
    dx, dy, dz = tx - ex, ty - ey, tz - ez
    bearing = math.degrees(math.atan2(dy, dx))
    hz = (O.yaw - bearing + 180) % 360 - 180
    vt = -O.pitch - math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return dict(lado=round(hz, 1), altura=round(vt, 1), dist_m=round(math.hypot(dx, dy) / 52.5, 1))
def spd(s, tk):
    a, b = P.get((tk, s)), P.get((tk - 4, s))
    return round(math.hypot(a.X - b.X, a.Y - b.Y) * TR / 4) if a is not None and b is not None else None
sees = lambda o, tg, tk: P.get((tk, tg)) is not None and o in {str(x) for x in (P[(tk, tg)].approximate_spotted_by or [])}
tMe = next((t for t in range(T0, DEATH) if sees(ME, OPP, t)), None)
tOp = next((t for t in range(T0, DEATH) if sees(OPP, ME, t)), None)
print("round_time_death_s", round((DEATH - fz) / TR, 1), "eu_vi", tMe, "ele_viu", tOp)
wf = ev["weapon_fire"]; wf = wf[(wf.tick >= T0) & (wf.tick <= DEATH)]
h = ev["player_hurt"]; h = h[(h.tick >= T0) & (h.tick <= DEATH)]
evts = {}
for r in wf.itertuples():
    s = str(r.user_steamid)
    if s in (ME, OPP): evts.setdefault(r.tick, []).append(("TIRO " + ("eu" if s == ME else "ele") + " " + r.weapon.replace("weapon_", "")))
for r in h.itertuples():
    a, v = str(r.attacker_steamid), str(r.user_steamid)
    if ME in (a, v): evts.setdefault(r.tick, []).append(f"DANO {name.get(a,'?')[:8]}->{name.get(v,'?')[:8]} {r.dmg_health} {r.hitgroup} vida_rest={r.health}")
# timeline every 8 ticks before sighting, every 2 ticks after
start = (min(x for x in (tMe, tOp) if x) if (tMe or tOp) else DEATH) - 64 * 3
print("tick | t_rel_ms | meu_lugar | eu: vel, yaw, pitch | ele: lugar, vel | minha mira->ele (lado,alt,dist) | mira dele->mim | vejo? | ele ve? | eventos")
for t in range(start, DEATH + 1):
    if t not in evts and not (t >= (min(x for x in (tMe, tOp) if x) - 10) and t % 2 == 0) and t % 16: continue
    M, O = P.get((t, ME)), P.get((t, OPP))
    if M is None or O is None: continue
    print(t, round((t - (tMe or DEATH)) / TR * 1000), M.last_place_name, "|", spd(ME, t), round(M.yaw, 1), round(M.pitch, 1), M.active_weapon_name, "|", O.last_place_name, spd(OPP, t), "|", rel(ME, OPP, t), "|", rel(OPP, ME, t), "|", sees(ME, OPP, t), sees(OPP, ME, t), "|", "; ".join(evts.get(t, [])))
# where was I looking at sighting: other enemies / teammates relative angles
t = tMe or DEATH - 32
print("\nNo momento em que vi o inimigo (tick", t, "): ângulo da minha mira para cada jogador")
for s in name:
    if s == ME: continue
    r = rel(ME, s, t); X = P.get((t, s))
    if r and X is not None and X.is_alive: print(("INIM " if team[s] != team[ME] else "ALIA ") + name[s][:14], r, X.last_place_name, "ele me vê" if sees(s, ME, t) else "", "eu vejo" if sees(ME, s, t) else "")
print("minha posição", P[(t, ME)].X, P[(t, ME)].Y, P[(t, ME)].Z, "ele", P[(t, OPP)].X, P[(t, OPP)].Y, P[(t, OPP)].Z)
