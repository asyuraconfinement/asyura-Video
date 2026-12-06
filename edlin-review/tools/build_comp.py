"""Write the HyperFrames composition for the Puan Edlin review from edl.json.

Writes index.html and compositions/*.html. Every timed element is written into
the HTML (not made by script) so it stays editable in Studio.

Usage: python3 tools/build_comp.py <edl.json>
"""
import html
import json
import re
import sys

W, H = 1080, 1920
FPS = 24
END_CARD = 3.5          # logo card length
CAPTION_TOP = 1560      # bottom 20% of the frame starts at y=1536
YELLOW = "#FFD23F"
FONT = "Montserrat"
FOCUS = "56% 47%"       # punch-in centre: Puan Edlin's face
# Premium portrait grade, written by `hyperframes media-treatment --selector "#aroll" --apply`.
GRADE = '{&quot;preset&quot;:&quot;skin-soft&quot;,&quot;intensity&quot;:0.72,&quot;adjust&quot;:{&quot;exposure&quot;:0.02,&quot;contrast&quot;:0.08,&quot;highlights&quot;:-0.18,&quot;shadows&quot;:0.12,&quot;whites&quot;:-0.06,&quot;blacks&quot;:-0.03,&quot;temperature&quot;:-0.02,&quot;tint&quot;:0.02,&quot;vibrance&quot;:0.05,&quot;saturation&quot;:0.04},&quot;details&quot;:{&quot;vignette&quot;:0.05,&quot;vignetteMidpoint&quot;:0.5,&quot;vignetteRoundness&quot;:0,&quot;vignetteFeather&quot;:0.65,&quot;grain&quot;:0,&quot;grainSize&quot;:0.25,&quot;grainRoughness&quot;:0.5},&quot;effects&quot;:{&quot;blur&quot;:0,&quot;pixelate&quot;:0,&quot;chromaBleed&quot;:0,&quot;tapeDamage&quot;:0,&quot;tapeTracking&quot;:0,&quot;tapeNoise&quot;:1,&quot;tapeSpeed&quot;:0.5,&quot;filmArtifacts&quot;:0,&quot;halftone&quot;:0,&quot;halftoneSize&quot;:0,&quot;twoInkPrint&quot;:0,&quot;twoInkPrintSize&quot;:0,&quot;ascii&quot;:0,&quot;asciiSize&quot;:0.06578947368421052,&quot;asciiInvert&quot;:0,&quot;asciiStyle&quot;:0,&quot;asciiColor&quot;:1,&quot;asciiRotation&quot;:0,&quot;dither&quot;:0,&quot;ditherSize&quot;:0,&quot;bloom&quot;:0,&quot;bloomRadius&quot;:8,&quot;monoScreen&quot;:0,&quot;monoScreenSize&quot;:0,&quot;monoScreenAngle&quot;:0,&quot;monoScreenSpread&quot;:0,&quot;monoScreenShape&quot;:0,&quot;monoScreenInvert&quot;:0,&quot;scanlines&quot;:0,&quot;scanlineCount&quot;:0,&quot;scanlineSoftness&quot;:0,&quot;chromaticAberration&quot;:0,&quot;chromaticAngle&quot;:0,&quot;crtCurvature&quot;:0,&quot;digitalGlitch&quot;:0,&quot;digitalGlitchColorSplit&quot;:0,&quot;digitalGlitchLineTear&quot;:0,&quot;digitalGlitchPixelate&quot;:0,&quot;digitalGlitchBlockAmount&quot;:0,&quot;digitalGlitchBlockDisplacement&quot;:0,&quot;digitalGlitchBlockOpacity&quot;:0,&quot;digitalGlitchSpeed&quot;:0,&quot;engraving&quot;:0,&quot;engravingSpacing&quot;:0.4117647058823529,&quot;engravingMinThickness&quot;:0.2,&quot;engravingMaxThickness&quot;:0.4571428571428572,&quot;engravingAngle&quot;:0.25,&quot;engravingContrast&quot;:0.4666666666666667,&quot;engravingSharpness&quot;:0.59,&quot;engravingWave&quot;:0.2,&quot;engravingWaveFrequency&quot;:0.2222222222222222,&quot;crosshatch&quot;:0,&quot;crosshatchSpacing&quot;:0.28,&quot;crosshatchThickness&quot;:0.25,&quot;crosshatchAngle&quot;:0.25,&quot;crosshatchContrast&quot;:0.3333333333333333,&quot;crosshatchEdges&quot;:0.5,&quot;crosshatchLineWeight&quot;:0,&quot;crosshatchWave&quot;:0.33,&quot;crosshatchWaveFrequency&quot;:0.2222222222222222,&quot;kuwahara&quot;:0,&quot;kuwaharaRadius&quot;:0.14285714285714285,&quot;kuwaharaSharpness&quot;:0.3125,&quot;kuwaharaSaturation&quot;:0.5},&quot;lut&quot;:null,&quot;colorSpace&quot;:&quot;rec709&quot;}'

LABELS = {"care": "RAWATAN & PENJAGAAN", "food": "PEMAKANAN BERPANTANG", "routine": "RUTIN HARIAN"}
FRAME = 1 / FPS


def esc(s):
    return html.escape(s, quote=True)


def yellow_numbers(text):
    return re.sub(r"(\d+(?:[/.,:]\d+)*)", rf'<span class="num">\1</span>', esc(text))


def caption_groups(words, cuts, end_limit):
    """At most 3 words per group, split evenly inside each spoken phrase."""
    bounds = [c["at"] for c in cuts] + [end_limit + 1]
    phrases, cur, ci = [], [], 0
    for w in words:
        k = max(i for i, t in enumerate(bounds) if t <= w["start"] + 1e-6)
        if cur and (k != ci or w["start"] - cur[-1]["end"] > 0.3):
            phrases.append(cur)
            cur = []
        ci = k
        cur.append(w)
    if cur:
        phrases.append(cur)
    groups = []
    for ph in phrases:
        n = len(ph)
        k = -(-n // 3)
        sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
        i = 0
        for sz in sizes:
            groups.append(ph[i:i + sz])
            i += sz
    # Every group stays readable for at least MIN_SHOW: a too-quick one pushes the next a little later.
    MIN_SHOW = 0.45
    starts = []
    for g in groups:
        st = max(0.1, g[0]["start"] - 0.05)
        if starts and st < starts[-1] + MIN_SHOW:
            st = starts[-1] + MIN_SHOW
        starts.append(st)
    out = []
    for i, g in enumerate(groups):
        start = starts[i]
        nxt = starts[i + 1] if i + 1 < len(groups) else None
        end = max(g[-1]["end"] + 0.3, start + MIN_SHOW)
        if nxt is not None and nxt - g[-1]["end"] < 0.6:
            end = nxt  # continuous speech: hand straight over to the next group
        if nxt is not None:
            end = min(end, nxt)
        end = min(end, end_limit)
        out.append({"text": " ".join(w["text"] for w in g), "start": round(start, 3), "end": round(end, 3)})
    return out


def font_size(text, base=78, min_size=48, max_width=940):
    # Montserrat 800 caps average ~0.74 em per character.
    size = base
    while size > min_size and len(text) * 0.74 * size > max_width:
        size -= 2
    return size


def scene(cid, body, css, js, duration):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; font-family: "{FONT}", sans-serif; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-duration="{duration}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


def main(edl_path):
    edl = json.load(open(edl_path))
    speech = edl["duration"]
    total = round(speech + END_CARD - 0.3, 3)  # logo card fades in over the last 0.3 s of speech
    sec = {s["sec"]: s for s in edl["sections"]}

    # ---------- captions ----------
    groups = caption_groups(edl["words"], edl["cuts"], speech)
    cap_body, cap_js = [], []
    for i, g in enumerate(groups):
        d = round(g["end"] - g["start"], 3)
        cap_body.append(
            f'    <div id="cap-{i}" class="clip cap" data-start="{g["start"]}" data-duration="{d}" data-track-index="0">'
            f'<span class="cap-text" style="font-size:{font_size(g["text"])}px">{yellow_numbers(g["text"])}</span></div>'
        )
        cap_js.append(
            f'    tl.fromTo("#cap-{i} .cap-text", {{ opacity: 0, scale: 0.86, y: 14 }}, '
            f'{{ opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "back.out(2)" }}, {g["start"]});'
        )
    cap_css = f"""    .cap {{ position: absolute; left: 0; right: 0; top: {CAPTION_TOP}px; height: 150px;
      display: flex; align-items: center; justify-content: center; overflow: visible; }}
    .cap-text {{ display: inline-block; color: #fff; font-weight: 800; letter-spacing: 0.01em; line-height: 1;
      text-transform: uppercase; white-space: nowrap; text-align: center;
      text-shadow: 0 0 2px rgba(0,0,0,.75), 0 3px 6px rgba(0,0,0,.55), 0 6px 22px rgba(0,0,0,.45); }}
    .cap .num {{ color: {YELLOW}; }}"""
    open("compositions/captions.html", "w").write(
        scene("captions", "\n".join(cap_body), cap_css, "\n".join(cap_js), speech)
    )

    # ---------- hook (top band, over the first section) ----------
    h_end = sec["hook"]["end"]
    swap = 4.34  # "kakak pun bertukar jadi…" starts
    hook_body = f"""    <div id="hook-scrim" class="clip" data-start="0" data-duration="{h_end}" data-track-index="0"></div>
    <div id="hook-a" class="clip hook" data-start="0" data-duration="{swap}" data-track-index="1">
      <div class="hook-kicker">BERSALIN</div>
      <div class="hook-big">EMERGENCY<br/>C-SECTION</div>
      <div class="hook-sub">&amp; perlukan CL saat-saat akhir</div>
    </div>
    <div id="hook-b" class="clip hook" data-start="{swap}" data-duration="{round(h_end - swap, 3)}" data-track-index="1">
      <div class="hook-kicker">TAPI KAKAK CL INI</div>
      <div class="hook-big">JAGA BABY<br/>BERJAM-JAM</div>
      <div class="hook-sub">di hospital</div>
    </div>"""
    hook_css = """    #hook-scrim { position: absolute; left: 0; right: 0; top: 0; height: 900px;
      background: linear-gradient(to bottom, rgba(0,0,0,.55), rgba(0,0,0,.25) 60%, rgba(0,0,0,0)); }
    .hook { position: absolute; left: 120px; right: 120px; top: 300px; text-align: center; color: #fff;
      text-shadow: 0 3px 18px rgba(0,0,0,.5); }
    .hook-kicker { font-weight: 700; font-size: 40px; letter-spacing: 0.18em; opacity: .9; }
    .hook-big { font-weight: 900; font-size: 92px; line-height: 0.98; margin-top: 14px; letter-spacing: -0.01em; }
    .hook-sub { font-weight: 600; font-size: 38px; margin-top: 22px; opacity: .92; }"""
    hook_js = f"""    tl.fromTo("#hook-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, 0);
    tl.fromTo("#hook-a .hook-kicker", {{ opacity: 0, y: -16 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, 0.1);
    tl.fromTo("#hook-a .hook-big", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power4.out" }}, 0.2);
    tl.fromTo("#hook-a .hook-sub", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 1.0);
    tl.to("#hook-a .hook-big, #hook-a .hook-kicker, #hook-a .hook-sub", {{ opacity: 0, duration: 0.15 }}, {swap - 0.15});
    tl.fromTo("#hook-b .hook-kicker", {{ opacity: 0, y: -16 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, {swap});
    tl.fromTo("#hook-b .hook-big", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power4.out" }}, {swap + 0.1});
    tl.fromTo("#hook-b .hook-sub", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {swap + 0.8});
    tl.to("#hook-scrim, #hook-b .hook-big, #hook-b .hook-kicker, #hook-b .hook-sub", {{ opacity: 0, duration: 0.25 }}, {h_end - 0.3});"""
    open("compositions/hook.html", "w").write(scene("hook", hook_body, hook_css, hook_js, h_end))

    # ---------- name card + section labels + rating ----------
    f0 = sec["found"]["start"]
    name_d = 3.6
    lab_body, lab_js = [], []
    lab_body.append(f"""    <div id="name-card" class="clip" data-start="{f0}" data-duration="{name_d}" data-track-index="0">
      <div class="name">PUAN EDLIN NUR</div>
      <div class="name-sub"><span class="num">21</span> HARI BERPANTANG</div>
      <div class="name-sub">BERSAMA ASYURA CONFINEMENT</div>
    </div>""")
    lab_js.append(f"""    tl.fromTo("#name-card .name", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {f0});
    tl.fromTo("#name-card .name-sub", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {f0 + 0.15});
    tl.to("#name-card .name, #name-card .name-sub", {{ opacity: 0, duration: 0.3 }}, {f0 + name_d - 0.35});""")
    for key, label in LABELS.items():
        s = sec[key]["start"]
        d = 2.6
        lab_body.append(
            f'    <div id="lab-{key}" class="clip lab" data-start="{s}" data-duration="{d}" data-track-index="0">'
            f'<span class="pill">{esc(label)}</span></div>'
        )
        lab_js.append(
            f'    tl.fromTo("#lab-{key} .pill", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }}, {s});\n'
            f'    tl.to("#lab-{key} .pill", {{ opacity: 0, duration: 0.3 }}, {s + d - 0.35});'
        )
    r0 = sec["rating"]["start"]
    rd = 3.8
    stars = "".join(
        f'<svg class="star" id="star-{i}" viewBox="0 0 24 24"><path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.7-6.2 3.7 1.6-7L2 9.2l7.1-.6z"/></svg>'
        for i in range(5)
    )
    lab_body.append(f"""    <div id="rating" class="clip" data-start="{r0}" data-duration="{rd}" data-track-index="0">
      <div id="rating-scrim"></div>
      <div class="r-label">RATING SERVIS CL</div>
      <div class="r-score"><span class="num">5</span><span class="r-of">/<span class="num">5</span></span></div>
      <div class="r-stars">{stars}</div>
    </div>""")
    lab_js.append(f"""    tl.fromTo("#rating-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, {r0});
    tl.fromTo("#rating .r-label", {{ opacity: 0, y: -14 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, {r0});
    tl.fromTo("#rating .r-score", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.8)" }}, {r0 + 0.1});""")
    for i in range(5):
        lab_js.append(
            f'    tl.fromTo("#star-{i}", {{ opacity: 0, scale: 0.2 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(3)" }}, {round(r0 + 0.45 + i * 0.09, 3)});'
        )
    lab_js.append(f'    tl.to("#rating-scrim, #rating .r-label, #rating .r-score, #rating .r-stars", {{ opacity: 0, duration: 0.3 }}, {r0 + rd - 0.35});')
    lab_css = f"""    .num {{ color: {YELLOW}; }}
    #name-card {{ position: absolute; left: 120px; right: 120px; top: 320px; text-align: center; color: #fff;
      text-shadow: 0 3px 16px rgba(0,0,0,.55); }}
    .name {{ font-weight: 900; font-size: 66px; letter-spacing: 0.02em; }}
    .name-sub {{ font-weight: 700; font-size: 32px; letter-spacing: 0.08em; margin-top: 10px; white-space: nowrap; }}
    .lab {{ position: absolute; left: 120px; right: 120px; top: 330px; display: flex; justify-content: center; }}
    .pill {{ display: inline-block; padding: 16px 30px; border-radius: 999px; background: rgba(16,16,16,.62);
      color: #fff; font-weight: 800; font-size: 34px; letter-spacing: 0.1em; backdrop-filter: blur(8px); }}
    #rating {{ position: absolute; inset: 0; color: #fff; text-align: center; }}
    #rating-scrim {{ position: absolute; left: 0; right: 0; top: 0; height: 1000px;
      background: linear-gradient(to bottom, rgba(0,0,0,.6), rgba(0,0,0,.3) 65%, rgba(0,0,0,0)); }}
    .r-label {{ position: absolute; left: 120px; right: 120px; top: 310px; font-weight: 800; font-size: 40px; letter-spacing: 0.16em; }}
    .r-score {{ position: absolute; left: 120px; right: 120px; top: 370px; font-weight: 900; font-size: 230px; line-height: 1;
      text-shadow: 0 6px 30px rgba(0,0,0,.5); }}
    .r-of {{ font-size: 120px; color: #fff; }}
    .r-stars {{ position: absolute; left: 120px; right: 120px; top: 640px; display: flex; justify-content: center; gap: 18px; }}
    .star {{ width: 84px; height: 84px; fill: {YELLOW}; filter: drop-shadow(0 4px 10px rgba(0,0,0,.45)); }}"""
    open("compositions/overlays.html", "w").write(
        scene("overlays", "\n".join(lab_body), lab_css, "\n".join(lab_js), speech)
    )

    # ---------- end card (logo) ----------
    # Brand green from the Asyura Confinement logo file; white logo kept inside the 9:16 safe area.
    ec_css = """    #ec-bg { position: absolute; inset: 0; background: #169D53; }
    #ec-logo { position: absolute; left: 260px; top: 500px; width: 560px; height: 424px; }
    #ec-logo img { width: 100%; height: 100%; object-fit: contain; display: block; }
    #ec-note { position: absolute; left: 300px; right: 300px; top: 980px; text-align: center; color: #fff;
      font-weight: 600; font-size: 30px; letter-spacing: 0.06em; white-space: nowrap; }"""
    ec_body = """    <div id="ec-bg" class="clip" data-start="0" data-duration="%(d)s" data-track-index="0"></div>
    <div id="ec-logo" class="clip" data-start="0" data-duration="%(d)s" data-track-index="1">
      <img id="ec-logo-img" src="assets/logo-white.png" alt="Asyura Confinement" />
    </div>
    <div id="ec-note" class="clip" data-start="0" data-duration="%(d)s" data-track-index="2">Terima kasih, Puan Edlin</div>""" % {"d": END_CARD}
    ec_js = """    tl.fromTo("#ec-bg", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power1.out" }, 0);
    tl.fromTo("#ec-logo-img", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.7, ease: "power3.out" }, 0.3);
    tl.fromTo("#ec-note", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 1.0);"""
    open("compositions/endcard.html", "w").write(scene("endcard", ec_body, ec_css, ec_js, END_CARD))

    # ---------- sound effects: peak lands one frame after the picture ----------
    PEAK = {"whoosh": 0.162, "pop": 0.12, "sparkle": 0.027, "impact-bass-2": 1.986}
    DUR = {"whoosh": 0.575, "pop": 0.72, "sparkle": 1.802, "impact-bass-2": 2.592}
    VOL = {"whoosh": 0.3, "pop": 0.6, "sparkle": 0.22, "impact-bass-2": 0.14}
    hits = [
        ("whoosh", 0.2, "hook-in"),
        ("whoosh", swap + 0.1, "hook-swap"),
        ("pop", f0, "name"),
        ("whoosh", sec["care"]["start"], "lab-care"),
        ("whoosh", sec["food"]["start"], "lab-food"),
        ("whoosh", sec["routine"]["start"], "lab-routine"),
        ("pop", r0 + 0.1, "rating"),
        ("sparkle", r0 + 0.45, "stars"),
        ("impact-bass-2", speech - 0.3 + 0.3, "logo"),
    ]
    sfx = []
    for name, t, tag in hits:
        st = round(max(0.0, t + FRAME - PEAK[name]), 3)
        lane = 6 if name == "sparkle" else 5  # sparkle overlaps the rating pop
        sfx.append(
            f'      <audio id="sfx-{tag}" class="clip" src="assets/sfx/{name}.mp3" data-start="{st}" '
            f'data-duration="{DUR[name]}" data-volume="{VOL[name]}" data-track-index="{lane}"></audio>'
        )

    # ---------- B-roll from "Behind the scenes" (muted, over Puan Edlin's voice) ----------
    # (clip, anchor: source second of the A-roll word it lands on, or None for 0, length, media in)
    BROLL = [
        ("hug", None, 2.0, 0.2),        # frame 0 / thumbnail: the tearful hug with the CL
        ("cl-walk", 193.77, 2.4, 0.0),  # "orang jaga baby"
        ("products", 45.09, 2.0, 0.3),  # "prepare everything"
        ("husband", 104.73, 2.6, 0.2),  # "tukar shift dengan suami"
        ("herbs", 118.68, 2.4, 0.2),    # "mandian herba dah siap"
        ("treatment", 125.70, 2.3, 0.3),  # "kita orang buat rawatan"
        ("chat", 187.17, 2.4, 0.3),     # "kenapa saya tak boleh buat ni"
    ]

    def out_time(src):
        for c in edl["cuts"]:
            if c["in"] - 0.5 <= src < c["out"]:
                return round(c["at"] + max(0.0, src - c["in"]), 3)
        raise ValueError(f"source {src}s is not in the cut")

    broll = []
    starts = [0.0 if a is None else out_time(a) for _, a, _, _ in BROLL]
    for i, (name, anchor, dur, m_in) in enumerate(BROLL):
        st = starts[i]
        if i + 1 < len(starts):
            dur = round(min(dur, starts[i + 1] - st), 3)  # never overlap the next insert
        broll.append(
            f'      <video id="br-{name}" class="clip broll" src="assets/broll/{name}.mp4" data-start="{st}" data-duration="{dur}"\n'
            f'        data-media-start="{m_in}" muted playsinline data-track-index="1" style="z-index: 2"\n'
            f'        data-color-grading="{GRADE}"></video>'
        )
    photo_st = out_time(207.18)  # "ambil baby, senang sikit lah" -> the cheek-to-cheek photo, into the logo
    photo_d = round(speech - photo_st, 3)
    broll.append(
        f'      <div id="br-photo" class="clip" data-start="{photo_st}" data-duration="{photo_d}" data-track-index="1" style="z-index: 2">\n'
        f'        <img id="br-photo-img" src="assets/broll/photo-hug.jpg" alt="Puan Edlin bersama CL" data-color-grading="{GRADE}" />\n'
        f'      </div>'
    )

    # ---------- punch-ins on the A-roll ----------
    punch = []
    for c in edl["cuts"]:
        punch.append(f'      tl.set("#frame", {{ scale: {c["zoom"]} }}, {c["at"]});')

    index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #frame {{ position: absolute; inset: 0; }}
      #aroll {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .broll {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #br-photo {{ position: absolute; inset: 0; overflow: hidden; }}
      #br-photo-img {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; object-position: 50% 40%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-fps="{FPS}" data-duration="{total}" data-width="{W}" data-height="{H}">
      <!-- A-roll: Puan Edlin only, cut and voice-balanced by tools/cut_aroll.py -->
      <div id="frame">
        <video id="aroll" class="clip" src="assets/aroll.mp4" data-start="0" data-duration="{speech}"
          data-has-audio="true" data-volume="1" playsinline data-track-index="0" style="z-index: 1"
          data-color-grading="{GRADE}"></video>
      </div>

      <!-- B-roll: behind the scenes, cut in over the interview (tools/prep_broll.py) -->
{chr(10).join(broll)}

      <div id="hook" data-composition-id="hook" data-composition-src="compositions/hook.html"
        data-start="0" data-duration="{h_end}" data-track-index="1" data-track-kind="graphics" style="z-index: 3"></div>
      <div id="overlays" data-composition-id="overlays" data-composition-src="compositions/overlays.html"
        data-start="0" data-duration="{speech}" data-track-index="2" data-track-kind="graphics" style="z-index: 3"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
        data-start="0" data-duration="{speech}" data-track-index="3" data-track-kind="captions" style="z-index: 4"></div>
      <div id="endcard" data-composition-id="endcard" data-composition-src="compositions/endcard.html"
        data-start="{round(speech - 0.3, 3)}" data-duration="{END_CARD}" data-track-index="1" data-track-kind="graphics" style="z-index: 5"></div>

{chr(10).join(sfx)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#frame", {{ transformOrigin: "{FOCUS}", scale: 1 }}, 0);
{chr(10).join(punch)}
      tl.fromTo("#br-photo-img", {{ scale: 1.0 }}, {{ scale: 1.08, duration: {photo_d + 0.3}, ease: "none" }}, {photo_st});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open("index.html", "w").write(index)
    print(f"total {total}s, {len(groups)} caption groups, {len(edl['cuts'])} cuts, {len(sfx)} sfx")
    for g in groups:
        print(f"  {g['start']:6.2f}-{g['end']:6.2f} {g['text']}")


if __name__ == "__main__":
    main(sys.argv[1])
