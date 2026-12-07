# Testimoni Puan Edlin Nur — Asyura Confinement (HyperFrames)

9:16, 1080×1920, 30 fps, 55.1 s. Tiada muzik latar (hanya suara intro + SFX).

| # | Scene | Masa |
|---|-------|------|
| 1 | Intro freeze-frame: sticker cut-out, halftone, doodle boil, suara "Hi, this is Puan Edlin Nur…" | 0 – 6.2 |
| 2 | Video sambung (senyap) → freeze frame + highlight storm kata positif, 2 gelombang | 6.2 – 15.9 |
| 3 | "What does she say about Asyura Confinement?" | 15.9 – 18.3 |
| 4 | Screenshot testimoni WhatsApp + marker highlight + transkripsi 4 petikan | 18.3 – 34.3 |
| 5 | "Pantang makan apa tu?" — pembuka editorial atas gambar makanan kabur | 34.3 – 36.1 |
| 6 | Orbit menu pantang — Breakfast / Lunch / Dinner | 36.1 – 50.1 |
| 7 | Outro | 50.1 – 55.1 |

## Footage proxies (not in git)

From the Drive folder originals (4K HEVC, rotated):

```bash
ffmpeg -i Video1.mov -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -af "highpass=f=90,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5" assets/video/edlin.mp4
ffmpeg -i Bts2.MOV -map 0:v:0 -an -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 19 -pix_fmt yuv420p assets/video/bts2.mp4
ffmpeg -ss 52 -i BTS.MOV -t 12 -map 0:v:0 -an -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 19 -pix_fmt yuv420p assets/video/bts_close.mp4
```

## Commands

```bash
npx hyperframes check            # lint + layout
npx hyperframes preview          # Studio
npx hyperframes render --quality delivery -o renders/final.mp4
```

SFX: bundled HyperFrames set (Pixabay licence).
Intro voice: Kokoro TTS (af_bella).
