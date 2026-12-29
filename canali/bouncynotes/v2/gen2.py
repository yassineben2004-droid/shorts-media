"""Uso: python3 gen2.py <brano> <scena: city|wall|lake> <seed> <out_dir>   -> timeline.json, audio.wav, meta.json"""
import json, math, os, random, sys, wave
import numpy as np
from songs2 import load, SONGS

KEY, SCENE, SEED, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(OUT, exist_ok=True); rng = random.Random(f"{KEY}{SCENE}{SEED}")
SR, T0, END = 44100, .8, 3.8
mel, acc, beats = load(KEY)
mel = [(t+T0, n, d) for t, n, d in mel]; acc = [(t+T0, n, d, k) for t, n, d, k in acc]; beats = [t+T0 for t in beats]
notes = [{"t": t, "midi": n} for t, n, d in mel]; DUR = notes[-1]["t"] + END
lo, hi = min(n["midi"] for n in notes), max(n["midi"] for n in notes)
pv = lambda i: (notes[i]["midi"]-lo)/max(1, hi-lo)
gap = lambda i: notes[i]["t"]-notes[i-1]["t"]

# ---------- percorso: ogni atterraggio e' risolto all'indietro dal tempo della nota ----------
R = {"city": .27, "wall": .2, "lake": .24}[SCENE]; pl = []
if SCENE == "wall":
    y = side = 0
    for i in range(len(notes)):
        if i: y -= .62 + 1.15*min(gap(i), 1.1)
        x = -1.45 + 2.9*pv(i)
        if i and abs(x-pl[-1]["x"]) < .85:          # mai due barre in colonna: la pallina le attraverserebbe
            px = pl[-1]["x"]; side = -1 if px > .75 else 1 if px < -.75 else (-side or 1)
            x = px + side*(.85 + rng.random()*.35)
        pl.append({"x": x, "top": y, "z": 0, "p": pv(i)})
else:
    z = 0; s = -1 if SCENE == "city" else 1        # nel lago la pallina viene verso la camera
    for i in range(len(notes)):
        if i: z += s*(.86 + 2.0*min(gap(i), 1.3))
        x = 2.4*math.sin(z*.055)+.9*math.sin(z*.13)
        if SCENE == "lake": x = .5*x + (pv(i)-.5)*1.5
        pl.append({"x": x, "z": z, "top": (notes[i]["midi"]-lo)*min(.11, 1.8/max(1, hi-lo)) if SCENE == "city" else 0, "p": pv(i)})
drop = 3.2
segs = [{"t0": 0, "t1": notes[0]["t"], "y0": pl[0]["top"]+R+drop, "vy": 0, "g": 2*drop/notes[0]["t"]**2}]
hk = {"city": 2.1, "wall": 1.15, "lake": 1.75}[SCENE]
for i in range(1, len(notes)):
    dt = gap(i); ya, yb = pl[i-1]["top"]+R, pl[i]["top"]+R; ap = max(ya, yb) + hk*min(dt, 1.5)**.95
    g = ((math.sqrt(2*(ap-ya)) + math.sqrt(2*(ap-yb)))/dt)**2
    segs.append({"t0": notes[i-1]["t"], "t1": notes[i]["t"], "y0": ya, "vy": math.sqrt(2*g*(ap-ya)), "g": g})

# ---------- audio ----------
L = int((DUR+1.5)*SR); mix = np.zeros(L); perc = np.zeros(L); f = lambda n: 440*2**((n-69)/12)
def add(b, t, s, g):
    a = int(t*SR); e = min(L, a+len(s)); b[a:e] += g*s[:e-a]
def tt(sec): return np.arange(int(sec*SR))/SR
def piano(n, sec):
    x = tt(sec); fr = f(n)
    s = sum(k**-1.14*np.sin(2*np.pi*fr*k*math.sqrt(1+.0004*k*k)*x)*np.exp(-x*(1.5+k*.95)) for k in range(1, 11) if fr*k < 16000)
    return s*np.minimum(1, x/.002)*np.clip((sec-x)/.06, 0, 1)
def marimba(n, sec):
    x = tt(max(sec, .7)); fr = f(n)
    return (np.sin(2*np.pi*fr*x)*np.exp(-x*6)+.38*np.sin(2*np.pi*fr*3.93*x)*np.exp(-x*17)+.13*np.sin(2*np.pi*fr*9.2*x)*np.exp(-x*36))*np.minimum(1, x/.0015)*1.5
def bell(n, sec):
    x = tt(max(sec, 2.2)); fr = f(n)
    return (np.sin(2*np.pi*fr*x)*np.exp(-x*2.1)+.42*np.sin(2*np.pi*fr*2.003*x)*np.exp(-x*3.4)+.16*np.sin(2*np.pi*fr*4.1*x)*np.exp(-x*8))*np.minimum(1, x/.003)*np.clip((x[-1]-x)/.2, 0, 1)
def pad(n, sec):
    x = tt(sec+.5); fr = f(n)
    s = sum(np.sin(2*np.pi*fr*d*x)+.25*np.sin(4*np.pi*fr*d*x) for d in (.9975, 1.0025))
    return s*np.minimum(1, x/.25)*np.clip((x[-1]-x)/.45, 0, 1)*.5
def soft(n, sec):
    x = tt(max(sec, .5)); fr = f(n)
    return (np.sin(2*np.pi*fr*x)+.35*np.sin(4*np.pi*fr*x)+.12*np.sin(6*np.pi*fr*x))*np.exp(-x*2.4)*np.minimum(1, x/.005)*np.clip((x[-1]-x)/.08, 0, 1)
lead, ch, oct_, lv = {"city": (piano, piano, 0, .30), "wall": (marimba, marimba, 0, .34), "lake": (bell, pad, 12 if hi < 80 else 0, .25)}[SCENE]
downs = {round(b, 3) for b in beats}
for t, n, d in mel: add(mix, t, lead(n+oct_, max(d*1.5, .35)), lv*(1.13 if round(t, 3) in downs else 1))
for t, n, d, k in acc:
    if k == "bass": add(mix, t, soft(n, d) if SCENE != "city" else piano(n, d), .24)
    else: add(mix, t, ch(n, d if SCENE != "lake" else d*1.6), {"city": .075, "wall": .085, "lake": .035}[SCENE])
nr = np.random.default_rng(3)
if SCENE != "lake":
    x = tt(.22); kick = np.sin(2*np.pi*(48*x+5.5*(1-np.exp(-x*32))))*np.exp(-x*16); x = tt(.05)
    for i, b in enumerate(beats):
        if b < notes[0]["t"]+7 or b > notes[-1]["t"]-.1: continue
        add(perc, b, kick, .36); nx = beats[i+1] if i+1 < len(beats) else b+.5
        add(perc, (b+nx)/2, np.diff(nr.standard_normal(len(x)), prepend=0)*np.exp(-x*90), .02)
sec, wetg = {"city": (1.5, .22), "wall": (.9, .14), "lake": (2.8, .38)}[SCENE]
n = int(sec*SR); x = np.arange(n)/SR; ch2 = []
for s in (11, 12):
    ir = np.random.default_rng(s).standard_normal(n)*np.exp(-x*6.9/sec); ir = np.convolve(ir, np.ones(6)/6, "same"); ir[:int(.012*SR)] = 0; ir /= np.sqrt(np.sum(ir**2))
    N = 1 << (L+n).bit_length(); ch2.append(mix+wetg*np.fft.irfft(np.fft.rfft(mix, N)*np.fft.rfft(ir, N), N)[:L]+perc)
st = np.stack(ch2, 1)[:int(DUR*SR)]; st = np.tanh(st/np.max(np.abs(st))*1.4); st /= np.max(np.abs(st))*1.1
fd = int(1.1*SR); st[-fd:] *= np.linspace(1, 0, fd)[:, None]
with wave.open(f"{OUT}/audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())

T, by = SONGS[KEY]["title"], SONGS[KEY]["by"]
hook = {"city": "but the city plays it", "wall": "but every note paints", "lake": "but every note is a light"}[SCENE]
title = {"city": f"{T}, but every note lights up a city 🌃", "wall": f"{T}, but every note paints the wall 🎨", "lake": f"{T}, but every note releases a lantern 🏮"}[SCENE]
json.dump({"R": R, "duration": DUR, "notes": notes, "platforms": pl, "segments": segs, "beats": beats, "seed": SEED, "hook": f"{T}<br><b>{hook}</b>"}, open(f"{OUT}/timeline.json", "w"))
tags = ["shorts", "satisfying", "music", {"city": "piano", "wall": "marimba", "lake": "relaxing"}[SCENE], "animation"]
json.dump({"title": title, "description": f"Every bounce = one note 🎵 {T} ({by}).\nWhich song should be next? 👇\n\n"+" ".join("#"+x for x in tags), "tags": tags, "song": KEY, "scene": SCENE, "seed": SEED}, open(f"{OUT}/meta.json", "w"), ensure_ascii=False, indent=1)
print(KEY, SCENE, "note", len(notes), "durata", round(DUR, 1))
