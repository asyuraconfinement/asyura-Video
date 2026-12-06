"""Anchor each B-roll shot (tools/broll.json) to caption words in the EDL, close tiny gaps,
and (re)encode the trimmed shots into the project. Writes broll_timed.json."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
WORK, PROJ, SRC = sys.argv[1], sys.argv[2], sys.argv[3]
e = json.load(open(f"{WORK}/edl.json")); B = json.load(open(f"{PROJ}/../tools/broll.json"))
W = e["words"]
for b in B:
    ws = [w for w in W if w["section"] == b["sec"]]
    i0 = [i for i, w in enumerate(ws) if w["text"] == b["from"]][b.get("n", 1) - 1]
    j = next(j for j in range(i0, len(ws)) if ws[j]["text"] == b["to"])
    b["at"] = round(ws[i0]["start"] - 0.08, 2); b["dur"] = round(ws[j]["end"] - ws[i0]["start"] + 0.25, 2)
B.sort(key=lambda b: b["at"])
for a, b in zip(B, B[1:]):
    if b["at"] - (a["at"] + a["dur"]) < 0.45: a["dur"] = round(b["at"] - a["at"], 2)
json.dump(B, open(f"{WORK}/broll_timed.json", "w"), indent=1)
def enc(b):
    return subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(b["in"]), "-t", str(b["dur"] + 0.6), "-i", f"{SRC}/{b['src']}.src", "-an",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-g", "15", "-keyint_min", "15", "-sc_threshold", "0",
        "-movflags", "+faststart", f"{PROJ}/assets/broll/{b['id']}.mp4"]).returncode
with ThreadPoolExecutor(3) as ex: print("encoded", list(ex.map(enc, B)))
for b in B: print(b["id"], b["at"], b["dur"], b["why"])
