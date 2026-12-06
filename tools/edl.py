"""Build the edit decision list: story-ordered selections from the interview,
with every silence > MAXGAP removed, mapped to an output timeline with
word-level caption timings. Writes edl.json."""
import json, sys, numpy as np

WORK = sys.argv[1]
words = [w for s in json.load(open(f"{WORK}/interview.json")) for w in s["words"]]
env = np.load(f"{WORK}/env_db.npy")  # 10 ms RMS dB of the raw interview
SIL_DB, MINSIL, PAD = -42.0, 0.28, 0.07   # silence run >= MINSIL s is cut, keeping PAD each side

# (section, src_start, src_end, caption overrides {whisper_word: text})
SEL = [
 ("hook",  206.40, 211.50, {}),
 ("hook",  216.24, 217.48, {}),
 ("intro",   6.06,   7.74, {}),
 ("intro",   8.14,  14.00, {}),
 ("pain",   25.42,  29.86, {}),
 ("pain",   30.00,  33.38, {}),
 ("pain",   39.64,  41.18, {}),
 ("problem",62.96,  64.68, {"perang": "PRAMATANG.", "matang,": ""}),
 ("problem",163.34, 165.74, {}),
 ("problem",130.12, 136.28, {}),
 ("solution",55.64, 60.62, {}),
 ("solution",64.72, 68.56, {"menyusul": "MENYUSU", "pakar": "PAKAI", "FB": "EVI"}),
 ("solution",69.26, 71.92, {}),
 ("solution",74.88, 79.20, {}),
 ("food",   91.78,  95.42, {"Abby": "KAK EVI"}),
 ("food",  113.58, 115.64, {}),
 ("food",  116.50, 119.62, {"pandang": "PANTANG"}),
 ("result",137.08, 141.34, {"hari": "DAH"}),
 ("result",141.98, 145.38, {}),
 ("rating",159.96, 161.18, {"11": "11/10", "per": "", "10": ""}),
 ("rec",   170.78, 177.38, {}),
 ("rec",   178.66, 183.52, {"Ashura": "ASYURA"}),
]

def speech_bounds(a, b):
    """Extend [a,b] outward to where the voice actually starts/ends (max 0.25 s)."""
    prev_end = max([w["e"] for w in words if w["e"] <= a + 0.02] + [0])
    next_start = min([w["s"] for w in words if w["s"] >= b - 0.02] + [1e9])
    i = int(a * 100)
    lo = max(i - 25, 0, int(prev_end * 100) + 2)
    while i > lo and env[i - 1] > SIL_DB: i -= 1
    return max(i / 100 - PAD, prev_end, 0), tail(b, next_start - 0.06)

def tail(q, limit):
    """Whisper ends words early: the cut goes after the last voiced 10 ms in (q, limit]."""
    last = q
    for k in range(int(q * 100), int(min(limit, q + 0.4) * 100)):
        if env[k] > SIL_DB: last = (k + 1) / 100
    return min(last + PAD, limit)

def split_silences(a, b):
    """Return the voiced sub-ranges of [a,b] (silences >= MINSIL removed)."""
    out, start = [], a
    i, j = int(a * 100), int(b * 100)
    k = i
    while k < j:
        if env[k] <= SIL_DB:
            m = k
            while m < j and env[m] <= SIL_DB: m += 1
            if (m - k) / 100 >= MINSIL and k > i and m < j:
                out.append((start, k / 100 + PAD)); start = m / 100 - PAD
            k = m
        else:
            k += 1
    out.append((start, b))
    return [(round(x, 3), round(y, 3)) for x, y in out if y - x > 0.12]

clips, caps, t = [], [], 0.0
for sec, a, b, ov in SEL:
    a2, b2 = speech_bounds(a, b)
    parts = []
    for (x, y) in split_silences(a2, b2):
        ws = sorted((w["s"], w["e"]) for w in words if x <= (w["s"] + w["e"]) / 2 < y and a - 0.05 <= (w["s"] + w["e"]) / 2 <= b + 0.05)
        cur = x
        for (p, q), (r, _) in zip(ws, ws[1:]):
            if r - q > 0.30:                      # gap with no transcribed word: filler or pause
                parts.append((round(cur, 3), round(tail(q, r - 0.12), 3))); cur = r - PAD
        parts.append((round(cur, 3), y))
    sel_words = [w for w in words if w["e"] > a - 0.05 and w["s"] < b + 0.05 and (w["s"] + w["e"]) / 2 >= a - 0.02 and (w["s"] + w["e"]) / 2 <= b + 0.15]
    starts = []
    for (x, y) in parts:
        starts.append(t)
        clips.append({"section": sec, "src": x, "dur": round(y - x, 3), "at": round(t, 3)})
        t += y - x
    for w in sel_words:
        # place each word in the part it overlaps most (a word may straddle a removed pause)
        ov_best, k = max(((min(w["e"], y) - max(w["s"], x)), i) for i, (x, y) in enumerate(parts))
        if ov_best <= 0.02: continue
        x, y = parts[k]
        txt = w["w"].strip()
        txt = ov.get(txt, ov.get(txt.strip(",.?"), txt))
        s0 = starts[k] + max(w["s"], x) - x
        e0 = starts[k] + min(w["e"], y) - x
        if txt.startswith("-") and caps:          # "sama -sama" -> "SAMA-SAMA"
            caps[-1]["text"] += txt.upper(); caps[-1]["end"] = round(e0, 3); continue
        if txt == "" and caps:
            caps[-1]["end"] = round(e0, 3); continue
        caps.append({"text": txt.upper(), "start": round(s0, 3), "end": round(e0, 3), "section": sec})
json.dump({"clips": clips, "words": caps, "speech_end": round(t, 3)}, open(f"{WORK}/edl.json", "w"), indent=1)
secs = {}
for c in clips: secs[c["section"]] = secs.get(c["section"], 0) + c["dur"]
print(f"{len(clips)} clips, speech total {t:.2f}s"); print({k: round(v, 1) for k, v in secs.items()})
