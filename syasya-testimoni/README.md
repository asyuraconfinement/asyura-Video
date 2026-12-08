# Testimoni Puan Syasya — Asyura Confinement (HyperFrames)

9:16, 1080×1920, 30 fps, 52.6 s. Gaya sama seperti `edlin-testimoni/` (lihat
`../ASYURA-TESTIMONI-STYLE.md`). Tiada muzik latar (hanya suara intro + SFX).

| # | Scene | Masa |
|---|-------|------|
| 1 | Intro freeze-frame: sticker cut-out, halftone, doodle boil, suara "Hi, this is Puan Syasya…" | 0 – 6.2 |
| 2 | Video sambung (senyap) → freeze frame + highlight storm kata positif, 2 gelombang | 6.2 – 15.9 |
| 3 | "What does she say about Asyura Confinement?" | 15.9 – 18.3 |
| 4 | Screenshot testimoni WhatsApp + marker highlight + transkripsi 4 petikan | 18.3 – 34.3 |
| 5 | "Pantang makan apa tu?" — pembuka editorial atas gambar makanan kabur | 34.3 – 36.1 |
| 6 | Orbit menu pantang — Breakfast / Lunch / Dinner (2 + 2 + 2 gambar) | 36.1 – 47.6 |
| 7 | Outro | 47.6 – 52.6 |

Footage timings in `syasya.mp4`: intro clip 6.1333 (freeze frame 232), storm A 140.7
(freeze frame 4242), storm B 159.3 (freeze frame 4800), outro 248.

Colour grade: footage is a bright, cool, white-walled room, so it uses a warmer "premium" grade
instead of Edlin's Natural Portrait: skin-soft 0.6, highlights −0.42, contrast +0.18, temperature
+0.11, cyan wall and magenta sofa desaturated with HSL secondaries, vignette 0.28, grain 0.04.
BTS backgrounds get the same grade with blur 0.55 and no vignette.

## Footage proxies (not in git)

From the Drive folder originals (DJI 10-bit HEVC; BTS from iPhone 4K, rotated):

```bash
ffmpeg -i Video_..._0217_D_..._video_original.mp4 -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -af "highpass=f=90,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5" assets/video/syasya.mp4
ffmpeg -t 20 -i Video_..._0214_D_..._video_original.mp4 -map 0:v:0 -an -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p assets/video/bts2.mp4
ffmpeg -i IMG_9956.mov -map 0:v:0 -an -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p assets/video/bts_close.mp4
```

## Commands

```bash
npx hyperframes check            # lint + layout
npx hyperframes preview          # Studio
npx hyperframes render --quality delivery -o renders/Asyura_Testimoni_Syasya_9x16.mp4
```

SFX: bundled HyperFrames set (Pixabay licence).
Intro voice: Kokoro TTS (af_bella).
