"""Crea un video del calendario. Uso: python3 crea.py <riga>   (1 = primo video del calendario)
Risultato in uscita/: il video, un .txt con titolo e descrizione, un'anteprima .jpg."""
import csv, json, os, shutil, subprocess, sys
QUI = os.path.dirname(os.path.abspath(__file__)); n = int(sys.argv[1])
r = list(csv.DictReader(open(f"{QUI}/calendario.csv", encoding="utf-8-sig")))[n-1]
out, V2, U = f"{QUI}/v/{n:02d}", f"{QUI}/v2", f"{QUI}/uscita"; os.makedirs(U, exist_ok=True)
subprocess.run([sys.executable, "gen2.py", r["brano"], r["scena"], str(n), out], cwd=V2, check=True)
subprocess.run(["node", "render2.js", r["scena"]+".html", out, "60"], cwd=V2, check=True)
d = json.load(open(f"{out}/timeline.json"))["duration"]; m = json.load(open(f"{out}/meta.json"))
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f"{out}/video.mp4"]))
assert abs(float(info["format"]["duration"]) - d) < .5 and {s["codec_type"] for s in info["streams"]} == {"video", "audio"}, "video incompleto"
nome = f"{n:02d}_{r['data']}_{r['ora_italiana'].replace(':', '-')}_{r['brano']}_{r['scena']}"
shutil.copy(f"{out}/video.mp4", f"{U}/{nome}.mp4")
open(f"{U}/{nome}.txt", "w").write(m["title"] + "\n\n" + m["description"] + "\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{out}/video.mp4", "-vf", f"fps=4/{d},scale=180:-1,tile=4x1", "-frames:v", "1", f"{U}/{nome}.jpg"], check=True)
print("pronto:", nome)
