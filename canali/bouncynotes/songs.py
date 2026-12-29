"""Libreria brani di pubblico dominio. Ogni brano -> (melodia, accompagnamento).
Melodia = eventi (t, midi, dur) : ogni nota = un rimbalzo.
Accompagnamento = eventi (t, midi, dur, strumento) : 'pad' | 'bass' | 'pluck' | 'jingle'.
"""
import re
NOTE = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def m(n):
    r = re.fullmatch(r"([A-G])([#b]?)(-?\d)", n)
    return 12*(int(r[3])+1) + NOTE[r[1]] + (1 if r[2]=="#" else -1 if r[2]=="b" else 0)

def seq(items, unit, t0=0.0):
    """items: [(nota|'R', unità)] -> eventi, tempo finale"""
    ev, t = [], t0
    for n, u in items:
        if n != "R": ev.append((t, m(n), u*unit))
        t += u*unit
    return ev, t

TRI = {"C":["C3","E3","G3"],"F":["F3","A3","C4"],"G":["G3","B3","D4"],"G7":["G3","B3","D4","F4"],
       "D7":["D3","F#3","A3","C4"],"D":["D3","F#3","A3"],"A7":["A3","C#4","E4","G4"],"B7":["B3","D#4","F#4","A4"],
       "Em":["E3","G3","B3"],"Am":["A3","C4","E4"],"E":["E3","G#3","B3"],"Bm":["B3","D4","F#4"],"F#":["F#3","A#3","C#4"]}
ROOT = {"C":"C2","F":"F2","G":"G2","G7":"G2","D7":"D2","D":"D2","A7":"A2","B7":"B2","Em":"E2","Am":"A2","E":"E2","Bm":"B2","F#":"F#2"}

def harmony(chords, unit, beats_per_bar, t0, bass_every=1, jingle=False):
    acc = []
    for i, c in enumerate(chords):
        st = t0 + i*beats_per_bar*unit
        for n in TRI[c]: acc.append((st, m(n), beats_per_bar*unit, "pad"))
        for k in range(0, beats_per_bar, bass_every):
            r = m(ROOT[c]) + (7 if (k//bass_every) % 2 else 0)
            acc.append((st + k*unit, r, unit*bass_every*.95, "bass"))
        if jingle:
            for k in range(beats_per_bar*2):
                acc.append((st + k*unit/2, 0, .1, "jingle"))
    return acc

def jingle_bells():
    u = 60/132
    A = [("E4",1),("E4",1),("E4",2),("E4",1),("E4",1),("E4",2),("E4",1),("G4",1),("C4",1.5),("D4",.5),("E4",4)]
    B1 = [("F4",1),("F4",1),("F4",1.5),("F4",.5),("F4",1),("E4",1),("E4",1),("E4",.5),("E4",.5),
          ("E4",1),("D4",1),("D4",1),("E4",1),("D4",2),("G4",2)]
    B2 = [("F4",1),("F4",1),("F4",1),("F4",1),("F4",1),("E4",1),("E4",1),("E4",.5),("E4",.5),
          ("G4",1),("G4",1),("F4",1),("D4",1),("C4",4)]
    mel, _ = seq(A+B1+A+B2, u)
    acc = harmony(["C","C","C","C","F","C","D7","G7","C","C","C","C","F","C","G7","C"], u, 4, 0, jingle=True)
    return mel, acc

def we_wish():
    u = 60/120
    line = [("D4",1),
            ("G4",1),("G4",.5),("A4",.5),("G4",.5),("F#4",.5), ("E4",1),("E4",1),("E4",1),
            ("A4",1),("A4",.5),("B4",.5),("A4",.5),("G4",.5), ("F#4",1),("D4",1),("D4",1),
            ("B4",1),("B4",.5),("C5",.5),("B4",.5),("A4",.5), ("G4",1),("E4",1),("D4",.5),("D4",.5),
            ("E4",1),("A4",1),("F#4",1), ("G4",3)]
    mel, t1 = seq(line, u)
    mel2, _ = seq(line[:-1] + [("G4",4)], u, t1)
    ch = ["G","C","A7","D","B7","Em","D","G"]
    acc = harmony(ch, u, 3, 1*u, jingle=True) + harmony(ch, u, 3, t1 + 1*u, jingle=True)
    return mel + mel2, acc

def silent_night():
    u = 60/195   # croma
    mel, _ = seq([("G4",3),("A4",1),("G4",2),("E4",6), ("G4",3),("A4",1),("G4",2),("E4",6),
                  ("D5",4),("D5",2),("B4",6), ("C5",4),("C5",2),("G4",6),
                  ("A4",4),("A4",2),("C5",3),("B4",1),("A4",2), ("G4",3),("A4",1),("G4",2),("E4",6),
                  ("A4",4),("A4",2),("C5",3),("B4",1),("A4",2), ("G4",3),("A4",1),("G4",2),("E4",6),
                  ("D5",4),("D5",2),("F5",3),("D5",1),("B4",2), ("C5",6),("E5",6),
                  ("C5",3),("G4",1),("E4",2),("G4",3),("F4",1),("D4",2), ("C4",12)], u)
    ch = ["C","C","G","C","F","C","F","C","G","C","C","C"]
    acc = []
    for i, c in enumerate(ch):
        st = i*12*u
        for n in TRI[c]: acc.append((st, m(n), 12*u, "pad"))
        arp = [m(TRI[c][0]) - 12, m(TRI[c][1]), m(TRI[c][2]), m(TRI[c][1])]
        for k in range(4):   # arpeggio dolce
            acc.append((st + k*3*u, arp[k], 3*u, "pluck"))
    return mel, acc

def fur_elise():
    u = 60/400   # semicroma
    trill = [("E5",1),("D#5",1),("E5",1),("B4",1),("D5",1),("C5",1)]
    body = trill + [("A4",3),("C4",1),("E4",1),("A4",1), ("B4",3),("E4",1),("G#4",1),("B4",1),
                    ("C5",3),("E4",1),("E5",1),("D#5",1)] + trill + \
           [("A4",3),("C4",1),("E4",1),("A4",1), ("B4",3),("E4",1),("C5",1),("B4",1)]
    p1 = [("E5",1),("D#5",1)] + body + [("A4",4),("E5",1),("D#5",1)]
    p2 = body + [("A4",8)]
    mel, _ = seq(p1 + p2, u)
    lhA = [("A2",1),("E3",1),("A3",1),("R",3)]; lhE = [("E2",1),("E3",1),("G#3",1),("R",3)]
    lh_body = [("R",6)] + lhA + lhE + lhA + [("R",6)] + lhA + lhE + lhA
    lh, _ = seq([("R",2)] + lh_body + lh_body, u)
    return mel, [(t, n, d*2.5, "pluck") for t, n, d in lh]

def mountain_king():
    phrase = [("B3",1),("C#4",1),("D4",1),("E4",1),("F#4",1),("D4",1),("F#4",2),
              ("F4",1),("C#4",1),("F4",2),("E4",1),("C4",1),("E4",2),
              ("B3",1),("C#4",1),("D4",1),("E4",1),("F#4",1),("D4",1),("F#4",1),("B4",1),
              ("A4",1),("F#4",1),("D4",1),("F#4",1),("A4",4)]
    mel, acc, t = [], [], 0.0
    for rep, (bpm, oct) in enumerate([(120,0),(138,0),(160,12),(185,12)]):
        u = 60/bpm/2
        ev, t1 = seq(phrase, u, t)
        mel += [(a, n+oct, d) for a, n, d in ev]
        for k in range(16):   # basso staccato a semiminime
            acc.append((t + k*2*u, m("B2") if (k//4) % 2 == 0 else m("F#2"), u*1.4, "bass"))
        t = t1
    mel.append((t, m("B4")+12, 1.0))
    acc.append((t, m("B1"), 1.5, "bass"))
    return mel, acc

SONGS = {
    "jingle_bells":   dict(fn=jingle_bells,  title="Jingle Bells",                  inst="bell",  xmas=True),
    "we_wish":        dict(fn=we_wish,       title="We Wish You a Merry Christmas", inst="bell",  xmas=True),
    "silent_night":   dict(fn=silent_night,  title="Silent Night",                  inst="bell",  xmas=True),
    "fur_elise":      dict(fn=fur_elise,     title="Für Elise",                     inst="piano", xmas=False),
    "mountain_king":  dict(fn=mountain_king, title="In the Hall of the Mountain King", inst="pluck", xmas=False),
}
