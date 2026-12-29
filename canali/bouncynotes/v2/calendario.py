"""Crea calendario.csv: 45 video diversi (15 brani x 3 scene), 3 al giorno, mai lo stesso brano o scena di fila."""
import csv, datetime, sys
from songs2 import SONGS
start = datetime.date.fromisoformat(sys.argv[1]); K = list(SONGS)
col = {"city": ["turkish_march","ode_to_joy"], "wall": ["the_entertainer","can_can"], "lake": ["canon_in_d","auld_lang_syne"]}  # primi 2 giorni gia' prodotti
import random
first = {sc: v[:] for sc, v in col.items()}
for seed in range(20000):   # sceglie a caso, giorno per giorno, finche' nessun brano torna prima di 3 giorni
    r = random.Random(seed); col = {sc: v[:] for sc, v in first.items()}; ok = True
    for d in range(2, 15):
        recent = [col[s][e] for s in col for e in range(max(0, d-2), min(d, len(col[s])))]
        for sc in ("wall", "city", "lake"):
            opt = [k for k in K if k not in col[sc] and k not in recent]
            if not opt: ok = False; break
            x = r.choice(opt); col[sc].append(x); recent.append(x)
        if not ok: break
    if ok: break
assert ok
T = {"city": "but every note lights up a city 🌃", "wall": "but every note paints the wall 🎨", "lake": "but every note releases a lantern 🏮"}
with open("../calendario.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["data", "ora_italiana", "brano", "scena", "titolo"])
    for d in range(15):
        for h, sc in (("15:00", "wall"), ("19:00", "city"), ("23:00", "lake")):
            w.writerow([start + datetime.timedelta(d), h, col[sc][d], sc, f"{SONGS[col[sc][d]]['title']}, {T[sc]}"])
assert len({(s, k) for s in col for k in col[s]}) == 45
print("ok: 45 video diversi")
