# Asyura Confinement — Customer Testimonial Video Style

The house style for customer testimonial videos (Reels / TikTok / Shorts), first made for
**Puan Edlin Nur** (`edlin-testimoni/`, approved and rendered 7 Dec 2026). Every new customer
video is a copy of that project with the customer's own footage, words, screenshot and food
photos swapped in. Structure, motion, colour, type and sound stay the same.

> **For Claude:** when the user asks for "video testimoni customer lain", "sama macam Edlin" or
> similar, follow this file step by step. Start with `tools/new-customer.sh <slug>`, never from
> scratch. Show a draft preview (`render --quality draft`) and **do not render the final until the
> user approves it**. Reply to the user in Malay.

---

## 1. Format

- 9:16, 1080×1920, 30 fps, **under 60 s** (Edlin: 55.1 s). HyperFrames `0.10.18`.
- Audience: professional Malaysian mothers and families. Calm and premium, not loud.
- **No background music.** Audio is only the TTS intro voice, the customer's own voice in the
  short intro clip before the freeze, and SFX.
- **No captions or subtitles** anywhere.
- Safe zone for text: y 288–1248, x 120–888 (right edge 780 below y 840 because of the TikTok
  buttons). Food photos may go below 1248.

## 2. Scene structure (Edlin timings)

| # | Scene | File | Start – end | Length |
|---|-------|------|-------------|--------|
| 1 | Intro: interview clip plays, then freezes. Sticker cut-out with white outline, halftone circle reveal, boiling doodles (crown and sparkles), "THIS IS" tag, name in Caveat Brush, pill "Customer of **Asyura Confinement**". TTS voice: "Hi! This is Puan ___, customer of Asyura Confinement!" | `s1-intro.html` | 0 – 6.2 | 6.2 |
| 2 | Highlight storm. Footage is **muted**. Plays ~0.7 s, then **freezes** (white flash, punch-in, dim vignette, click). Positive-word cards pop in one by one over the frozen frame, then blow away. Two waves: freeze A (4 words), freeze B (5 words). | `s2-storm.html` | 6.2 – 15.9 | 9.7 |
| 3 | "What does she say about / *Asyura Confinement?*". Blurred BTS bg, gold DM Serif italic, hand-drawn underline. | `s3-question.html` | 15.9 – 18.3 | 2.4 |
| 4 | WhatsApp testimonial screenshot. Header "REAL FEEDBACK" + "Puan ___ · selepas 21 hari berpantang". Card pans paragraph to paragraph, yellow marker highlights draw over the key lines, a cream quote panel transcribes 4 quotes word by word (key words in *gold italic*), step counter "1 / 4". | `s4-testimoni.html` | 18.3 – 34.3 | 16 |
| 5 | "MENU PANTANG / Pantang makan / *apa tu?*". Editorial title card over a blurred, darkened food photo, gold corner brackets drawing in, lines rising out of masks. Exits with a cream panel wiping up. | `s5-pantang.html` | 34.3 – 36.1 | 1.8 |
| 6 | Food orbit. "21 HARI BERPANTANG / Menu Pantang", then 8 food cards orbit a dashed gold ellipse. Each one enlarges in turn under its meal title: **Breakfast** (Sarapan) → **Lunch** (Makan Tengah Hari) → **Dinner** (Makan Malam). | `s6-food.html` | 36.1 – 50.1 | 14 |
| 7 | Outro. Customer footage (muted) under a dark top gradient: "Berpantang dengan tenang, / *dijaga sepenuh hati.*", gold rule, ASYURA CONFINEMENT, "Confinement Lady · Rawatan · Menu Pantang", gold pill CTA "Tempah slot anda sekarang". | `s7-outro.html` | 50.1 – 55.1 | 5 |

Scene hosts live on lane 1 of `index.html`. If a scene changes length, shift every later scene
host **and** every later SFX `data-start` by the same amount, and change the root
`data-duration`.

## 3. Look

**Palette**

| Role | Hex |
|------|-----|
| Sage green | `#4e6b52` |
| Deep green (dark grounds) | `#1f2e25`, `#1c2a21`, `#2a4031` |
| Cream (light grounds) | `#f6f0e6` |
| Gold | `#f3d48b` (text on dark), `#c9a15c` (rules/frames), `#8a6a2f` (small caps on cream) |
| Marker highlight | soft yellow, see `.s4-hl` |

**Fonts** (in `assets/fonts/`)
- DM Serif Display and DM Serif Display Italic for headlines.
- Montserrat (bundled) for kickers in spaced caps, UI text and the brand name.
- Caveat Brush for the intro name and meal titles.
- Gochi Hand for doodle accents.
- Minimum text size is 28 px.

**Colour grades.** Apply them with `hyperframes media-treatment --file <html> --selector <#id> --grading '<json>' --apply`, never with hand-made CSS filters.
- **Interview footage and stills (Natural Portrait):**
  `{"preset":"skin-soft","intensity":0.62,"adjust":{"exposure":0.04,"contrast":0.07,"highlights":-0.14,"shadows":0.1,"whites":-0.04,"blacks":-0.04,"temperature":-0.04,"tint":0.01,"vibrance":0.04,"saturation":0.02},"details":{"vignette":0.05}}`
  The cut-out PNG gets the same grade without the vignette.
- **BTS backgrounds:** skin-soft at 0.6 plus `"effects":{"blur":0.55}`.
- **Food (Product Polish):**
  `{"intensity":0.7,"adjust":{"exposure":0.05,"contrast":0.07,"highlights":-0.08,"shadows":0.08,"whites":0.03,"blacks":-0.03,"temperature":0.02,"vibrance":0.06,"saturation":0.04}}`
- **S5 food background:** Food grade plus `"effects":{"blur":0.4}`, under a sage radial wash.

If the new footage is lit differently (darker room, warmer lamps), compare two or three grades
with `hyperframes grade-compare` on a still and choose one before applying it.

## 4. Sound

- **Intro voice:** `hyperframes tts "<text>" --voice af_bella --speed 1.05` (Kokoro). Spell the
  text phonetically so it is pronounced right, for example
  `"Hi! This is Poo-ahn Edlin Noor... customer of Ashura Confinement!"`. Check it with
  faster-whisper (`language="en"`) and get the word timings. The name animation and the
  name sparkle SFX are timed to the word where the name starts.
- **SFX** come from `assets/sfx/`. Peak offsets, so an SFX starts *before* its visual beat:
  click 0.073, impact-bass-1 0.073, pop 0.12, sparkle 0.027, whoosh and whoosh-short 0.162,
  riser 3.47.

**SFX pattern**

| Scene | SFX |
|-------|-----|
| S1 | riser into the freeze, then impact and click on the freeze, sparkle on the name, pop on the pill, whoosh out |
| S2 | click on each freeze, pop on each word, sparkle accents, whoosh-short on each blow-away |
| S3 | whoosh, typing, pop |
| S4 | whoosh in, then one soft cue per quote |
| S5 | whoosh, then impact-bass-1 at **vol ≤ 0.25** (0.4 was too heavy) and a light sparkle |
| S6 | whoosh in, a whoosh-short on each meal title, a pop on each enlarged card |
| S7 | whoosh, sparkle |

SFX that overlap in time go on separate track lanes (12/13/14).

## 5. What to swap for a new customer

`tools/new-customer.sh` copies the project. Then replace these items. Every timing below is
Edlin's; re-derive each one from the new footage.

**Assets**
- `assets/video/<slug>.mp4` is the interview proxy. Create it from the original with:
  ```bash
  ffmpeg -i Video1.mov -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 18 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -af "highpass=f=90,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5" assets/video/<slug>.mp4
  ```
  Then point every `src="assets/video/edlin.mp4"` (in s1, s2, s7) at the new file.
- `assets/video/bts2.mp4` and `bts_close.mp4` are BTS clips (S4 bg and S3 bg). Reuse Edlin's
  only if the new customer has no BTS of their own.
- `assets/img/edlin_freeze.png` is the intro freeze frame. Pick a frame with eyes open, smiling,
  centred and hands visible; check several with a face-crop contact sheet. Then:
  - `hyperframes remove-background <freeze> -o <cutout>.png --quality best`
  - `python3 tools/make-outlines.py <proj>/assets/img/<cutout>.png <proj>/assets/img` to
    regenerate `outline_0..2.png`, the 3 boiling white sticker outlines.
- `assets/img/s2_freeze_a.jpg` and `s2_freeze_b.jpg` are the storm freeze frames. Extract them
  with `ffmpeg -ss <t> -i <video> -frames:v 1 -q:v 1`, and the S2 `<video>` `data-media-start`
  must end exactly on that frame. Choose them the same way: eyes open, good expression.
- `assets/img/testimoni.jpg` is the WhatsApp screenshot.
- `assets/img/food_b*`, `food_l*` and `food_d*` are the food photos (breakfast, lunch, dinner).
  Edlin had 2 + 3 + 3 = 8.
- `assets/audio/intro_voice.wav` is the new TTS.

**Text and timing per scene**
- **index.html:** the `<title>`; the `voice-intro` start; the S1 sparkle SFX at the name.
- **s1-intro.html:**
  - `data-media-start` of the clip (Edlin 4.15). The clip runs 1.6 s and ends on the freeze frame.
  - The `#s1-name` letters: one `<span>` per letter, `&#160;` for spaces.
  - The name tween time, which should match the TTS word timing.
  - The cut-out/stage transform-origin, if the customer sits elsewhere in frame.
- **s2-storm.html:**
  - The two clips' `data-media-start` (Edlin 6.1 and 28.3) and the freeze images.
  - Punch-in targets `#s2-cam-a` and `#s2-cam-b` (x, y, scale), so the face stays clear of the
    word cards.
  - The 9 word cards, taken from the customer's own testimonial (short, positive, ≤ 3 words,
    for example "Sangat prihatin", "Terbaik!", "CL <name> ♥").
  - Card `left`/`top` positions, so no card covers the face.
- **s4-testimoni.html:**
  - The sub-header name.
  - The `alt` text.
  - `W` (the screenshot width in px).
  - The `Q[]` pan targets: `yc` is the screenshot row to centre and `s` is the scale.
  - The `.s4-hl` marker boxes in screenshot pixels. Measure them from the text rows (dark-pixel
    row and word-gap scan) rather than guessing.
  - The four transcribed quotes in `#s4-q1..4`, one `<span class="w">` per word. Wrap key
    phrases in `<em>` and join their words with `&#160;`.
- **s5-pantang.html:** the background food photo (choose the most colourful plate).
- **s6-food.html:**
  - The 8 `<img>` sources and `alt`s.
  - `FOCUS` (card index → focus time) and the three `label()` windows. Card order around the
    ring is b1, l1, d1, b2, l2, d2, l3, d3, so the meals interleave on the orbit.
  - If the number of photos per meal differs, change `N`, the cards, `FOCUS` and the label
    windows together. Each focus holds 1.25 s.
- **s7-outro.html:** `data-media-start` (Edlin 34.6). Choose a calm, smiling moment; it is muted.

**Reading the testimonial**
- Transcribe the interview with faster-whisper `large-v3`, `language="ms"`, `word_timestamps=True`,
  on loudnorm'd 16 kHz mono audio. This finds the good moments and the storm words.
- Read the WhatsApp screenshot yourself, and keep the customer's wording.

## 6. Work loop

1. Get the customer's Drive folder: `gdown --folder <url>`. Put it in the scratchpad, never in
   the repo.
2. Run `tools/new-customer.sh <slug>` and make the proxies.
3. Swap assets and text (section 5).
4. Run `npx hyperframes check`. Fix every error, and fix warnings on text (safe zone, contrast,
   min size, line_unread).
5. Run `npx hyperframes snapshot --at ...` at every scene you changed and look at the frames:
   faces clear of text, highlight boxes on the right words, freeze frames with open eyes.
6. Render the preview with `render --quality draft -o <scratchpad>/preview.mp4` (~45 min on the
   cloud box). Send it to the user and wait.
7. After approval, render the final with
   `render --quality delivery -o renders/Asyura_Testimoni_<Nama>_9x16.mp4`. Send it, then
   commit and push the project (renders and mp4 proxies are gitignored).

## 7. Tooling notes (cloud session)

- Run `npm install hyperframes@0.10.18` in the scratchpad, then use
  `node <scratchpad>/node_modules/hyperframes/bin/hyperframes.mjs`. Run
  `hyperframes telemetry disable` before first use.
- `remove-background` needs onnxruntime-node without CUDA:
  `npm install onnxruntime-node@1.21.1 --onnxruntime-node-install-cuda=skip --prefix /root/.cache/hyperframes/optional/onnxruntime-node@1.21.1`
- TTS needs `pip install kokoro-onnx soundfile`. Transcription needs `pip install faster-whisper`;
  pass it numpy audio read with soundfile.
- `media-treatment --apply` reformats the HTML and adds `data-hf-id` attributes. Re-read the
  file before making scripted edits after it.
- SVG doodles drawn through `<use>` need inline `fill="none"` and
  `style="stroke-dasharray:1;stroke-dashoffset:1"`, because CSS classes do not reach `<use>`
  clones.
- Tweens that start late or repeat need `immediateRender:false`.
- Keep everything deterministic: no `Math.random()`, no timers.
