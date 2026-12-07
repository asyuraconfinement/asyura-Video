"""Generate the HyperFrames project for the Puan Syasya testimonial from the EDL.

    python3 tools/build.py <work-dir-with-edl.json+broll_timed.json> <project-dir>

Writes index.html (interview cuts, B-roll, camera punch-ins, SFX, scene hosts)
and compositions/*.html (hook, name card, chapter titles, rating, captions, end card).
Re-run after changing tools/edl.py or tools/broll.json.
"""
import html, json, re, sys
from pathlib import Path

WORK, PROJ = Path(sys.argv[1]), Path(sys.argv[2])
edl = json.loads((WORK / "edl.json").read_text())
broll = json.loads((WORK / "broll_timed.json").read_text())
clips, words = edl["clips"], edl["words"]
SPEECH_END = edl["speech_end"]
END_AT = round(SPEECH_END + 0.25, 2)       # logo end card
END_DUR = 3.6
TOTAL = round(END_AT + END_DUR, 2)

GREEN, DEEP, CREAM, YELLOW, MINT = "#159B51", "#0B3D24", "#F6F0E4", "#FFD21F", "#8FE3B0"
W, H = 1080, 1920
f2 = lambda x: f"{x:.3f}".rstrip("0").rstrip(".")

# ---------------------------------------------------------------- sections
sec_start, sec_end = {}, {}
for c in clips:
    sec_start.setdefault(c["section"], c["at"])
    sec_end[c["section"]] = c["at"] + c["dur"]
first_word = {}
for w in words:
    first_word.setdefault(w["section"], w["start"])

# ---------------------------------------------------------------- camera framings
# face of Puan Syasya sits near (390, 990) in the wide frame
FRAMES = {"W": (1.0, 0, 0), "M": (1.28, 150, -170), "T": (1.55, 230, -260)}
cam_keys, prev_sel_src_end, toggle = [], None, 0
plan_first = {"hook": "M", "intro": "W", "pain": "M", "problem": "W", "solution": "M",
              "food": "M", "result": "W", "rating": "T", "rec": "M"}
last_sec = None
for i, c in enumerate(clips):
    new_sec = c["section"] != last_sec
    if new_sec:
        f = plan_first[c["section"]]
    else:
        # jump cut inside a section: alternate the punch so the cut reads as intended
        f = {"W": "M", "M": "T", "T": "M"}[cam_keys[-1][1]]
    cam_keys.append((c["at"], f))
    last_sec = c["section"]

# ---------------------------------------------------------------- caption groups (3 words max)
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or re.search(r"[.?!]$", w["text"]) or w is words[-1]:
        groups.append(cur); cur = []
    elif len(cur) and words.index(w) + 1 < len(words):
        nxt = words[words.index(w) + 1]
        if nxt["section"] != w["section"] or nxt["start"] - w["end"] > 0.45:
            groups.append(cur); cur = []
cap = []
for gi, g in enumerate(groups):
    s = max(g[0]["start"] - 0.06, 0.12 if gi == 0 else 0)
    e = g[-1]["end"] + 0.25
    cap.append([s, e, g])
for a, b in zip(cap, cap[1:]):           # one group visible at a time
    if a[1] > b[0]: a[1] = b[0]
    if b[0] - a[1] < 0.35: a[1] = b[0]   # no flicker of empty frames between groups
cap[-1][1] = min(cap[-1][1], END_AT - 0.05)

def word_html(t):
    t = html.escape(t.rstrip(",").replace("’", "'"))
    t = re.sub(r"(\d+(?:/\d+)?)", r'<span class="num">\1</span>', t)
    return t

# ---------------------------------------------------------------- scene files
def scene(cid, body_css, markup, script, variables=None):
    var_attr = f" data-composition-variables='{json.dumps(variables)}'" if variables else ""
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
{body_css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}"{var_attr}>
{markup}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

TITLE_CSS = f"""
    .scrim {{ position: absolute; left: 0; top: 0; width: {W}px; height: 900px;
      background: linear-gradient(180deg, rgba(6,34,20,.78) 0%, rgba(6,34,20,.55) 45%, rgba(6,34,20,0) 100%); }}
    .kicker {{ position: absolute; left: 0; width: {W}px; top: 300px; text-align: center; }}
    .kicker span {{ display: inline-block; padding: 12px 26px; border-radius: 999px; background: rgba(11,61,36,.88);
      border: 2px solid rgba(143,227,176,.55); color: {CREAM}; font: 700 30px/1 'Montserrat', sans-serif; letter-spacing: .14em; }}
    .head {{ position: absolute; left: 0; width: {W}px; top: 380px; text-align: center; color: #fff;
      font: 900 80px/1.04 'Montserrat', sans-serif; letter-spacing: -.01em; text-shadow: 0 6px 30px rgba(0,0,0,.45); }}
    .head .l2 {{ color: {MINT}; }}
    .head .w {{ display: inline-block; }}
"""

SAFE_W = 610                      # 9:16 safe column (TikTok / Reels / Shorts)
def fit(text, base, k=0.74, lo=44):
    """Rough Montserrat-900 width model: shrink a line until it fits the safe column."""
    return int(max(lo, min(base, SAFE_W / (max(len(text), 1) * k))))

def words_of(text, cls):
    return " ".join(f'<span class="w {cls}">{html.escape(x)}</span>' for x in text.split())

def chapter(cid, kicker, l1, l2, dur, head_hold=3.0, frame0=False):
    variables = [{"id": "kicker", "type": "string", "label": "Label", "default": kicker},
                 {"id": "line1", "type": "string", "label": "Tajuk baris 1", "default": l1},
                 {"id": "line2", "type": "string", "label": "Tajuk baris 2 (hijau)", "default": l2}]
    markup = f"""    <div id="{cid}-scrim" class="scrim"></div>
    <div id="{cid}-kicker" class="kicker"><span data-var-text="kicker">{html.escape(kicker)}</span></div>
    <div id="{cid}-head" class="head">{"".join(f'<div class="l1" style="font-size:{fit(x, 80)}px">{words_of(x, cid + "-w")}</div>' for x in l1.split(" / "))}<div class="l2" style="font-size:{fit(l2, 80)}px">{words_of(l2, cid + '-w')}</div></div>"""
    t_in = 0.0 if frame0 else 0.15
    hold_end = min(t_in + head_hold, dur - 0.3)
    if frame0:   # thumbnail frame: title already on screen, settles in
        intro = f"""    tl.fromTo("#{cid}-head", {{ scale: 1.06 }}, {{ scale: 1, duration: 0.7, ease: "expo.out" }}, 0);
    tl.fromTo("#{cid}-kicker", {{ opacity: 1 }}, {{ opacity: 1, duration: 0.1 }}, 0);"""
    else:
        intro = f"""    tl.fromTo("#{cid}-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, {t_in});
    tl.fromTo("#{cid}-kicker", {{ opacity: 0, y: -14, filter: "blur(6px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }}, {t_in});
    tl.fromTo(".{cid}-w", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power4.out", stagger: 0.08 }}, {t_in + 0.12});"""
    script = f"""{intro}
    tl.to(".{cid}-w", {{ opacity: 0, filter: "blur(8px)", duration: 0.18, ease: "power2.in", stagger: 0.03 }}, {f2(hold_end)});
    tl.to("#{cid}-scrim", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {f2(hold_end + 0.05)});
    tl.to("#{cid}-kicker", {{ opacity: 0, filter: "blur(6px)", duration: 0.2, ease: "power2.in" }}, {f2(dur - 0.25)});"""
    return scene(cid, TITLE_CSS, markup, script, variables)

comp = PROJ / "compositions"; comp.mkdir(exist_ok=True)
hosts, sfx = [], []

def host(cid, start, dur, z, kind="graphics", lane=2):
    hosts.append(f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                 f'data-start="{f2(start)}" data-duration="{f2(dur)}" data-track-index="{lane}" data-track-kind="{kind}" '
                 f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>')

SFX_LEN = {"crowd-wow.mp3": 1.872, "applause-yay.mp3": 2.832, "whoosh.mp3": 0.575, "whoosh-short.mp3": 0.575, "pop.mp3": 0.72, "impact-bass-1.mp3": 2.116,
           "sparkle.mp3": 1.802, "whoosh-cinematic.mp3": 5.544}
def sound(sid, file, at, vol, peak=0.0, lane=5):
    at = max(round(at - peak, 3), 0)
    sfx.append(f'      <audio id="{sid}" class="clip" src="assets/sfx/{file}" data-start="{f2(at)}" data-duration="{SFX_LEN[file]}" '
               f'data-track-index="{lane}" data-volume="{vol}"></audio>')

CHAPTERS = [  # id, section, kicker, line1, line2
    ("ch-hook", "hook", "KISAH SEBENAR · PUAN SYASYA", "KALAU SAYA TAK / AMBIL CL.", "MUNGKIN…"),
    ("ch-pain", "pain", "KERISAUAN SEBELUM BERSALIN", "TAK PERNAH ADA", "PENGALAMAN"),
    ("ch-problem", "problem", "CABARAN IBU BARU", "BERPANTANG SAMBIL", "JAGA BABY PRAMATANG"),
    ("ch-solution", "solution", "PENJAGAAN BABY", "DARI HARI PERTAMA,", "CL EVI YANG JAGA"),
    ("ch-food", "food", "PEMAKANAN BERPANTANG", "MENU PANTANG", "YANG TAK DISANGKA"),
    ("ch-result", "result", "SELEPAS ADA CL", "RASA LAGI", "TENANG"),
    ("ch-rec", "rec", "KENAPA ASYURA", "NEXT BABY?", "ASYURA LAGI"),
]
order = ["hook", "intro", "pain", "problem", "solution", "food", "result", "rating", "rec"]
def section_window(sec):
    s = sec_start[sec]
    nxt = order[order.index(sec) + 1] if order.index(sec) + 1 < len(order) else None
    e = sec_start[nxt] if nxt else END_AT
    return s, e

RATING_DUR = 3.6
for cid, sec, k, l1, l2 in CHAPTERS:
    s, e = section_window(sec)
    if sec == "rec":                       # rating card owns the first seconds of this section
        s = sec_start["rating"] + RATING_DUR
    hold = 6.2 if sec == "hook" else 3.0
    (comp / f"{cid}.html").write_text(chapter(cid, k, l1, l2, round(e - s, 2), hold, frame0=(sec == "hook")))
    host(cid, s, round(e - s, 2), 6)
    if sec != "hook":
        sound(f"sfx-{cid}", "whoosh-short.mp3" if len(sfx) % 2 else "whoosh.mp3", s + 0.3, 0.32, peak=0.169)
sound("sfx-open", "impact-bass-1.mp3", 0.33, 0.28, peak=0.328)

# ---- name card (intro)
s, e = section_window("intro")
nm_css = TITLE_CSS + f"""
    .name {{ position: absolute; left: 0; width: {W}px; top: 336px; text-align: center; color: #fff;
      font: 900 92px/1 'Montserrat', sans-serif; letter-spacing: .02em; text-shadow: 0 6px 30px rgba(0,0,0,.4); }}
    .sub {{ position: absolute; left: 0; width: {W}px; top: 452px; text-align: center; color: {CREAM};
      font: 700 28px/1.3 'Montserrat', sans-serif; letter-spacing: .1em; text-shadow: 0 3px 16px rgba(0,0,0,.5); }}
    .sub b {{ color: {MINT}; font-weight: 800; }}
    .rule {{ position: absolute; left: 440px; top: 436px; width: 200px; height: 3px; background: {MINT}; transform-origin: 50% 50%; }}
"""
nm = scene("namecard", nm_css,
    f"""    <div id="nm-scrim" class="scrim"></div>
    <div id="nm-name" class="name" style="font-size:{fit('PUAN SYASYA', 92)}px" data-var-text="name">PUAN SYASYA</div>
    <div id="nm-rule" class="rule"></div>
    <div id="nm-sub" class="sub">SEBULAN BERPANTANG BERSAMA<br><b>ASYURA CONFINEMENT</b></div>""",
    f"""    tl.fromTo("#nm-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, 0.1);
    tl.fromTo("#nm-name", {{ opacity: 0, scale: 1.12, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }}, 0.15);
    tl.fromTo("#nm-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "expo.out" }}, 0.45);
    tl.fromTo("#nm-sub", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }}, 0.55);
    tl.to(["#nm-name", "#nm-rule", "#nm-sub"], {{ opacity: 0, filter: "blur(6px)", duration: 0.22, ease: "power2.in" }}, {f2(e - s - 0.4)});
    tl.to("#nm-scrim", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {f2(e - s - 0.35)});""",
    [{"id": "name", "type": "string", "label": "Nama", "default": "PUAN SYASYA"}])
(comp / "namecard.html").write_text(nm)
host("namecard", s, round(e - s, 2), 6)
sound("sfx-name", "whoosh.mp3", s + 0.3, 0.3, peak=0.169)

# ---- rating card
rs = sec_start["rating"]
star = '<svg viewBox="0 0 24 24" width="64" height="64"><path fill="%s" d="M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5 1.4-7.1-5.3-5 7.2-.9z"/></svg>' % YELLOW
rt_css = TITLE_CSS + f"""
    .rt-label {{ position: absolute; left: 0; width: {W}px; top: 318px; text-align: center; color: {CREAM};
      font: 800 30px/1 'Montserrat', sans-serif; letter-spacing: .2em; text-shadow: 0 3px 14px rgba(0,0,0,.5); }}
    .rt-score {{ position: absolute; left: 0; width: {W}px; top: 368px; text-align: center; color: {YELLOW};
      font: 900 190px/1 'Montserrat', sans-serif; letter-spacing: -.02em; text-shadow: 0 10px 40px rgba(0,0,0,.45); }}
    .rt-score small {{ font-size: 110px; color: {YELLOW}; }}
    .rt-stars {{ position: absolute; left: 0; width: {W}px; top: 590px; text-align: center; }}
    .rt-stars .st {{ display: inline-block; margin: 0 6px; }}
"""
rt = scene("rating", rt_css,
    f"""    <div id="rt-scrim" class="scrim"></div>
    <div id="rt-label" class="rt-label">RATING SERVIS CL</div>
    <div id="rt-score" class="rt-score">11<small>/10</small></div>
    <div id="rt-stars" class="rt-stars">{''.join(f'<span class="st rt-st">{star}</span>' for _ in range(5))}</div>""",
    f"""    tl.fromTo("#rt-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 0);
    tl.fromTo("#rt-label", {{ opacity: 0, y: -12 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, 0.05);
    tl.fromTo("#rt-score", {{ opacity: 0, scale: 1.6, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }}, 0.2);
    tl.fromTo(".rt-st", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)", stagger: 0.07 }}, 0.55);
    tl.to(["#rt-label", "#rt-score", "#rt-stars"], {{ opacity: 0, filter: "blur(8px)", duration: 0.22, ease: "power2.in" }}, {f2(RATING_DUR - 0.35)});
    tl.to("#rt-scrim", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {f2(RATING_DUR - 0.3)});""")
(comp / "rating.html").write_text(rt)
host("rating", rs, RATING_DUR, 6)
sound("sfx-rating", "pop.mp3", rs + 0.2 + 0.12, 0.7, peak=0.121)
sound("sfx-stars", "sparkle.mp3", rs + 0.58, 0.22, peak=0.033, lane=6)
# crowd reaction once she has said "sebelas per sepuluh": a "wow" and short applause, under her voice
sound("sfx-wow", "crowd-wow.mp3", rs + 1.5, 0.34, peak=0.25, lane=7)
sound("sfx-applause", "applause-yay.mp3", rs + 1.5, 0.26, peak=0.3, lane=8)

# ---- captions (one host, every group)
cap_css = f"""
    .cg {{ position: absolute; left: 0; width: {W}px; top: 1160px; text-align: center; opacity: 0; }}
    .cg .t {{ display: inline-block; padding: 0 20px; color: #fff; font: 900 74px/1.08 'Montserrat', sans-serif;
      letter-spacing: .005em; -webkit-text-stroke: 3px rgba(0,0,0,.45); paint-order: stroke fill;
      text-shadow: 0 3px 3px rgba(0,0,0,.55), 0 0 22px rgba(0,0,0,.6), 0 0 54px rgba(0,0,0,.4); }}
    .cg .num {{ color: {YELLOW}; }}
"""
cap_markup, cap_script = [], []
for i, (s, e, g) in enumerate(cap):
    gid = f"cg{i:03d}"
    txt = " ".join(w["text"] for w in g)
    cap_markup.append(f'    <div id="{gid}" class="cg"><span class="t" style="font-size:{fit(txt, 72, 0.76, 50)}px">{" ".join(word_html(w["text"]) for w in g)}</span></div>')
    cap_script.append(f'    tl.fromTo("#{gid}", {{ opacity: 0, scale: 0.9, y: 14 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "power3.out" }}, {f2(s)});')
    cap_script.append(f'    tl.to("#{gid}", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, {f2(e - 0.08)});')
    cap_script.append(f'    tl.set("#{gid}", {{ opacity: 0, visibility: "hidden" }}, {f2(e)});')
(comp / "captions.html").write_text(scene("captions", cap_css, "\n".join(cap_markup), "\n".join(cap_script)))
host("captions", 0, END_AT, 8, kind="captions", lane=3)

# ---- end card
end_css = f"""
    .bg {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: radial-gradient(120% 80% at 50% 40%, #1BAE5C 0%, {GREEN} 55%, #0F7D41 100%); }}
    .logo {{ position: absolute; left: 250px; top: 640px; width: 580px; height: 446px; }}
    .thanks {{ position: absolute; left: 0; width: {W}px; top: 1150px; text-align: center; color: {CREAM};
      font: italic 500 46px/1.2 'Playfair Display', serif; }}
    .tag {{ position: absolute; left: 0; width: {W}px; top: 1228px; text-align: center; color: rgba(246,240,228,.85);
      font: 700 28px/1 'Montserrat', sans-serif; letter-spacing: .2em; }}
"""
end = scene("endcard", end_css,
    """    <div id="end-bg" class="bg"></div>
    <img id="end-logo" class="logo" src="assets/brand/asyura-logo-white.png" alt="Asyura Confinement" />
    <div id="end-thanks" class="thanks" data-var-text="thanks">Terima kasih, Puan Syasya</div>
    <div id="end-tag" class="tag">CONFINEMENT LADY · BERPANTANG DI RUMAH</div>""",
    """    tl.fromTo("#end-bg", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(80% at 50% 50%)", duration: 0.55, ease: "power3.inOut" }, 0);
    tl.fromTo("#end-logo", { opacity: 0, scale: 0.92, filter: "blur(12px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, 0.35);
    tl.fromTo("#end-thanks", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 0.85);
    tl.fromTo("#end-tag", { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "power2.out" }, 1.1);""",
    [{"id": "thanks", "type": "string", "label": "Ucapan", "default": "Terima kasih, Puan Syasya"}])
(comp / "endcard.html").write_text(end)
host("endcard", END_AT, END_DUR, 9)
sound("sfx-end", "whoosh-cinematic.mp3", END_AT + 0.3, 0.3, peak=2.546, lane=6)

# ---------------------------------------------------------------- root
GRADE = (PROJ / ".grade-interview.json").read_text().strip() if (PROJ / ".grade-interview.json").exists() else ""
GRADE_B = (PROJ / ".grade-broll.json").read_text().strip() if (PROJ / ".grade-broll.json").exists() else ""
ga = f" data-color-grading='{GRADE}'" if GRADE else ""
gb = f" data-color-grading='{GRADE_B}'" if GRADE_B else ""

iv = []
for i, c in enumerate(clips):
    iv.append(f'        <video id="iv{i+1:02d}" class="clip" src="assets/interview/syasya-selects.mp4" data-start="{f2(c["at"])}" '
              f'data-duration="{f2(c["dur"])}" data-media-start="{f2(c["media_start"])}" data-has-audio="true" data-volume="1" '
              f'data-fade-in="0.02" data-fade-out="0.02" data-track-index="0" playsinline{ga}></video>')
bv, b_script = [], []
for b in broll:
    bv.append(f'      <div id="w-{b["id"]}" class="bw"><video id="{b["id"]}" class="clip" src="assets/broll/{b["id"]}.mp4" data-start="{f2(b["at"])}" '
              f'data-duration="{f2(b["dur"])}" data-track-index="1" muted playsinline{gb}></video></div>')
    b_script.append(f'      tl.fromTo("#w-{b["id"]}", {{ scale: 1.0 }}, {{ scale: 1.07, duration: {f2(b["dur"])}, ease: "none" }}, {f2(b["at"])});')
cam_script = [f'      tl.set("#cam", {{ scale: {FRAMES[f][0]}, x: {FRAMES[f][1]}, y: {FRAMES[f][2]} }}, {f2(t)});' for t, f in cam_keys]
dips = []
for sec in order[1:]:
    t = sec_start[sec]
    dips.append(f'      tl.to("#dip", {{ opacity: 0.38, duration: 0.1, ease: "power2.in" }}, {f2(max(t - 0.1, 0))});')
    dips.append(f'      tl.set("#dip", {{ opacity: 0 }}, {f2(t)});')

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; font-family: 'Montserrat', sans-serif; }}
      #cam, #broll {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
      #cam {{ z-index: 1; }}
      #broll {{ z-index: 2; }}
      #cam video, .bw video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .bw {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
      #dip {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: #000; opacity: 0; z-index: 5; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f2(TOTAL)}" data-width="{W}" data-height="{H}">
      <!-- Interview cuts (story order, pauses > 0.3 s removed). Camera punch-ins live on #cam. -->
      <div id="cam">
{chr(10).join(iv)}
      </div>
      <!-- Behind-the-scenes B-roll: CL menguruskan baby, makanan pantang -->
      <div id="broll">
{chr(10).join(bv)}
      </div>
      <div id="dip" data-layout-ignore></div>
      <!-- Titles, rating, captions, end card -->
{chr(10).join(hosts)}
      <!-- Sound effects -->
{chr(10).join(sfx)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cam", {{ transformOrigin: "50% 50%" }}, 0);
{chr(10).join(cam_script)}
{chr(10).join(b_script)}
{chr(10).join(dips)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
(PROJ / "index.html").write_text(index)
print(f"total {TOTAL}s  speech {SPEECH_END}s  end card @ {END_AT}s  clips {len(clips)}  broll {len(broll)}  caption groups {len(cap)}")
