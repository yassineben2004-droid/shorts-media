"""Bouncy Notes - genera timeline (fisica + tema) e audio per un brano.
Uso: python3 gen.py <song_key> <seed> <out_dir>
"""
import json, math, random, sys, wave, os
import numpy as np
from songs import SONGS

KEY, SEED, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs(OUT, exist_ok=True)
S = SONGS[KEY]
rng = random.Random(SEED)
SR, T0, TAIL = 44100, 1.2, 2.6

mel, acc = S["fn"]()
mel = [(t + T0, n, d) for t, n, d in mel]
acc = [(t + T0, n, d, i) for t, n, d, i in acc]
notes = [{"t": t, "midi": n} for t, n, d in mel]
DUR = max(t + d for t, n, d in mel) + TAIL

# ---------------- tema ----------------
THEMES = [
  dict(name="candy",  bg=["#3a0a3f","#b0125f","#ff5a8a"], fog="#8a1050", stripes=["#fff6f2","#e8213f"], pal=["#7fe3d0","#ffd36e","#9d8cff","#ff9ec4","#8fd3ff","#b6f28a"]),
  dict(name="mint",   bg=["#06231f","#0d5c4f","#5fd6b5"], fog="#0b4a40", stripes=["#f4fff9","#18a874"], pal=["#ffd36e","#ff9ec4","#fff","#ffb38a","#c9b6ff"]),
  dict(name="night",  bg=["#05060f","#141a3a","#3b3f8f"], fog="#10143a", stripes=["#e9ecff","#5b6cff"], pal=["#7fe3d0","#ffd36e","#ff8fb1","#9be15d","#8fd3ff"]),
  dict(name="sunset", bg=["#2b0b3a","#d1495b","#ffb35c"], fog="#a0384d", stripes=["#fff3e0","#ff7a1a"], pal=["#7fe3d0","#9d8cff","#fff6a8","#8fd3ff","#ffffff"]),
  dict(name="gold",   bg=["#140a03","#5a2e0b","#c9852e"], fog="#4a250a", stripes=["#fff5d6","#c99a2e"], pal=["#e8213f","#2e8b57","#fff","#7fe3d0","#ffd36e"]),
  dict(name="grape",  bg=["#12052b","#5b1aa6","#d36bff"], fog="#3e1275", stripes=["#fbf0ff","#a63bff"], pal=["#7fe3d0","#ffd36e","#ff9ec4","#b6f28a","#8fd3ff"]),
  dict(name="ice",    bg=["#0a2238","#2f7fb8","#bfe8ff"], fog="#2a6a9a", stripes=["#ffffff","#3fa9f5"], pal=["#ff9ec4","#ffd36e","#9d8cff","#ffffff","#ff7a6b"]),
]
th = rng.choice(THEMES)
HOOKS = ["{t}…<br>but every <b>bounce</b><br>is a note", "This ball plays<br><b>{t}</b>", "Turn the sound <b>ON</b><br>{t} 🎵"]
hook = rng.choice(HOOKS[:2]).format(t=S["title"])

# ---------------- percorso ----------------
dts = sorted(notes[i]["t"] - notes[i-1]["t"] for i in range(1, len(notes)))
med = dts[len(dts)//2]
G = max(18.0, min(80.0, 4.0 / med**2))
BALL_R = 0.32
dir_ = rng.choice([1, -1])
kinds = ["drum", "mushroom", "stump", "gift", "drum"] + (["gift", "tree"] if S["xmas"] else ["drum", "mushroom"])
pl, theta, y = [], rng.uniform(0, 6.28), 0.0
for i, n in enumerate(notes):
    if i:
        dt = n["t"] - notes[i-1]["t"]
        theta += dir_ * (0.40 + 0.5 * min(dt, 1.6) / max(med, .2) * .45)
        y -= 0.3 + 0.45 * min(dt, 1.6) / max(med, .2) * .45
    r = 2.35 + rng.uniform(-0.25, 0.35)
    pl.append({"x": r*math.cos(theta), "z": r*math.sin(theta), "top": y, "kind": rng.choice(kinds), "hue": rng.random()})
segs = [{"t0": 0.0, "t1": notes[0]["t"], "y0": pl[0]["top"] + BALL_R + .5*G*notes[0]["t"]**2, "vy": 0.0}]
for i in range(1, len(notes)):
    t0, t1 = notes[i-1]["t"], notes[i]["t"]; dt = t1 - t0
    ya, yb = pl[i-1]["top"] + BALL_R, pl[i]["top"] + BALL_R
    segs.append({"t0": t0, "t1": t1, "y0": ya, "vy": (yb - ya + .5*G*dt*dt) / dt})

json.dump({"G": G, "ballR": BALL_R, "duration": DUR, "notes": notes, "platforms": pl, "segments": segs,
           "hook": hook, "theme": th, "snow": S["xmas"], "camSide": rng.choice([.38, .46]) * dir_},
          open(f"{OUT}/timeline.json", "w"))

# ---------------- audio ----------------
L = int(DUR * SR) + SR
mix = np.zeros(L)
f = lambda n: 440 * 2 ** ((n - 69) / 12)
def add(t, sig, g):
    s = int(t*SR); e = min(L, s + len(sig)); mix[s:e] += g * sig[:e-s]
def tt(sec): return np.arange(int(sec*SR)) / SR
def bell(n, sec=1.6):
    x, fr = tt(sec), f(n)
    s = (np.sin(2*np.pi*fr*x)*np.exp(-x*3) + .45*np.sin(2*np.pi*fr*2*x)*np.exp(-x*5)
         + .25*np.sin(2*np.pi*fr*3.01*x)*np.exp(-x*8) + .18*np.sin(2*np.pi*fr*4.2*x)*np.exp(-x*12))
    return s * np.minimum(1, x/.004)
def piano(n, sec=1.8):
    x, fr = tt(sec), f(n)
    s = sum((1/k**1.3) * np.sin(2*np.pi*fr*k*(1+.0004*k*k)*x) * np.exp(-x*(1.6+k*.9)) for k in range(1, 8))
    return s * np.minimum(1, x/.003)
def pluck(n, sec=0.9):
    x, fr = tt(sec), f(n)
    s = sum((1/k) * np.sin(2*np.pi*fr*k*x) * np.exp(-x*(4+k*3)) for k in range(1, 6))
    return s * np.minimum(1, x/.003)
def pad(n, sec):
    x = tt(sec); s = np.sin(2*np.pi*f(n+12)*x) + .3*np.sin(2*np.pi*f(n+12)*2.002*x)
    return s * np.minimum(1, x/.08) * np.minimum(1, (sec - x)/.15)
def bass(n, sec):
    x = tt(sec); s = np.sin(2*np.pi*f(n)*x) + .3*np.sin(2*np.pi*f(n)*2*x)
    return s * np.exp(-x*2.2) * np.minimum(1, x/.005)
nr = np.random.default_rng(SEED)
def jingle():
    x = tt(.12); z = np.diff(nr.standard_normal(len(x)), prepend=0); return z*np.exp(-x*35)

lead = {"bell": (bell, 12, .30), "piano": (piano, 0, .42), "pluck": (pluck, 12, .40)}[S["inst"]]
for t, n, d in mel:
    add(t, lead[0](n + lead[1]), lead[2])
for t, n, d, i in acc:
    if i == "pad": add(t, pad(n, d), .035)
    elif i == "bass": add(t, bass(n, max(d, .1)), .22)
    elif i == "pluck": add(t, piano(n, max(d, .6)), .16)
    elif i == "jingle": add(t, jingle(), .08)
for d, g in [(.083, .25), (.127, .2), (.191, .15), (.29, .1)]:
    k = int(d*SR); mix[k:] += g * mix[:-k].copy()
mix = mix[:int(DUR*SR)]; mix /= np.max(np.abs(mix)) * 1.12
fd = int(.8*SR); mix[-fd:] *= np.linspace(1, 0, fd)
with wave.open(f"{OUT}/audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())

# ---------------- metadati YouTube ----------------
t = S["title"]
titles = [f"{t} but every bounce is a note 🎵", f"This ball plays {t} perfectly 😳", f"{t}… played by a bouncing ball 🎶"]
tags = ["#shorts", "#satisfying", "#oddlysatisfying", "#music", "#ballbounce", "#piano"] + (["#christmas", "#christmasmusic"] if S["xmas"] else ["#classicalmusic"])
json.dump({"title": rng.choice(titles) + (" 🎄" if S["xmas"] else ""),
           "description": f"Every bounce = one note 🎵 {t}\nWhich song should the ball play next? 👇\n\n" + " ".join(tags),
           "tags": [x[1:] for x in tags], "song": KEY, "seed": SEED, "theme": th["name"]},
          open(f"{OUT}/meta.json", "w"), ensure_ascii=False, indent=1)
print(f"{KEY} seed={SEED} theme={th['name']} notes={len(notes)} dur={DUR:.1f}s G={G:.0f}")
