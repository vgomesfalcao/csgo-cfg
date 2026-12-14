import sys, glob, os, math, json
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = "76561198981662944"; TR = 64; STEP = 2
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
SKIP = {"planted_c4", "inferno", "hegrenade", "molotov", "incgrenade", "world", "flashbang", "decoy", "smokegrenade"}
for D in sorted(glob.glob(R + r"\*.dem")):
    try:
        p = DemoParser(D)
        info = p.parse_player_info(); info["sid"] = info.steamid.astype(str); team = dict(zip(info.sid, info.team_number))
        if ME not in team: continue
        kd = p.parse_event("player_death"); kd["a"] = kd.attacker_steamid.astype(str); kd["v"] = kd.user_steamid.astype(str)
        kd = kd[(kd.a != kd.v) & kd.a.isin(team) & (kd.a.map(team) != kd.v.map(team)) & ~kd.weapon.isin(SKIP)]
        ticks = sorted({t for d in kd.tick for t in range(d - 320, d + 1, STEP)})
        df = p.parse_ticks(["X", "Y", "approximate_spotted_by"], ticks=ticks); df["sid"] = df.steamid.astype(str)
        P = {(r.tick, r.sid): r for r in df.itertuples()}
        sees = lambda o, tg, tk: P.get((tk, tg)) is not None and o in {str(x) for x in (P[(tk, tg)].approximate_spotted_by or [])}
        def spd(s, tk):
            a, b = P.get((tk, s)), P.get((tk - 6, s))
            return math.hypot(a.X - b.X, a.Y - b.Y) * TR / 6 if a is not None and b is not None else None
        mid = os.path.basename(D)[9:30]
        for r in kd.itertuples():
            t, K, V = r.tick, r.a, r.v
            win = range(t - 192, t + 1, STEP)
            tV = next((tk for tk in win if sees(V, K, tk)), None); tK = next((tk for tk in win if sees(K, V, tk)), None)
            if tV is None or tK is None or abs(tV - tK) > 6: continue   # only fair duels: both saw within ~100ms
            ts = min(tV, tK); sK, sV = spd(K, ts), spd(V, ts)
            if sK is None or sV is None: continue
            for P_, E_, sp_, se_, won in ((K, V, sK, sV, 1), (V, K, sV, sK, 0)):
                if team[P_] == team[ME]:
                    print(json.dumps([mid, "me" if P_ == ME else "mt", round(sp_), round(se_), won]), flush=True)
    except Exception as e:
        print("ERR", os.path.basename(D), repr(e)[:150], flush=True)
