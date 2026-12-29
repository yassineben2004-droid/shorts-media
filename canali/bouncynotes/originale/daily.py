"""Bouncy Notes - un giro: sceglie brano + variante, genera, renderizza, carica su YouTube.
Uso: python3 daily.py            (genera e carica)
     python3 daily.py --no-upload (genera soltanto, per prova)
"""
import datetime, json, os, random, subprocess, sys
from songs import SONGS

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
state = json.load(open(STATE))
hist = state["history"]

today = datetime.date.today()
xmas_season = today.month in (11, 12) or (today.month == 1 and today.day <= 6)
pool = [k for k, v in SONGS.items() if xmas_season or not v["xmas"]]
recent = [h["song"] for h in hist[-3:]]
choices = [k for k in pool if k not in recent] or pool
if xmas_season:   # sotto Natale, i canti natalizi escono più spesso
    choices = choices + [k for k in choices if SONGS[k]["xmas"]]
song = random.choice(choices)
used = {(h["song"], h["seed"]) for h in hist}
seed = random.randint(1, 10**6)
while (song, seed) in used: seed = random.randint(1, 10**6)

out = os.path.join(HERE, "v", f"{song}_{seed}")
subprocess.run([sys.executable, "gen.py", song, str(seed), out], cwd=HERE, check=True)
subprocess.run(["node", "render.js", out, "30"], cwd=HERE, check=True)
meta = json.load(open(os.path.join(out, "meta.json")))
video = os.path.join(out, "video.mp4")

entry = {"date": datetime.datetime.utcnow().isoformat(timespec="minutes"), "song": song, "seed": seed,
         "theme": meta["theme"], "title": meta["title"]}
if "--no-upload" not in sys.argv:
    from upload import upload
    entry["video_id"] = upload(video, meta)
hist.append(entry)
json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
print(json.dumps(entry, ensure_ascii=False))
