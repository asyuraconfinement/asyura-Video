"""Cut the interview proxy down to the used ranges (+ handles) as one selects file,
and record where each EDL clip lives inside it (data-media-start)."""
import json, subprocess, sys
WORK, OUT = sys.argv[1], sys.argv[2]
HANDLE = 0.30
e = json.load(open(f"{WORK}/edl.json"))
# merge overlapping/adjacent source ranges so the selects file stays small
rngs = sorted((c["src"] - HANDLE, c["src"] + c["dur"] + HANDLE) for c in e["clips"])
merged = []
for a, b in rngs:
    a = max(a, 0)
    if merged and a <= merged[-1][1] + 0.5: merged[-1][1] = max(merged[-1][1], b)
    else: merged.append([a, b])
pos, table = 0.0, []
for a, b in merged:
    table.append({"src_in": round(a, 3), "src_out": round(b, 3), "sel_in": round(pos, 3)}); pos += b - a
for c in e["clips"]:
    r = next(r for r in table if r["src_in"] <= c["src"] < r["src_out"])
    c["media_start"] = round(r["sel_in"] + c["src"] - r["src_in"], 3)
json.dump(e, open(f"{WORK}/edl.json", "w"), indent=1)
json.dump(table, open(f"{WORK}/selects_table.json", "w"), indent=1)
# exact-frame trims, one range at a time (re-encoded), then a stream-copy concat
import os
tmp = f"{WORK}/sel_parts"; os.makedirs(tmp, exist_ok=True)
for i, r in enumerate(table):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(r["src_in"]), "-i", f"{WORK}/interview_proxy.mp4", "-t", str(round(r["src_out"] - r["src_in"], 3)),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-g", "15", "-keyint_min", "15", "-sc_threshold", "0",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", f"{tmp}/p{i:02d}.mp4"], check=True)
open(f"{tmp}/list.txt", "w").write("".join(f"file 'p{i:02d}.mp4'\n" for i in range(len(table))))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", "-movflags", "+faststart", OUT], check=True)
# concat drifts if a part's real length differs from the request: re-anchor every clip on measured part lengths
pos = 0.0
for i, r in enumerate(table):
    r["sel_in"] = round(pos, 3)
    pos += float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{tmp}/p{i:02d}.mp4"],
                                capture_output=True, text=True, check=True).stdout)
for c in e["clips"]:
    r = next(r for r in table if r["src_in"] <= c["src"] < r["src_out"])
    c["media_start"] = round(r["sel_in"] + c["src"] - r["src_in"], 3)
json.dump(e, open(f"{WORK}/edl.json", "w"), indent=1)
json.dump(table, open(f"{WORK}/selects_table.json", "w"), indent=1)
print(len(table), "ranges,", round(pos, 2), "s selects")
