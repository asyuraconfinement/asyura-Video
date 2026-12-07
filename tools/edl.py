"""Build the edit decision list: story-ordered selections from the interview,
with every silence > MAXGAP removed, mapped to an output timeline with
word-level caption timings. Writes edl.json."""
import json, sys, numpy as np

WORK = sys.argv[1]
words = [w for s in json.load(open(f"{WORK}/interview.json")) for w in s["words"]]
# whisper stretched "mungkin" over the "aaa" before it; re-timed from the pitch track
WORD_FIX = {208.24: (209.47, 209.78), 209.58: (209.78, 210.20)}
for w in words:
    if round(w["s"], 2) in WORD_FIX: w["s"], w["e"] = WORD_FIX[round(w["s"], 2)]
env = np.load(f"{WORK}/env_db.npy")  # 10 ms RMS dB of the raw interview
SIL_DB, MINSIL, PAD = -42.0, 0.28, 0.07   # silence run >= MINSIL s is cut, keeping PAD each side

# (section, src_start, src_end, caption overrides {whisper_word: text})
SEL = [
 ("hook",  206.40, 211.50, {}),
 ("hook",  216.24, 217.54, {"takut.": "LA KOT."}),  # "tengah serabut la kot" (client: keep it, sounds natural)
 ("intro",   6.76,   7.74, {}),                 # from "nama" (the "Hai" read as a filler)
 ("intro",   8.14,  14.00, {}),
 ("pain",   25.42,  29.42, {}),                 # ...jaga baby (no "lah kot")
 ("pain",   30.00,  33.38, {"ni": ""}),        # "sebab (ni, aaa) first baby"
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
 ("rating",159.96, 161.18, {"11": "11/10", "per": "", "10": "", "kot.": "KOT!"}),  # "sebelas per sepuluh kot"
 ("rec",   170.78, 177.38, {}),
 ("rec",   178.66, 183.16, {"Ashura": "ASYURA"}),   # ...Asyura lagi (no "lah kot")
]

# ---- fillers ("aa", "erm", "haa"...) and "kot" are never kept --------------------------------
FILLER = {"aa", "aaa", "a", "erm", "em", "emm", "umm", "um", "hmm", "haa", "uh", "eh", "ah", "kot"}
disfl = [w for s in json.load(open(f"{WORK}/interview_disfl.json")) for w in s["words"]]  # filler-aware pass
norm = lambda t: t.strip().strip(",.?!").lower()
REPLACED = {6.62, 8.08, 27.78}   # auto hits whose span was mis-timed
KEEP = {160.92}                   # the rating "kot" stays (client request)
FORBID = []
for src in (words, disfl):
    for i, w in enumerate(src):
        if round(w["s"], 2) in REPLACED | KEEP: continue  # re-measured by hand below / kept
        if norm(w["w"]) in FILLER:
            FORBID.append((w["s"], w["e"]))
            if norm(w["w"]) == "kot" and i and norm(src[i - 1]["w"]) in ("lah", "la"):
                FORBID.append((src[i - 1]["s"], w["e"]))
FORBID += [(183.16, 183.60), (29.42, 29.97)]   # "lah kot" endings (hook + rating "kot" kept on request)
FORBID += [(217.62, 218.00), (161.36, 161.75)]  # stop right after those kept "kot"s, before the next breath / "okay"
# fillers located by pitch: her "aaa" is a flat ~190-220 Hz vowel with a flat spectrum, 0.2-0.45 s long;
# every span was checked by re-transcribing the joined audio with and without a filler-biased prompt
FORBID += [(208.37, 209.47),   # "CL, aaa, mungkin"
           (211.60, 212.20),   # onset of "tak nampak" after "sangat"
           (215.40, 216.25),   # "haa, tengah serabut"
           (5.90, 6.745),      # "Hai," before "nama saya"
           (9.10, 9.46),       # "hari ni, er, saya"
           (28.02, 28.52),     # "mungkin cara, aaa, nak jaga"
           (30.25, 30.92),     # "sebab ni, aaa, first baby"
           (68.60, 69.22),     # "haa, masa first time"
           (91.40, 91.76),     # "haa, yang paling saya suka"
           (131.56, 132.10)]   # "kita nak, aaa, heal"
FORBID = sorted(FORBID)
_m = []
for fa, fb in FORBID:                       # merge, so overlapping hits are not counted twice
    if _m and fa <= _m[-1][1]: _m[-1][1] = max(_m[-1][1], fb)
    else: _m.append([fa, fb])
FORBID = [tuple(x) for x in _m]

def subtract_forbidden(parts):
    out = []
    for x, y in parts:
        segs = [(x, y)]
        for fa, fb in FORBID:
            nxt = []
            for p, q in segs:
                if fb <= p or fa >= q: nxt.append((p, q)); continue
                if fa > p: nxt.append((p, fa))
                if fb < q: nxt.append((fb, q))
            segs = nxt
        out += [(round(p, 3), round(q, 3)) for p, q in segs if q - p > 0.12]
    return out

def in_forbidden(w):
    """A transcript word is dropped from captions when it is a filler or mostly inside a removed span."""
    if round(w["s"], 2) in KEEP: return False
    if norm(w["w"]) in FILLER: return True
    d = max(w["e"] - w["s"], 0.01)
    cov = sum(max(0, min(w["e"], fb) - max(w["s"], fa)) for fa, fb in FORBID)
    return cov / d > 0.8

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
    parts = subtract_forbidden(parts)
    sel_words = [w for w in words if w["e"] > a - 0.05 and w["s"] < b + 0.05 and (w["s"] + w["e"]) / 2 >= a - 0.02
                 and (w["s"] + w["e"]) / 2 <= b + 0.15 and not in_forbidden(w)]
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
