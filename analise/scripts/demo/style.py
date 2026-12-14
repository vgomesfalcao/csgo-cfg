import glob, sys, collections, statistics as st
from demoparser2 import DemoParser
sys.stdout.reconfigure(encoding="utf-8")
ME = "76561198981662944"
R = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
p = DemoParser(glob.glob(R + r"\match730_003859505434498957367_*.dem")[0])
ev = dict(p.parse_events(["player_death", "round_start", "round_end", "round_freeze_end", "bomb_planted"], player=["last_place_name"]))
rs = ev["round_start"].tick.tolist(); fe = ev["round_freeze_end"].tick.tolist(); re_ = ev["round_end"]
rnd = lambda t: sum(1 for s in rs if t >= s)
NR = len(re_)
# zones on Mirage from the CT point of view
AGGR = {"TopofMid", "Middle", "Underpass", "PalaceInterior", "PalaceAlley", "TRamp", "Apartments", "House", "SideAlley", "TSpawn", "Scaffolding", "BombsiteA_Ramp"}
times = (15, 25, 35)
ticks = [fe[r] + 64 * s for r in range(NR) for s in times]
df = p.parse_ticks(["team_num", "last_place_name", "is_alive"], ticks=ticks)
df["sid"] = df.steamid.astype(str)
my_team_first = df[(df.sid == ME) & (df.tick == ticks[0])].team_num.iloc[0]
def ct_side_is_mine(r):  # r 1-based
    t = df[(df.sid == ME) & (df.tick == fe[r - 1] + 64 * 15)].team_num
    return int(t.iloc[0]) == 3 if len(t) else None
halves = {"CT inimigo (rounds 1-12)": [r for r in range(1, NR + 1) if ct_side_is_mine(r) is False],
          "CT do seu time (rounds 13-20)": [r for r in range(1, NR + 1) if ct_side_is_mine(r) is True]}
kd = ev["player_death"].copy(); kd["rn"] = kd.tick.apply(rnd)
bp = ev["bomb_planted"].copy(); bp["rn"] = bp.tick.apply(rnd)
for lab, rr in halves.items():
    zone = collections.Counter(); places = collections.Counter(); n = collections.Counter()
    for r in rr:
        for s in times:
            x = df[(df.tick == fe[r - 1] + 64 * s) & (df.team_num == 3) & (df.is_alive)]
            for pl in x.last_place_name:
                n[s] += 1; zone[(s, pl in AGGR)] += 1; places[pl] += 1
    agg = {s: round(100 * zone[(s, True)] / max(1, n[s])) for s in times}
    # first kill of round: time and side of killer
    fk_t, fk_ct, early_ct_deaths, plant_t = [], 0, 0, []
    for r in rr:
        k = kd[kd.rn == r].sort_values("tick")
        if len(k):
            f = fe[r - 1]; t0 = (k.tick.iloc[0] - f) / 64; fk_t.append(t0)
            killer_team = df[(df.sid == str(k.attacker_steamid.iloc[0]))].team_num
            # team of killer at that round
            kt = p.parse_ticks(["team_num"], ticks=[int(k.tick.iloc[0])])
            kt = kt[kt.steamid.astype(str) == str(k.attacker_steamid.iloc[0])].team_num
            if len(kt) and int(kt.iloc[0]) == 3: fk_ct += 1
        dd = kd[(kd.rn == r)]
        vt = p.parse_ticks(["team_num"], ticks=[int(t) for t in dd.tick]) if len(dd) else None
        if vt is not None:
            vt["sid"] = vt.steamid.astype(str)
            for t, v in zip(dd.tick, dd.user_steamid.astype(str)):
                row = vt[(vt.tick == t) & (vt.sid == v)]
                if len(row) and int(row.team_num.iloc[0]) == 3 and (t - fe[r - 1]) / 64 < 35: early_ct_deaths += 1
        b = bp[bp.rn == r]
        if len(b): plant_t.append(round((b.tick.iloc[0] - fe[r - 1]) / 64))
    print("==", lab, "| rounds", len(rr))
    print("  % dos CTs vivos em zona avançada (meio/Palácio/Underpass/Apartamentos/rampa TR) aos 15/25/35 s:", agg)
    print("  lugares mais comuns dos CTs:", places.most_common(8))
    print("  1ª kill do round: tempo mediano", round(st.median(fk_t)) if fk_t else None, "s | feita pelo CT em", fk_ct, "de", len(fk_t))
    print("  mortes de CT antes de 35 s:", early_ct_deaths, f"({round(early_ct_deaths/len(rr),1)} por round)")
    print("  bomba plantada em", len(plant_t), "rounds; tempos", sorted(plant_t))
