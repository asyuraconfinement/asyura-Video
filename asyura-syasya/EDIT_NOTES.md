# Asyura Confinement Care — Testimoni Puan Syasya (9:16, 1080×1920)

**Durasi:** 82.8 s (ucapan 79.0 s + end card logo 3.6 s) — bawah 1 min 30 s.
**Status:** PREVIEW sahaja. Belum render.

## Struktur cerita (bukan ikut turutan soalan)

| Masa | Bahagian | Apa Puan Syasya kata |
|---|---|---|
| 000.0s | HOOK | Kalau saya tak ambil cl, mungkin sekarang tengah serabut sangat. tengah serabut takut. |
| 006.8s | INTRO | Hai, nama saya syasya. hari ni saya dah berpantang dengan cl asyura selama sebulan. dan hari ni hari terakhir. |
| 014.5s | PAIN POINT | Perkara yang paling saya risau mungkin cara nak jaga baby lah kot. sebab ni first baby. so, tak pernah ada experience. tak tahu sakit dia macam mana kan. |
| 024.5s | PROBLEM | Baby saya pramatang. kita orang banyak macam keluar masuk hospital kan. masa ni kan kita nak heal kan. so dalam masa yang sama nak jaga baby, kena jaga emosi apa semua. |
| 033.8s | SOLUTION | Saya rasa memang dari awal dia jaga memang mandikan semua. dia yang buat, dia belajar menyusu semua pakai botol pun dengan cl evi juga. masa first time susukan pun dengan dia juga. saya sendiri belajar mandikan baby, uruskan baby dengan cl lah sebab tak pernah kan |
| 049.8s | EXPERIENCE | Yang paling saya suka mostly sayur yang kak evi masak. saya tak pernah makan buah naga sebelum ni. masa pantang ni baru makan and tak sangka suka. |
| 058.9s | RESULT | Yang saya perasan bila dah ada cl, saya rasa lagi tenang. sebab kita tahu macam ada orang yang boleh tolong sama-sama jaga kan. |
| 066.4s | RATING | 11/10 kot. |
| 068.0s | RECOMMENDATION | Kalau nak tukar hari ke, nak tambah hari ke apa, waktu semua boleh fleksibel kan. rasa macam next time, insyaallah, kalau ada next baby memang dengan asyura lagi lah kot. |

Logo Asyura Confinement + "Terima kasih, Puan Syasya" di hujung (79.2 s).

## Apa yang dibuat
- **Transcribe**: Whisper large-v3 (Bahasa Melayu) dengan timing setiap perkataan → `data/transcript-raw.json`.
- **Potongan**: hanya jawapan Puan Syasya (suara interviewer dibuang). Setiap jeda ≥ 0.28 s dan bunyi "haa/hmm" dibuang; semakan semula audio hasil potongan: **0 jeda ≥ 0.5 s**.
- **Audio**: suara Puan Syasya diseimbangkan — high-pass 90 Hz, buang hingar (afftdn), compressor, dynamic normalizer, loudnorm −15 LUFS / −1.5 dBTP.
- **Caption**: maksimum 3 perkataan, HURUF BESAR, nombor kuning (#FFD21F), dalam 40% bawah skrin (y 1160 px).
- **Colour grade** (HyperFrames media-treatment): skin-soft 0.75, warm +0.14, highlights −0.24, contrast +0.12, vignette 0.12 (interview); versi lebih ringan untuk B-roll.
- **Punch-in kamera** pada setiap jump cut (wide / medium 1.28× / tight 1.55×).
- **B-roll** dari folder Behind the Scenes: CL tukar baju & uruskan baby, susukan pakai botol, dukung baby, makanan pantang, set pantang Asyura.
- **SFX**: impact pada hook, whoosh pada setiap tajuk bab, pop + sparkle pada rating 11/10, whoosh sinematik ke logo.
- **Tiada muzik latar** — tiada sumber muzik berlesen dalam projek. Letak fail lagu dalam `assets/` kalau mahu, saya boleh mix (duck bawah suara ~0.14).

## Semakan v2 (maklum balas klien)
- Hook berhenti pada "tengah serabut" — "la kot" dibuang.
- Tajuk hook: "KALAU SAYA TAK AMBIL CL. MUNGKIN…".
- Semua "aaa / haa / erm" dan perkataan "kot" dibuang. Setiap potongan disemak dengan transkripsi semula audio yang telah disambung (dengan dan tanpa prompt pengesan filler) serta pitch suara (filler Puan Syasya = vokal rata ~190–220 Hz).
- "Hai," di awal intro dibuang, jadi intro bermula pada "Nama saya Syasya".
- B-roll pada ~0:15 ditukar kepada shot CL menyusukan bayi yang jelas fokus (IMG_9965). Shot DJI lama kabur dan banyak dinding.
- Tempoh baharu: 76.0 s (ucapan 72.2 s + logo 3.6 s). Tiada jeda ≥0.5 s.
- Kapsyen disempitkan ke lajur 610 px supaya jauh dari butang TikTok.

## Semakan v3
- "la kot" dimasukkan semula selepas "tengah serabut" (hook, ~0:04). Klien rasa lebih natural.
- "kot" dimasukkan semula pada rating ("sebelas per sepuluh kot"). Kapsyen: 11/10 KOT!
- Rating lebih meriah: selepas "kot", bunyi "wow" penonton + tepukan & sorakan pendek (2.8 s, fade-out), di bawah suara (vol 0.34 / 0.26), selain pop + sparkle sedia ada.
- Kredit wajib (CC BY 4.0): "Crowd Wow Sound Effect 1.wav" by AudioSea (freesound.org/people/AudioSea/sounds/581410). Tepukan ialah CC0. Lihat `assets/sfx/CREDITS.md`.
- Tempoh: 77.0 s.

## Fail
- `index.html` — timeline utama (38 potongan interview, 11 B-roll, SFX, punch-in).
- `compositions/` — hook, namecard, tajuk bab, rating, captions, endcard.
- `assets/interview/syasya-selects.mp4` — bahagian interview yang digunakan (dengan handle 0.3 s) + audio yang telah diproses.
- `../tools/` — skrip yang jana edit ini (edl.py → selects.py → broll_time.py → build.py).

## Preview
```bash
cd asyura-syasya
npx hyperframes@0.10.15 preview      # buka Studio di browser
npx hyperframes@0.10.15 render -o asyura-syasya.mp4   # bila dah approve
```
