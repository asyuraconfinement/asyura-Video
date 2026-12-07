"""Build the cut list (EDL) for the Puan Edlin review from the word-level transcript.

Keeps only Puan Edlin's chosen phrases, trims hesitation hidden inside
over-long words, and shortens every pause so nothing longer than ~0.25 s
survives (the brief asks for none over 0.5 s).

Usage: python3 tools/build_edl.py <merged_transcript.json> <audio48k.wav> <out edl.json>
"""
import json
import sys
import wave

import numpy as np

# (first word start, last word start, section, zoom[, gain dB, text]). Zoom = punch-in factor.
# With text, the entry is one hand-timed word (source in/out) instead of transcript words.
PHRASES = [
    # HOOK
    (9.52, 13.56, "hook", 1.35),        # very very last minute saya nak dapat, sebab emergency c-section kan hari tu
    (191.55, 192.61, "hook", 1.6),      # kakak pun bertukar jadi
    (193.77, 194.67, "hook", 1.6),      # orang jaga baby
    (195.35, 196.77, "hook", 1.6),      # for hours, dekat hospital
    # How she found Asyura
    (14.56, 15.56, "found", 1.0),       # tengok dekat instagram
    (17.54, 18.22, "found", 1.0),       # tengok review semua
    (20.46, 20.46, "found", 1.0),       # alhamdulillah
    # Treatment & care
    (42.61, 47.85, "care", 1.3),        # pagi saya bangun dia dah prepare everything, makan pun dah, tak payah fikir sangat
    (51.73, 56.35, "care", 1.0),        # jadual rawatan itu memang sama everyday lah, dari pagi ke petang
    # Food
    (68.37, 72.27, "food", 1.0),        # saya nak kurangkan berat badan sikit, so kakak tahu porsi nasi macam mana
    (73.45, 75.29, "food", 1.3),        # malam-malam saya tak makan nasi sangat, dia pun tahu
    (76.17, 77.35, "food", 1.35),       # dia cukup-cukupkan lauk tu
    (78.83, 80.57, "food", 1.0),        # berjaya sikit lah turun-turun tu
    # Daily routine
    (101.03, 105.85, "routine", 1.0),   # selalunya saya sebelum subuh dah bangun sebab tukar shift dengan suami
    (113.86, 114.60, "routine", 1.3),   # selalu bertembung dekat dapur
    (116.28, 118.50, "routine", 1.3),   # akak akan beritahu lah
    (118.68, 121.28, "routine", 1.0),   # mandian herba dah siap, boleh mandi
    (122.90, 124.26, "routine", 1.3),   # lepas tu baby dah susu
    (124.96, 127.28, "routine", 1.3),   # dah tidur, kita orang buat rawatan lah
    (130.30, 130.98, "routine", 1.3),   # urut semua
    (141.80, 146.50, "routine", 1.0),   # lepas habis tu saya rehat sekejap dan kakak prepare makan lunch
    (156.16, 157.38, "routine", 1.0),   # kakak sediakan makanan semua
    (157.68, 162.30, "routine", 1.35),  # kalau ada baju nak kena basuh kakak tahulah
    # Rating
    (174.27, 174.97, "rating", 1.6, 6.0, "lima"),  # "lima" -- said softly, so taken by hand from the waveform (+6 dB)
    (183.15, 185.33, "rating", 1.3),    # kakak very accommodative lah
    (186.49, 189.95, "rating", 1.0),    # kakak faham lah kenapa saya tak boleh buat ni, buat itu semua
    # Close
    (204.28, 205.24, "close", 1.0),     # panggil je akak
    (207.18, 207.72, "close", 1.35),    # ambil baby
    (208.74, 209.50, "close", 1.35),    # senang sikit lah
]

# Words dropped inside a phrase (fillers / repeats), by start time.
DROP = {11.70}  # second "sebab"

# Caption spelling fixes (whisper -> what was said).
FIX = {
    "seaside": "C-SECTION", "akak": "KAKAK", "-pagi": "PAGI", "-cukupkan": "CUKUPKAN",
    "-turun": "TURUN", "-malam": "MALAM", "porsi": "PORSI", "lima": "5",
}

MAX_GAP = 0.25     # pauses longer than this are cut
KEEP_TAIL = 0.10   # audio kept after a word before a cut
KEEP_HEAD = 0.06   # audio kept before a word after a cut
FRAME = 0.01
FPS = 24


def load_energy(path):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = int(sr * FRAME)
    x = x[: len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-9)


def main(tr_path, wav_path, out_path):
    segs = json.load(open(tr_path))
    words = [w for s in segs for w in s["words"]]
    db = load_energy(wav_path)
    floor = np.percentile(db, 10)
    thr = floor + 10

    def voiced(t):
        i = int(t / FRAME)
        return 0 <= i < len(db) and db[i] > thr

    kept = []
    for ph in PHRASES:
        a, b, sec, zoom = ph[:4]
        gain = ph[4] if len(ph) > 4 else 0.0
        if len(ph) > 5:
            kept.append({"s": a, "e": b, "text": ph[5], "sec": sec, "zoom": zoom, "gain": gain})
            continue
        for w in words:
            if a - 0.005 <= w["s"] <= b + 0.005 and round(w["s"], 2) not in DROP:
                s, e = w["s"], w["e"]
                text = w["w"].strip()
                # Hesitation ("erm", held breath) hides in an over-long word: keep only its tail.
                expect = 0.075 * len(text.strip(",.?-")) + 0.15
                if e - s > expect + 0.3:
                    s = e - (expect + 0.1)
                # Skip leading silence, never clip a voiced onset.
                t = s
                while t < e - 0.1 and not voiced(t):
                    t += FRAME
                s = t
                while s - FRAME > w["s"] - 0.12 and voiced(s - FRAME):
                    s -= FRAME
                t = e
                while t > s + 0.1 and not voiced(t - FRAME):
                    t -= FRAME
                e = min(t + 0.04, w["e"] + 0.08)
                kept.append({"s": s, "e": e, "text": text, "sec": sec, "zoom": zoom, "gain": gain})

    # Group words into continuous source segments.
    out = []
    for w in kept:
        if out and w["s"] - out[-1]["out"] <= MAX_GAP and w["sec"] == out[-1]["sec"] and w["zoom"] == out[-1]["zoom"] and w["gain"] == out[-1]["gain"] and w["s"] > out[-1]["in"]:
            out[-1]["out"] = max(out[-1]["out"], w["e"])
            out[-1]["words"].append(w)
        else:
            out.append({"in": w["s"], "out": w["e"], "sec": w["sec"], "zoom": w["zoom"], "gain": w["gain"], "words": [w]})
    for i, seg in enumerate(out):
        seg["in"] = max(0.0, seg["in"] - KEEP_HEAD)
        seg["out"] = seg["out"] + KEEP_TAIL
        # Never replay source audio: a segment may not start before the previous one ended.
        if i and out[i - 1]["out"] > seg["in"] and out[i - 1]["in"] < seg["in"]:
            mid = (out[i - 1]["out"] - KEEP_TAIL + seg["in"] + KEEP_HEAD) / 2
            out[i - 1]["out"], seg["in"] = mid, mid

    # Snap to the 24 fps frame grid (cut_aroll.py cuts on the same grid).
    for seg in out:
        seg["in"] = round(seg["in"] * FPS) / FPS
        seg["out"] = seg["in"] + max(1, round((seg["out"] - seg["in"]) * FPS)) / FPS

    # Map to output time.
    t = 0.0
    cap_words, sections, cuts = [], [], []
    for seg in out:
        dur = seg["out"] - seg["in"]
        for w in seg["words"]:
            raw = w["text"].strip(",.?").lower()
            txt = FIX.get(raw, FIX.get(w["text"].lower(), raw)).upper()
            cap_words.append({"text": txt, "start": round(t + w["s"] - seg["in"], 3), "end": round(t + w["e"] - seg["in"], 3), "sec": seg["sec"]})
        if not sections or sections[-1]["sec"] != seg["sec"]:
            sections.append({"sec": seg["sec"], "start": round(t, 3)})
        cuts.append({"in": round(seg["in"], 3), "out": round(seg["out"], 3), "at": round(t, 3), "zoom": seg["zoom"], "sec": seg["sec"], "gain": seg["gain"], "src": [round(w["s"], 3) for w in seg["words"]][:1]})
        t += dur
    for i, s in enumerate(sections):
        s["end"] = sections[i + 1]["start"] if i + 1 < len(sections) else round(t, 3)

    json.dump({"duration": round(t, 3), "cuts": cuts, "sections": sections, "words": cap_words}, open(out_path, "w"), indent=1, ensure_ascii=False)
    print(f"{len(cuts)} cuts, speech {t:.2f}s")
    for s in sections:
        print(f"  {s['sec']:8s} {s['start']:6.2f}-{s['end']:6.2f}")
    print(" ".join(w["text"] for w in cap_words))


if __name__ == "__main__":
    main(*sys.argv[1:4])
