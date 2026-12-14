import sys, glob, os, math, json, collections
import numpy as np, pandas as pd
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = sys.argv[1]; TR = 64; STEP = 2
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
RIF = {"ak47", "m4a1", "m4a1_silencer", "galilar", "famas", "aug", "sg556"}
PIS = {"glock", "usp_silencer", "hkp2000", "p250", "tec9", "fiveseven", "cz75a", "deagle", "elite", "revolver"}
SMG = {"mp9", "mac10", "mp7", "mp5sd", "ump45", "p90", "bizon"}
SNP = {"awp", "ssg08"}
cls = lambda w: "rif" if w in RIF else "pis" if w in PIS else "smg" if w in SMG else "snp" if w in SNP else None

def run(D):
    p = DemoParser(D)
    ev = dict(p.parse_events(["weapon_fire", "player_hurt", "player_death", "round_freeze_end", "round_end"]))
    fe = ev["round_freeze_end"].tick.tolist(); re_ = ev["round_end"].tick.tolist()
    live = [(a, min([b for b in re_ if b > a], default=a + 64 * 120)) for a in fe]
    info = p.parse_player_info(); info["sid"] = info.steamid.astype(str)
    team = dict(zip(info.sid, info.team_number))
    if ME not in team: return None
    grp = lambda s: "me" if s == ME else ("mt" if team.get(s) == team.get(ME) else "en")
    S = collections.defaultdict(lambda: collections.defaultdict(list))  # S[group][metric] -> list
    # ---- shots / hits
    wf = ev["weapon_fire"].copy(); wf["w"] = wf.weapon.str.replace("weapon_", ""); wf["c"] = wf.w.map(cls)
    wf = wf[wf.c.notna()]; wf["sid"] = wf.user_steamid.astype(str)
    h = ev["player_hurt"].copy(); h["a"] = h.attacker_steamid.astype(str); h["v"] = h.user_steamid.astype(str)
    h = h[(h.a != h.v) & (h.a.map(team) != h.v.map(team)) & ~h.weapon.isin(["hegrenade", "inferno", "molotov", "incgrenade", "knife", "world", "flashbang", "smokegrenade", "decoy"])]
    hits = collections.defaultdict(list)
    for r in h.itertuples(): hits[r.a].append(r.tick)
    for s, d in wf.groupby("sid"):
        d = d.sort_values("tick"); ht = np.array(sorted(hits.get(s, [])))
        t = d.tick.values; idx = np.zeros(len(t), int); k = 0
        for i in range(len(t)):
            k = 0 if i == 0 or t[i] - t[i - 1] > 26 else k + 1; idx[i] = k
        for (tt, c, bi) in zip(t, d.c.values, idx):
            j = np.searchsorted(ht, tt); hit = j < len(ht) and ht[j] - tt <= 2
            g = grp(s); S[g][c + "_acc"].append(hit)
            if c == "rif":
                S[g]["rif_b1" if bi == 0 else ("rif_b2_4" if bi < 4 else "rif_b5p")].append(hit)
    for r in h.itertuples():
        S[grp(r.a)]["head_of_hits"].append(r.hitgroup == "head")
    # ---- duels (both damaged each other within 5s before death)
    kd = ev["player_death"].copy(); kd["a"] = kd.attacker_steamid.astype(str); kd["v"] = kd.user_steamid.astype(str)
    kd = kd[(kd.a != kd.v) & (kd.a.map(team) != kd.v.map(team))]
    hp = list(zip(h.tick, h.a, h.v))
    for r in kd.itertuples():
        mutual = any(t0 <= r.tick and t0 >= r.tick - 5 * TR and a == r.v and v == r.a for (t0, a, v) in hp)
        S[grp(r.a)]["duel"].append(1 if mutual else None); S[grp(r.v)]["duel"].append(0 if mutual else None)
        S[grp(r.v)]["death_no_dmg_to_killer"].append(not any(t0 <= r.tick and t0 >= r.tick - 5 * TR and a == r.v and v == r.a for (t0, a, v) in hp))
    # ---- spotting: crosshair placement + reaction
    ticks = sorted({t for a, b in live for t in range(a, b, STEP)})
    df = p.parse_ticks(["X", "Y", "Z", "pitch", "yaw", "is_alive", "approximate_spotted_by", "ducking"], ticks=ticks)
    df["sid"] = df.steamid.astype(str)
    pos = {(r.tick, r.sid): r for r in df.itertuples()}
    fires = collections.defaultdict(list)
    for r in wf.itertuples(): fires[r.sid].append(r.tick)
    for k in fires: fires[k] = np.array(sorted(fires[k]))
    hitpair = collections.defaultdict(list)
    for r in h.itertuples(): hitpair[(r.a, r.v)].append(r.tick)
    last_seen = {}
    for r in df.itertuples():
        if not r.is_alive: continue
        obs = set(str(x) for x in (r.approximate_spotted_by or []))
        for o in obs:
            if team.get(o) == team.get(r.sid): continue
            key = (o, r.sid); prev = last_seen.get(key); last_seen[key] = r.tick
            if prev is not None and r.tick - prev <= TR: continue  # not a fresh sighting
            O = pos.get((r.tick, o))
            if O is None or not O.is_alive: continue
            ex, ey, ez = O.X, O.Y, O.Z + (46 if O.ducking else 64)
            tx, ty, tz = r.X, r.Y, r.Z + (46 if r.ducking else 64)
            dx, dy, dz = tx - ex, ty - ey, tz - ez; dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist < 50: continue
            pr, yr = math.radians(O.pitch), math.radians(O.yaw)
            vx, vy, vz = math.cos(pr) * math.cos(yr), math.cos(pr) * math.sin(yr), -math.sin(pr)
            ang = math.degrees(math.acos(max(-1, min(1, (vx * dx + vy * dy + vz * dz) / dist))))
            g = grp(o); S[g]["xhair_deg"].append(ang)
            dz_ang = abs(math.degrees(math.atan2(dz, math.hypot(dx, dy))) + O.pitch)
            S[g]["xhair_vert_deg"].append(dz_ang)
            Op = pos.get((r.tick - STEP, o)); so = math.hypot(O.X - Op.X, O.Y - Op.Y) * TR / STEP if Op is not None else None
            f = fires.get(o)
            if f is not None:
                j = np.searchsorted(f, r.tick)
                if j < len(f) and f[j] - r.tick <= 1.5 * TR:
                    S[g]["react_ms"].append((f[j] - r.tick) / TR * 1000)
                    if g == "me" and so is not None: print("ROW", json.dumps([so, (f[j] - r.tick) / TR * 1000]))
            hp2 = [t for t in hitpair.get((o, r.sid), []) if 0 <= t - r.tick <= 3 * TR]
            if hp2: S[g]["ttd_ms"].append((min(hp2) - r.tick) / TR * 1000)
    return {g: {m: v for m, v in d.items()} for g, d in S.items()}

def summ(v, m):
    v = [x for x in v if x is not None]
    if not v: return None
    if m in ("xhair_deg", "xhair_vert_deg", "react_ms", "ttd_ms"): return round(float(np.median(v)), 1)
    return round(100 * float(np.mean(v)), 1)

AG = collections.defaultdict(lambda: collections.defaultdict(list))
files = [glob.glob(R + "\\match730_" + x + "_*.dem")[0] for x in sys.argv[2:]]
for D in files:
    try: res = run(D)
    except Exception as e: print("ERR", os.path.basename(D), repr(e)[:150], flush=True); continue
    if not res: continue
    mid = os.path.basename(D)[9:30]
    row = {g: {m: summ(v, m) for m, v in d.items()} for g, d in res.items()}
    print(json.dumps({"id": mid, **row}), flush=True)
    for g, d in res.items():
        for m, v in d.items(): AG[g][m].extend(v)
print("TOTAL", json.dumps({g: {m: summ(v, m) for m, v in d.items()} for g, d in AG.items()}), flush=True)
print("N", json.dumps({g: {m: len([x for x in v if x is not None]) for m, v in d.items()} for g, d in AG.items()}), flush=True)
