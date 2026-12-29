"""15 brani di pubblico dominio (autori morti da oltre 70 anni o canti tradizionali).
Ogni brano: melodia "NOTA:durata" (R = pausa), accordi per battuta ("Am,E" = mezza e mezza), unita' in secondi.
load(key) -> (melodia [(t,midi,dur)], bassi/accordi [(t,midi,dur,tipo)], battiti)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from songs import m, fur_elise, mountain_king

PC = {"C":0,"C#":1,"D":2,"D#":3,"E":4,"F":5,"F#":6,"G":7,"G#":8,"A":9,"Bb":10,"B":11}
def chord(c):
    r = c[:2] if len(c) > 1 and c[1] in "#b" else c[0]; q = c[len(r):]
    iv = {"":[0,4,7],"m":[0,3,7],"7":[0,4,10]}[q]; root = PC[r]
    return 36 + root + (12 if root < 4 else 0), sorted(55 + (root + i - 55) % 12 for i in iv)

def P(s): return [(x.split(":")[0], float(x.split(":")[1])) for x in s.replace("|", " ").split()]
def up(p, k): return [(n if n == "R" else (m(n) if isinstance(n, str) else n) + k, d) for n, d in p]
def split(p, lim): # le note lunghe diventano due: la ripetizione si anima
    out = []
    for n, d in p: out += [(n, d/2)]*2 if d >= lim and n != "R" else [(n, d)]
    return out
def total(p): return sum(d for _, d in p)

# ---- melodie ----
_run = "B4:1 A4:1 G#4:1 A4:1 C5:4 D5:1 C5:1 B4:1 C5:1 E5:4 F5:1 E5:1 D#5:1 E5:1 B5:1 A5:1 G#5:1 A5:1 B5:1 A5:1 G#5:1 A5:1 "
_tA = _run + "C6:4 A5:2 C6:2 B5:2 A5:2 G5:2 A5:2 B5:2 A5:2 G5:2 A5:2 B5:2 A5:2 G5:2 F#5:2 E5:4 "
_tB = ("E5:2 F5:2 G5:2 G5:2 A5:1 G5:1 F5:1 E5:1 D5:4 E5:2 F5:2 G5:2 G5:2 A5:1 G5:1 F5:1 E5:1 D5:4 C5:2 D5:2 "
       "E5:2 E5:2 F5:1 E5:1 D5:1 C5:1 B4:4 C5:2 D5:2 E5:2 E5:2 F5:1 E5:1 D5:1 C5:1 B4:4 ")
_tC = _run + "C6:4 A5:2 B5:2 C6:2 B5:2 A5:2 G#5:2 A5:2 E5:2 F5:2 D5:2 C5:4 B4:1 A4:1 B4:2 A4:4"
_ode1 = "F#4:1 F#4:1 G4:1 A4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 D4:1 E4:1 F#4:1 F#4:1.5 E4:.5 E4:2 "
_ode2 = "F#4:1 F#4:1 G4:1 A4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 D4:1 E4:1 F#4:1 E4:1.5 D4:.5 D4:2 "
_ode3 = "E4:1 E4:1 F#4:1 D4:1 E4:1 F#4:.5 G4:.5 F#4:1 D4:1 E4:1 F#4:.5 G4:.5 F#4:1 E4:1 D4:1 E4:1 A3:2 "
_can = "C4:2 D4:.5 F4:.5 E4:.5 D4:.5 G4:1 G4:1 G4:.5 A4:.5 E4:.5 F4:.5 D4:1 D4:1 D4:.5 F4:.5 E4:.5 D4:.5 C4:.5 C5:.5 B4:.5 A4:.5 G4:.5 F4:.5 E4:.5 D4:.5 "
_cn1 = "F#5:2 E5:2 D5:2 C#5:2 B4:2 A4:2 B4:2 C#5:2 "
_cn2 = ("D4:.5 F#4:.5 A4:.5 G4:.5 F#4:.5 D4:.5 F#4:.5 E4:.5 D4:.5 B3:.5 D4:.5 A4:.5 G4:.5 B4:.5 A4:.5 G4:.5 "
        "F#4:.5 D4:.5 E4:.5 C#5:.5 D5:.5 F#5:.5 A5:.5 A4:.5 B4:.5 G4:.5 A4:.5 F#4:.5 D4:.5 D5:.5 D5:.75 C#5:.25 ")
_cn3 = ("A5:.5 F#5:.25 G5:.25 A5:.5 F#5:.25 G5:.25 A5:.25 A4:.25 B4:.25 C#5:.25 D5:.25 E5:.25 F#5:.25 G5:.25 "
        "F#5:.5 D5:.25 E5:.25 F#5:.5 F#4:.25 G4:.25 A4:.25 B4:.25 A4:.25 G4:.25 A4:.25 F#4:.25 G4:.25 A4:.25 "
        "G4:.5 B4:.25 A4:.25 G4:.5 F#4:.25 E4:.25 F#4:.25 E4:.25 D4:.25 E4:.25 F#4:.25 G4:.25 A4:.25 B4:.25 "
        "G4:.5 B4:.25 A4:.25 B4:.5 C#5:.25 D5:.25 A4:.25 B4:.25 C#5:.25 D5:.25 E5:.25 F#5:.25 G5:.25 A5:.25 ")
_gr = ("A4:1 C5:2 D5:1 E5:1.5 F#5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:2 A4:1 A4:1.5 G#4:.5 A4:1 B4:2 G#4:1 E4:2 A4:1 "
       "C5:2 D5:1 E5:1.5 F#5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:1.5 B4:.5 A4:1 G#4:1.5 F#4:.5 G#4:1 A4:3 A4:3 "
       "G5:3 G5:1.5 F#5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:2 A4:1 A4:1.5 G#4:.5 A4:1 B4:2 G#4:1 E4:3 "
       "G5:3 G5:1.5 F#5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:1.5 B4:.5 A4:1 G#4:1.5 F#4:.5 G#4:1 A4:3")
_sp1 = "G#5:.5 G#5:.5 G#5:.5 F#5:.25 E5:.25 B5:1.5 B5:.25 A5:.25 "
_spA = _sp1*2 + "G#5:.5 A5:.25 B5:.25 A5:.5 G#5:.5 F#5:.5 D#5:.5 B4:.5 E5:.5 "
_sp2 = "B5:.5 A5:.25 G#5:.25 A5:.5 B5:.5 C#6:.5 B5:1 E5:.5 "
_spB = _sp2*2 + "C#6:.5 B5:.5 A5:.5 G#5:.5 F#5:1 E5:.5 E5:.5 "
_sw = "E5:2 A4:.5 B4:.5 C5:.5 D5:.5 E5:1.5 C5:.5 E5:1.5 C5:.5 E5:1.5 A4:.5 C5:.5 A4:.5 F4:.5 C5:.5 A4:1 E4:1 C4:1 E4:1 "
_mn = ("D5:1 G4:.5 A4:.5 B4:.5 C5:.5 D5:1 G4:1 G4:1 E5:1 C5:.5 D5:.5 E5:.5 F#5:.5 G5:1 G4:1 G4:1 C5:1 D5:.5 C5:.5 B4:.5 A4:.5 B4:1 C5:.5 B4:.5 A4:.5 G4:.5 ")
_mn2 = ("B5:1 G5:.5 A5:.5 B5:.5 G5:.5 A5:1 D5:.5 E5:.5 F#5:.5 D5:.5 G5:1 E5:.5 F#5:.5 G5:.5 D5:.5 C#5:1 B4:.5 C#5:.5 A4:1 "
        "A4:.5 B4:.5 C#5:.5 D5:.5 E5:.5 F#5:.5 G5:1 F#5:1 E5:1 F#5:1 A4:1 C#5:1 D5:3 "
        "D5:1 G4:.5 F#4:.5 G4:1 E5:1 G4:.5 F#4:.5 G4:1 D5:1 C5:1 B4:1 A4:.5 G4:.5 F#4:.5 G4:.5 A4:1 "
        "D4:.5 E4:.5 F#4:.5 G4:.5 A4:.5 B4:.5 C5:1 B4:1 A4:1 B4:.5 D5:.5 G4:1 F#4:1 G4:3")
_au = ("C4:1 F4:1.5 F4:.5 F4:1 A4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 F4:.5 A4:1 C5:1 D5:3 D5:1 "
       "C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3 D5:1 "
       "C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 D5:1 C5:1.5 A4:.5 A4:1 C5:1 D5:3 D5:1 "
       "C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3")
_ag = ("D4:1 G4:2 B4:.5 G4:.5 B4:2 A4:1 G4:2 E4:1 D4:2 D4:1 G4:2 B4:.5 G4:.5 B4:2 A4:1 D5:2 G4:1 B4:1 D5:1 B4:1 "
       "D5:2 B4:.5 G4:.5 B4:2 A4:1 G4:2 E4:1 D4:2 D4:1 G4:2 B4:.5 G4:.5 B4:2 A4:1 G4:2 D4:1 G4:3")
_e1 = "E4:1 C5:2 E4:1 C5:2 E4:1 C5:6 C5:1 D5:1 D#5:1 E5:1 C5:1 D5:1 E5:2 B4:1 D5:2 "
_e2 = "C5:6 D4:1 D#4:1 E4:1 C5:2 E4:1 C5:2 E4:1 C5:7 A4:1 G4:1 F#4:1 A4:1 C5:1 E5:2 D5:1 C5:1 A4:1 D5:6 D4:1 D#4:1 "
_e3 = _e1 + "C5:6 C5:1 D5:1 E5:1 C5:1 D5:1 E5:2 C5:1 D5:1 C5:1 E5:1 C5:1 D5:1 E5:2 C5:1 D5:1 C5:1 E5:1 C5:1 D5:1 E5:2 B4:1 D5:2 "
_dsv = "A4:1 A4:.5 A4:.5 A4:1 A4:.5 A4:.5 A4:1 D4:1 F4:1 A4:1 G4:1 G4:.5 G4:.5 G4:1 G4:.5 G4:.5 G4:1 C4:1 E4:1 G4:1 A4:1 A4:.5 A4:.5 A4:1 A4:.5 A4:.5 A4:1 B4:1 C5:1 D5:1 C5:1 A4:1 G4:1 E4:1 D4:2 D4:2 "
_dsc = "A4:2 A4:1.5 A4:.5 A4:1 D4:1 F4:1 A4:1 G4:2 G4:1.5 G4:.5 G4:1 C4:1 E4:1 G4:1 A4:2 A4:1.5 A4:.5 A4:1 B4:1 C5:1 D5:1 C5:1 A4:1 G4:1 E4:1 D4:2 D4:2 "
_os = "E4:1 G4:1 G4:1.5 A4:.5 G4:1 E4:1 C4:1.5 D4:.5 E4:1 E4:1 D4:1 C4:1 D4:3 C4:.5 D4:.5 E4:1 G4:1 G4:1.5 A4:.5 G4:1 E4:1 C4:1.5 D4:.5 E4:1 E4:1 D4:1 D4:1 "
_osc = "F4:2 F4:2 A4:1 A4:2 A4:1 G4:1 G4:1 E4:1 C4:1 D4:3 C4:.5 D4:.5 "
_os2 = "E4:1 G4:1 G4:1.5 A4:.5 G4:1 E4:1 C4:1.5 D4:.5 E4:1 E4:1 D4:1 D4:1 C4:4"

hA = "Am Am Am Am Em Em Em,B7 Em "
# key: titolo, melodia, accordi, lunghezza battuta, levare, secondi per unita', battiti di basso per battuta
def S(title, mel, ch, bar, pick, u, step, by): return dict(title=title, mel=mel, ch=ch.split(), bar=bar, pick=pick, u=u, step=step, by=by)
SONGS = {
 "turkish_march": S("Turkish March", P(_tA*2+_tB+_tC), hA*2+"C G C G Am E Am E Am Am Am F Am Am,Dm Am,E Am", 8, 4, .1415, 2, "Mozart, Rondo alla Turca"),
 "ode_to_joy": S("Ode to Joy", P(_ode1+_ode2+_ode3+_ode2)+up(split(P(_ode3+_ode2), 1), 12), "D A D A D A D A,D A A A E,A D A D A,D A A A E,A D A D A,D", 4, 0, .40, 1, "Beethoven"),
 "can_can": S("Can-Can", P(_can*2)+up(P(_can), 5)+up(P(_can), 12)+P(_can)+up(P(_can), 12)+[("C5", 2)], ("C G7 C C G7 G7 C G7 "*2+"F C7 F F C7 C7 F C7 "+"C G7 C C G7 G7 C G7 "*3+"C"), 2, 0, .37, .5, "Offenbach"),
 "canon_in_d": S("Canon in D", P(_cn1+_cn2+_cn3+"F#5:2"), "D,A Bm,F#m G,D G,A "*3+"D", 4, 0, .70, 1, "Pachelbel"),
 "greensleeves": S("Greensleeves", P(_gr), "Am G Am E Am G Am,E Am C G Am E C G Am,E Am", 6, 1, .35, 1.5, "traditional"),
 "spring": S("Spring", P("E5:.5 "+(_spA*2)+(_spB*2)+"E5:2"), "E E E,B "*2+"E E A,B "*2+"E", 4, .5, .60, 1, "Vivaldi, The Four Seasons"),
 "swan_lake": S("Swan Lake", P(_sw)+split(P(_sw), 1.5)+up(split(P(_sw), 1), 12)+[("A5", 2)], "Am Am Am,F Am "*3+"Am", 4, 0, .62, .5, "Tchaikovsky"),
 "minuet_in_g": S("Minuet in G", P(_mn+"F#4:1 G4:.5 A4:.5 B4:.5 G4:.5 A4:3 "+_mn+"A4:1 B4:.5 A4:.5 G4:.5 F#4:.5 G4:3 "+_mn2), "G G C G Am G D D G G C G Am G D G G D Em A A A D D G C G D D D7 G,D G", 3, 0, .375, 1, "Petzold"),
 "auld_lang_syne": S("Auld Lang Syne", P(_au), "F C F Bb F C Bb,C F F C F Bb F C Bb,C F", 4, 1, .57, 1, "traditional"),
 "amazing_grace": S("Amazing Grace", P(_ag), "G G C G G G D D G G C G G D G G", 3, 1, .70, 1, "traditional"),
 "the_entertainer": S("The Entertainer", P("D4:1 D#4:1 "+_e1+_e2+_e3+"C5:6 D4:1 D#4:1 ")+up(P(_e3+"C5:4"), 12), "C F C,G7 C C Am D7 G7 C F C,G7 C C C C,G7 C C F C,G7 C C C C,G7 C", 8, 2, .165, 2, "Scott Joplin"),
 "drunken_sailor": S("Drunken Sailor", P(_dsv+_dsc)+up(P(_dsv+_dsc), 12)+[("D5", 2)], "Dm Dm C C Dm Dm C Dm "*4+"Dm", 4, 0, .24, 1, "traditional sea shanty"),
 "oh_susanna": S("Oh! Susanna", P("C4:.5 D4:.5 "+_os+"C4:3 C4:.5 D4:.5 "+_os+"C4:4 "+_osc+_os2), "C C C G C C C,G C C C C G C C C,G C F F C G C C C,G C", 4, 1, .34, 1, "Stephen Foster"),
 "fur_elise": dict(title="Für Elise", fn=fur_elise, k=1.32, by="Beethoven"),
 "mountain_king": dict(title="In the Hall of the Mountain King", fn=mountain_king, k=1.08, by="Grieg"),
}

def load(key):
    s = SONGS[key]
    if "fn" in s:
        a, b = s["fn"](); k = s["k"]
        return [(t*k, n, d*k) for t, n, d in a], [(t*k, n, d*k, "bass") for t, n, d, i in b], sorted({round(t*k, 4) for t, *_ in b})
    u, t, mel = s["u"], 0.0, []
    for n, d in s["mel"]:
        if n != "R": mel.append((t*u, m(n) if isinstance(n, str) else n, d*u))
        t += d
    full = (t - s["pick"]) / s["bar"]
    assert -1.01 < full - len(s["ch"]) < .01, (key, full, len(s["ch"]))
    acc, beats = [], []
    for i, c in enumerate(s["ch"]):
        cs = c.split(","); st = s["pick"] + i*s["bar"]; n = round(s["bar"]/s["step"])
        for k in range(n):
            q = st + k*s["step"]
            if q > t - .01: break
            root, tri = chord(cs[min(len(cs)-1, int(k*len(cs)/n))]); nb = s["step"]*u
            strong = k == 0 or (len(cs) > 1 and k == (n+1)//2) or (n >= 4 and k == n//2)
            if strong: acc.append((q*u, root, nb*1.7, "bass")); beats.append(q*u)
            else: acc += [(q*u, x, nb*.9, "chord") for x in tri]
    return mel, acc, beats

if __name__ == "__main__":
    for k in SONGS:
        a, b, c = load(k); ds = [a[i][0]-a[i-1][0] for i in range(1, len(a))]
        print(f"{k:16s} note={len(a):4d} durata={a[-1][0]+a[-1][2]:5.1f}s min={min(ds):.2f} max={max(ds):.2f} estensione={min(x[1] for x in a)}-{max(x[1] for x in a)}")
