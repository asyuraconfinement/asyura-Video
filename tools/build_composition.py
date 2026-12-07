#!/usr/bin/env python3
"""Generate the HyperFrames composition for the Tira testimonial edit.

Reads tools/pieces.json (the cut list: A-roll timeline) and tools/captions.json
(3-word caption groups with word timings), writes testimoni-tira/index.html and
the scene files in testimoni-tira/compositions/.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ = ROOT / "testimoni-tira"
TOOLS = ROOT / "tools"

W, H, FPS = 1080, 1920, 30
pieces = json.load(open(TOOLS / "pieces.json"))
captions = json.load(open(TOOLS / "captions.json"))
SPEECH_END = round(pieces[-1]["at"] + pieces[-1]["out"] - pieces[-1]["in"], 3)  # 65.733
END_START = round(SPEECH_END - 0.25, 3)      # end card wipes in over the last frame
TOTAL = round(SPEECH_END + 4.7, 3)          # ~70.4 s

# Brand (asyuraconfinement.com)
GREEN = "#1A9E55"
GREEN_DARK = "#075A3F"
LOGO_GREEN = "#169D53"  # background of the official logo file
GOLD = "#C6A667"
CREAM = "#F8F4EA"
YELLOW = "#FFD60A"

# Colour grade: HyperFrames "Natural Portrait" recipe, tuned for the warm, slightly
# flat living-room footage (lift shadows, hold highlights, a touch warmer).
GRADE_AROLL = {
    "preset": "skin-soft",
    "intensity": 0.62,
    "adjust": {"exposure": 0.04, "contrast": 0.07, "highlights": -0.12, "shadows": 0.1,
               "whites": -0.04, "blacks": -0.03, "temperature": -0.03, "tint": 0.0,
               "vibrance": 0.04, "saturation": 0.02},
    "details": {"vignette": 0.05},
}
# Phone b-roll: same family so the cut between sources does not jump.
GRADE_BROLL = {
    "preset": "skin-soft",
    "intensity": 0.55,
    "adjust": {"contrast": 0.06, "highlights": -0.1, "shadows": 0.08, "temperature": 0.0,
               "vibrance": 0.05, "saturation": 0.02},
    "details": {"vignette": 0.05},
}

# B-roll from the customer's own TikTok behind-the-scenes clip (muted).
# (start, end, media_start, transform_origin, scale, entrance, playback_rate)
# Scale + origin crop the TikTok watermark (right edge, ~80% down) out of frame.
BROLL = [
    # (start, end, source, media_start, transform_origin, scale, entrance, playback_rate)
    # BTS TikTok: scale + origin crop the TikTok watermark out of frame.
    (3.467, 5.467, "bts", 5.00, "0% 100%", 1.30, "flash", 1.0),            # CL ambil baby
    (5.467, 7.133, "bts", 8.20, "0% 35%", 1.28, "slide", 1.0),             # mandikan baby
    (7.133, 8.950, "broll/buah", 0.40, "50% 50%", 1.02, "zoom", 1.0),      # CL sediakan sarapan (buah)
    (8.950, 10.600, "bts", 13.20, "0% 35%", 1.28, "slide", 1.0),           # sarapan
    (14.033, 16.100, "bts", 17.00, "0% 40%", 1.28, "iris", 1.0),           # sauna
    (16.100, 18.433, "bts", 20.00, "0% 35%", 1.28, "slide", 1.0),          # urut
    (18.433, 20.300, "broll/herba-rebus", 1.60, "50% 50%", 1.02, "zoom", 1.0),   # mandi herba (air herba direbus)
    (20.300, 22.433, "broll/herba-set", 0.30, "50% 50%", 1.02, "slide", 1.0),    # CL sediakan herba
    (22.433, 23.350, "broll/tungku-batu", 2.00, "50% 50%", 1.02, "wipe", 1.0),   # batu tungku dipanaskan
    (23.350, 24.300, "bts", 28.00, "0% 35%", 1.28, "slide", 1.0),          # CL tungku Tira
    (29.250, 31.700, "bts", 30.65, "0% 35%", 1.28, "slide", 1.0),          # CL hantar makanan
    (31.700, 33.900, "bts", 34.00, "0% 35%", 1.28, "iris", 1.0),           # makan tengah hari (VO dari BTS)
    (33.900, 36.433, "broll/salmon", 0.80, "50% 50%", 1.02, "zoom", 1.0),  # masakan CL
    (39.900, 42.000, "bts", 10.00, "0% 35%", 1.28, "zoom", 1.0),           # petang: mandikan baby
    (42.000, 44.333, "broll/herba-set", 3.00, "50% 50%", 1.02, "slide", 1.0),    # Tira mandi herba juga
    (49.100, 50.867, "bts", 49.32, "0% 35%", 1.28, "wipe", 1.0),           # makan malam
    (57.067, 59.400, "broll/tungku-urut", 2.00, "50% 50%", 1.02, "iris", 1.0),   # CL tak berkira
    (59.400, 62.400, "bts", 54.05, "0% 35%", 1.28, "slide", 1.0),          # jaga baby
    (62.400, SPEECH_END, "bts", 0.00, "100% 100%", 1.33, "zoom", 0.96),     # pose akhir (crop buang teks TikTok)
]

# Time-of-day chapter chips: (start, end, kicker, label)
CHAPTERS = [
    (3.55, 6.90, "RUTIN SEHARI BERPANTANG", "PAGI"),
    (27.20, 30.40, "RUTIN SEHARI BERPANTANG", "12 TENGAH HARI"),
    (37.63, 40.90, "RUTIN SEHARI BERPANTANG", "4 PETANG"),
    (47.30, 50.40, "RUTIN SEHARI BERPANTANG", "MALAM"),
]

# Sound effects: (picture_time, file, peak_offset_in_file, volume, media_start)
SFX = [
    (0.22, "impact-bass-1.mp3", 0.073, 0.22, 0),
    (3.467, "whoosh-cinematic.mp3", 2.503, 0.30, 1.6),
    (3.60, "pop.mp3", 0.12, 0.55, 0),
    (14.033, "whoosh-short.mp3", 0.162, 0.35, 0),
    (22.433, "whoosh-short.mp3", 0.162, 0.30, 0),
    (27.25, "pop.mp3", 0.12, 0.55, 0),
    (31.700, "whoosh-cinematic.mp3", 2.503, 0.24, 1.6),
    (37.68, "pop.mp3", 0.12, 0.55, 0),
    (47.35, "pop.mp3", 0.12, 0.55, 0),
    (49.100, "whoosh-short.mp3", 0.162, 0.30, 0),
    (57.067, "whoosh-short.mp3", 0.162, 0.30, 0),
    (END_START + 0.35, "riser.mp3", 3.472, 0.16, 0),
    (END_START + 0.75, "sparkle.mp3", 0.027, 0.30, 0),
]


def jattr(obj):
    return html.escape(json.dumps(obj, separators=(",", ":")), quote=True)


def f(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------- root
def build_index():
    clips = []
    tl = []
    z = 1

    # A-roll (cut interview + BTS-voice pieces), muted: the cleaned voice is its own track.
    clips.append(f"""
      <div id="aroll-frame" class="frame">
        <video id="aroll" class="clip" src="assets/aroll.mp4" data-start="0" data-duration="{f(SPEECH_END)}"
          data-media-start="0" data-track-index="0" muted playsinline
          data-color-grading="{jattr(GRADE_AROLL)}"></video>
      </div>""")

    # Punch-ins on the A-roll: alternate framing on every cut so jump cuts read as edits.
    # Hook opens tight and eases out; emotional close gets a slow push.
    tl.append(f'tl.fromTo("#aroll-frame", {{scale: 1.22}}, {{scale: 1.06, duration: 0.9, ease: "expo.out"}}, 0);')
    alt = 0
    for i, p in enumerate(pieces):
        if p["src"] != "int" or i == 0:
            continue
        at = p["at"]
        if at >= 50.8:
            continue
        alt ^= 1
        s = 1.13 if alt else 1.0
        tl.append(f'tl.to("#aroll-frame", {{scale: {s}, duration: 0.001}}, {f(at)});')
    tl.append('tl.to("#aroll-frame", {scale: 1.04, duration: 0.001}, 50.867);')
    tl.append('tl.to("#aroll-frame", {scale: 1.16, duration: 6.1, ease: "sine.inOut"}, 50.9);')

    # B-roll
    for k, (s, e, srcname, ms, origin, sc, ent, rate) in enumerate(BROLL, start=1):
        bid = f"broll{k}"
        rate_attr = f' data-playback-rate="{rate}"' if rate != 1.0 else ""
        clips.append(f"""
      <div id="{bid}-frame" class="frame broll" style="transform-origin: {origin}; z-index: {10 + k};">
        <video id="{bid}" class="clip" src="assets/{srcname}.mp4" data-start="{f(s)}" data-duration="{f(e - s)}"
          data-media-start="{f(ms)}"{rate_attr} data-track-index="1" muted playsinline
          data-color-grading="{jattr(GRADE_BROLL)}"></video>
      </div>""")
        sel = f"#{bid}-frame"
        if ent == "zoom":
            tl.append(f'tl.fromTo("{sel}", {{scale: {sc + 0.22}}}, {{scale: {sc}, duration: 0.55, ease: "expo.out"}}, {f(s)});')
        elif ent == "slide":
            tl.append(f'tl.fromTo("{sel}", {{scale: {sc}, xPercent: 18}}, {{scale: {sc}, xPercent: 0, duration: 0.45, ease: "expo.out"}}, {f(s)});')
        elif ent == "iris":
            tl.append(f'tl.fromTo("{sel}", {{scale: {sc + 0.06}, clipPath: "circle(8% at 50% 45%)"}}, {{scale: {sc}, clipPath: "circle(80% at 50% 45%)", duration: 0.5, ease: "power3.out"}}, {f(s)});')
        elif ent == "wipe":
            tl.append(f'tl.fromTo("{sel}", {{scale: {sc + 0.05}, clipPath: "inset(100% 0% 0% 0%)"}}, {{scale: {sc}, clipPath: "inset(0% 0% 0% 0%)", duration: 0.42, ease: "power3.out"}}, {f(s)});')
        else:  # flash: settle while the white flash covers the cut
            tl.append(f'tl.fromTo("{sel}", {{scale: {sc + 0.12}}}, {{scale: {sc}, duration: 0.55, ease: "expo.out"}}, {f(s)});')
        # gentle drift while it holds (camera, not the title, keeps moving)
        tl.append(f'tl.fromTo("{sel}", {{scale: {sc}}}, {{scale: {round(sc + 0.04, 3)}, duration: {f(max(e - s - 0.58, 0.3))}, ease: "none", immediateRender: false}}, {f(s + 0.58)});')

    # Hook flash into the routine
    clips.append(f"""
      <div id="flash" class="clip fx" data-start="3.36" data-duration="0.4" data-track-index="2" style="z-index: 60;"></div>""")
    tl.append('tl.fromTo("#flash", {opacity: 0}, {opacity: 0.9, duration: 0.1, ease: "power2.in"}, 3.36);')
    tl.append('tl.to("#flash", {opacity: 0, duration: 0.26, ease: "power2.out"}, 3.47);')

    # Warm light leak on the emotional line ("Tapi Alhamdulillah ... banyak rest")
    clips.append(f"""
      <div id="leak" class="clip fx" data-start="53.7" data-duration="3.5" data-track-index="2" style="z-index: 61;"></div>""")
    tl.append('tl.fromTo("#leak", {opacity: 0, xPercent: -10}, {opacity: 0.55, xPercent: 0, duration: 1.2, ease: "power2.inOut"}, 53.7);')
    tl.append('tl.to("#leak", {opacity: 0, xPercent: 8, duration: 1.1, ease: "power2.inOut"}, 56.05);')

    # Scene hosts
    hosts = f"""
      <div id="hook" data-composition-id="hook" data-composition-src="compositions/hook.html"
        data-start="0" data-duration="3.5" data-track-index="3" data-track-kind="graphics"
        data-width="{W}" data-height="{H}" style="z-index: 70;"></div>
      <div id="chapters" data-composition-id="chapters" data-composition-src="compositions/chapters.html"
        data-start="3" data-duration="{f(48.5)}" data-track-index="4" data-track-kind="graphics"
        data-width="{W}" data-height="{H}" style="z-index: 71;"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
        data-start="0" data-duration="{f(SPEECH_END + 0.1)}" data-track-index="5" data-track-kind="captions"
        data-width="{W}" data-height="{H}" style="z-index: 80;"></div>
      <div id="endcard" data-composition-id="endcard" data-composition-src="compositions/endcard.html"
        data-start="{f(END_START)}" data-duration="{f(TOTAL - END_START)}" data-track-index="6" data-track-kind="graphics"
        data-width="{W}" data-height="{H}" style="z-index: 90;"></div>"""

    # Audio: cleaned customer voice and effects (no music bed, per client)
    voice_fx = {"version": 1, "nodes": [
        {"type": "highpass", "id": "v1", "label": "Remove rumble", "params": {"frequency": 70}}]}
    audio = [f"""
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{f(SPEECH_END)}"
        data-track-index="7" data-volume="1" data-fx-chain="{jattr(voice_fx)}"></audio>"""]
    SFX_LEN = {"impact-bass-1.mp3": 2.07, "pop.mp3": 0.5, "riser.mp3": 4.3, "sparkle.mp3": 1.78,
               "whoosh-cinematic.mp3": 4.3, "whoosh-short.mp3": 0.55}
    lane_end = {}
    for i, (t, fn, peak, vol, mstart) in enumerate(SFX, start=1):
        start = max(t + 1 / FPS - (peak - mstart), 0)
        dur = SFX_LEN[fn] - mstart
        lane = 9
        while lane_end.get(lane, -1) > start:
            lane += 1
        lane_end[lane] = start + dur
        audio.append(f"""
      <audio id="sfx{i}" class="clip" src="assets/sfx/{fn}" data-start="{f(start)}" data-duration="{f(dur)}"
        data-media-start="{f(mstart)}" data-track-index="{lane}" data-volume="{vol}" data-fade-out="0.15"></audio>""")

    doc = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Testimoni Tira - Asyura Confinement</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --green: {GREEN};
        --green-dark: {GREEN_DARK};
        --gold: {GOLD};
        --cream: {CREAM};
        --yellow: {YELLOW};
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      .frame {{ position: absolute; inset: 0; overflow: hidden; transform-origin: 50% 32%; }}
      .frame video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .broll {{ transform-origin: 0% 35%; }}
      .fx {{ position: absolute; inset: 0; pointer-events: none; }}
      #flash {{ background: #fffaf0; opacity: 0; }}
      #leak {{
        opacity: 0;
        mix-blend-mode: screen;
        background:
          radial-gradient(60% 45% at 18% 22%, rgba(255, 190, 120, 0.85), rgba(255, 160, 90, 0) 70%),
          radial-gradient(50% 40% at 88% 70%, rgba(255, 214, 160, 0.55), rgba(255, 200, 140, 0) 70%);
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f(TOTAL)}"
      data-width="{W}" data-height="{H}" data-fps="{FPS}">
{''.join(clips)}
{hosts}
{''.join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join('      ' + l for l in tl).lstrip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    (PROJ / "index.html").write_text(doc)


# --------------------------------------------------------------------------- hook
def build_hook():
    doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Montserrat", sans-serif; }}
    #hook-scrim {{
      position: absolute; left: 0; right: 0; top: 470px; height: 560px;
      background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.45) 35%, rgba(0,0,0,0.45) 70%, rgba(0,0,0,0) 100%);
    }}
    #hook-copy {{ position: absolute; left: 120px; width: 768px; top: 540px; text-align: center; }}
    #hook-kicker {{
      display: inline-block; font-weight: 700; font-size: 28px; letter-spacing: 0.2em;
      color: #fff; padding: 12px 26px; border-radius: 999px;
      background: rgba(7, 90, 63, 0.92); border: 2px solid {GOLD};
    }}
    .hook-line {{ display: block; font-weight: 900; color: #fff; line-height: 1.02; letter-spacing: -0.01em;
      text-shadow: 0 6px 30px rgba(0,0,0,0.55); }}
    #hook-l1 {{ font-size: 80px; margin-top: 30px; }}
    #hook-l2 {{ font-size: 96px; margin-top: 6px; }}
    .hook-w {{ display: inline-block; }}
    .gold {{ color: {GOLD}; }}
  </style>
  <div id="root" data-composition-id="hook" data-width="{W}" data-height="{H}">
    <div id="hook-scrim"></div>
    <div id="hook-copy">
      <div id="hook-kicker">KISAH SEBENAR IBU BERPANTANG</div>
      <span id="hook-l1" class="hook-line"><span class="hook-w">LEPAS</span> <span class="hook-w">BERSALIN,</span></span>
      <span id="hook-l2" class="hook-line"><span class="hook-w" id="hw1">SIAPA</span> <span class="hook-w" id="hw2">JAGA</span> <span class="hook-w gold" id="hw3">IBU?</span></span>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // frame 0 already carries the kicker and the first line (thumbnail)
    tl.fromTo("#hw1", {{ opacity: 0, scale: 1.5, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.18);
    tl.fromTo("#hw2", {{ opacity: 0, scale: 1.5, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.27);
    tl.fromTo("#hw3", {{ opacity: 0, scale: 1.8, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.26, ease: "back.out(1.6)" }}, 0.36);
    tl.fromTo("#hook-copy", {{ opacity: 1 }}, {{ opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }}, 3.22);
    tl.fromTo("#hook-scrim", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.25, ease: "power2.in" }}, 3.2);
    window.__timelines["hook"] = tl;
  </script>
</template>
"""
    (PROJ / "compositions" / "hook.html").write_text(doc)


# --------------------------------------------------------------------------- chapters
def color_numbers(text):
    return re.sub(r"(\d+)", r'<span class="num">\1</span>', html.escape(text))


def build_chapters():
    base = 3.0
    items, tl = [], []
    for k, (s, e, kicker, label) in enumerate(CHAPTERS, start=1):
        cid = f"ch{k}"
        ls, le = s - base, e - base
        items.append(f"""
    <div id="{cid}" class="clip chip" data-start="{f(ls)}" data-duration="{f(le - ls)}">
      <div id="{cid}-in" class="chip-in">
        <div class="chip-bar"></div>
        <div class="chip-text">
          <div class="chip-kicker">{html.escape(kicker)}</div>
          <div class="chip-label">{color_numbers(label)}</div>
        </div>
      </div>
    </div>""")
        tl.append(f'tl.fromTo("#{cid}-in", {{opacity: 0, xPercent: -18, filter: "blur(6px)"}}, {{opacity: 1, xPercent: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out"}}, {f(ls)});')
        tl.append(f'tl.to("#{cid}-in", {{opacity: 0, xPercent: -10, duration: 0.22, ease: "power3.in"}}, {f(le - 0.24)});')
    doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Montserrat", sans-serif; }}
    .chip {{ position: absolute; left: 120px; top: 330px; }}
    .chip-in {{ display: flex; align-items: stretch; gap: 18px; padding: 20px 30px 22px 22px;
      background: rgba(7, 90, 63, 0.88); border-radius: 22px; box-shadow: 0 14px 40px rgba(0,0,0,0.35); }}
    .chip-bar {{ width: 8px; border-radius: 4px; background: {GOLD}; }}
    .chip-kicker {{ font-size: 28px; font-weight: 700; letter-spacing: 0.24em; color: {GOLD}; }}
    .chip-label {{ font-size: 64px; font-weight: 900; color: #fff; line-height: 1.05; margin-top: 6px; }}
    .num {{ color: {YELLOW}; }}
  </style>
  <div id="root" data-composition-id="chapters" data-width="{W}" data-height="{H}">{''.join(items)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in tl).lstrip()}
    window.__timelines["chapters"] = tl;
  </script>
</template>
"""
    (PROJ / "compositions" / "chapters.html").write_text(doc)


# --------------------------------------------------------------------------- captions
def build_captions():
    groups, tl = [], []
    for i, g in enumerate(captions, start=1):
        gid = f"cg{i}"
        spans = []
        for j, w in enumerate(g["words"]):
            cls = "cw num" if re.search(r"\d", w["t"]) else "cw"
            spans.append(f'<span id="{gid}w{j}" class="{cls}">{html.escape(w["t"])}</span>')
        s, e = g["start"], g["end"]
        groups.append(f"""
    <div id="{gid}" class="clip cap" data-start="{f(s)}" data-duration="{f(e - s)}"><div class="cap-in" id="{gid}-in">{' '.join(spans)}</div></div>""")
        tl.append(f'tl.fromTo("#{gid}-in", {{scale: 0.82, y: 18, opacity: 0}}, {{scale: 1, y: 0, opacity: 1, duration: 0.16, ease: "back.out(2)"}}, {f(s)});')
    doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    /* bottom 40% of the frame (y >= 1152), above the platform UI (bottom edge <= 1248) */
    .cap {{ position: absolute; left: 120px; width: 660px; top: 1150px; height: 96px; overflow: visible;
      display: flex; align-items: center; justify-content: center; }}
    .cap-in {{ text-align: center; white-space: nowrap; font-family: "Montserrat", sans-serif; font-weight: 900;
      font-size: 80px; line-height: 1; color: #fff; letter-spacing: -0.005em;
      -webkit-text-stroke: 12px rgba(0,0,0,0.92); paint-order: stroke fill;
      text-shadow: 0 8px 22px rgba(0,0,0,0.55); }}
    .cw {{ display: inline-block; }}
    .num {{ color: {YELLOW}; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">{''.join(groups)}
  </div>
  <script>
    // fit each 3-word group to the title-safe width
    document.querySelectorAll(".cap-in").forEach((el) => {{
      const fit = window.__hyperframes && window.__hyperframes.fitTextFontSize
        ? window.__hyperframes.fitTextFontSize(el.textContent, {{ fontFamily: "Montserrat", fontWeight: 900, maxWidth: 640, baseFontSize: 80, minFontSize: 46, step: 2 }})
        : null;
      if (fit && fit.fontSize) el.style.fontSize = fit.fontSize + "px";
    }});
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in tl).lstrip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
    (PROJ / "compositions" / "captions.html").write_text(doc)


# --------------------------------------------------------------------------- end card
def build_endcard():
    dur = TOTAL - END_START
    doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Montserrat", sans-serif; }}
    #ec-bg {{ position: absolute; inset: 0; background:
      radial-gradient(85% 60% at 50% 42%, #1FB062 0%, {LOGO_GREEN} 55%, {GREEN_DARK} 100%); }}
    #ec-ring {{ position: absolute; left: 140px; top: 520px; width: 800px; height: 800px; border-radius: 50%;
      border: 3px solid rgba(255, 255, 255, 0.35); }}
    #ec-logo {{ position: absolute; left: 240px; top: 600px; width: 600px; height: auto; }}
    #ec-line {{ position: absolute; left: 390px; top: 1095px; width: 300px; height: 4px; background: {GOLD}; border-radius: 2px; }}
    #ec-tag {{ position: absolute; left: 0; right: 0; top: 1130px; text-align: center; color: #FFFFFF;
      font-size: 46px; font-weight: 800; letter-spacing: 0.02em; }}
    #ec-url {{ position: absolute; left: 0; right: 0; top: 1206px; text-align: center; color: {CREAM};
      font-size: 34px; font-weight: 700; letter-spacing: 0.08em; }}
  </style>
  <div id="root" data-composition-id="endcard" data-width="{W}" data-height="{H}">
    <div id="ec-bg"></div>
    <div id="ec-ring"></div>
    <img id="ec-logo" src="assets/logo-official.png" alt="Asyura Confinement" />
    <div id="ec-line"></div>
    <div id="ec-tag">Pakej Berpantang di Rumah</div>
    <div id="ec-url">asyuraconfinement.com</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#ec-bg", {{ clipPath: "circle(0% at 50% 100%)" }}, {{ clipPath: "circle(150% at 50% 100%)", duration: 0.6, ease: "power3.inOut" }}, 0);
    tl.fromTo("#ec-ring", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "expo.out" }}, 0.45);
    tl.fromTo("#ec-logo", {{ opacity: 0, scale: 0.86, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }}, 0.55);
    tl.fromTo("#ec-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.out" }}, 1.05);
    tl.fromTo("#ec-tag", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }}, 1.15);
    tl.fromTo("#ec-url", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }}, 1.3);
    tl.to("#ec-ring", {{ rotation: 25, duration: {f(dur - 1.4)}, ease: "none" }}, 1.35);
    window.__timelines["endcard"] = tl;
  </script>
</template>
"""
    (PROJ / "compositions" / "endcard.html").write_text(doc)


if __name__ == "__main__":
    (PROJ / "compositions").mkdir(exist_ok=True)
    build_index()
    build_hook()
    build_chapters()
    build_captions()
    build_endcard()
    print(f"speech {SPEECH_END}s, end card at {END_START}s, total {TOTAL}s")
