"""Cut the interview into the A-roll from edl.json, with Puan Edlin's voice cleaned.

Only her phrases are kept, so the interviewer's voice is gone with the cuts.
Voice chain: rumble/hiss filter, light denoise, de-mud + presence EQ,
compressor and dynamic leveller (her level swings ~15 LU in the source),
then loudness -14 LUFS / -1.5 dBTP.

Each cut is encoded on its own (seeking the source), then joined, so memory
stays flat however the cuts jump around the source.

Usage: python3 tools/cut_aroll.py <source.MOV> <edl.json> <out.mp4> <work dir>
"""
import json
import os
import subprocess
import sys

VOICE = (
    "highpass=f=80,lowpass=f=12000,afftdn=nf=-25:tn=1,"
    "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3000:t=q:w=1.5:g=3,"
    "acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=4,"
    "dynaudnorm=f=250:g=15:p=0.9:m=8,"
    "loudnorm=I=-14:TP=-1.5:LRA=7"
)
EDGE = 0.008  # fade at every join so cuts do not click
FPS = 24


def run(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main(src, edl_path, out, work):
    os.makedirs(work, exist_ok=True)
    cuts = json.load(open(edl_path))["cuts"]
    vlist, alist = [], []
    for i, c in enumerate(cuts):
        # Snap to the frame grid so picture and sound stay the same length.
        start = c["in"]  # already on the frame grid (build_edl.py)
        frames = round((c["out"] - c["in"]) * FPS)
        d = frames / FPS
        v, a = f"{work}/v{i:03d}.mp4", f"{work}/a{i:03d}.wav"
        run("-ss", f"{start:.4f}", "-i", src, "-frames:v", str(frames), "-an",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-pix_fmt", "yuv420p", "-g", str(FPS), v)
        run("-ss", f"{start:.4f}", "-t", f"{d:.4f}", "-i", src, "-vn", "-ac", "1", "-ar", "48000",
            "-af", f"volume={c.get('gain', 0)}dB,apad,atrim=0:{d:.4f},afade=t=in:d={EDGE},afade=t=out:st={d - EDGE:.4f}:d={EDGE}", a)
        vlist.append(v)
        alist.append(a)
    with open(f"{work}/v.txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in vlist)
    with open(f"{work}/a.txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in alist)
    run("-f", "concat", "-safe", "0", "-i", f"{work}/a.txt", "-af", VOICE, "-ar", "48000", f"{work}/voice.wav")
    run("-f", "concat", "-safe", "0", "-i", f"{work}/v.txt", "-i", f"{work}/voice.wav",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
