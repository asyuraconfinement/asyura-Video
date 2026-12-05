# Preview — Review Puan Edlin Nur × Asyura Confinement

**Status: PREVIEW SAHAJA — belum render.** Render hanya selepas diluluskan.

- Format: 9:16, 1080×1920, 24 fps (ikut footage asal)
- Panjang: **49.9 s** (46.7 s ucapan + 3.2 s logo)
- Storyboard: [`snapshots/preview/contact-sheet-1.jpg`](snapshots/preview/contact-sheet-1.jpg), [`contact-sheet-2.jpg`](snapshots/preview/contact-sheet-2.jpg)

## Skrip & susunan

| Masa | Bahagian | Kata-kata Puan Edlin | Grafik / bunyi |
|---|---|---|---|
| 0.0–4.3 | **Hook** | "Very very last minute saya nak dapat, sebab emergency c-section kan hari tu" | Teks atas: *BERSALIN — EMERGENCY C-SECTION — & perlukan CL saat-saat akhir* · whoosh · punch-in 1.35× |
| 4.3–8.8 | **Hook** | "Kakak pun bertukar jadi orang jaga baby, for hours, dekat hospital" | Teks atas: *TAPI KAKAK CL INI — JAGA BABY BERJAM-JAM — di hospital* · whoosh · punch-in 1.6× |
| 8.8–13.4 | Kenal Asyura | "Tengok dekat Instagram, tengok review… alhamdulillah" | Kad nama: *PUAN EDLIN NUR · 21 HARI BERPANTANG BERSAMA ASYURA CONFINEMENT* · pop |
| 13.4–18.1 | Rawatan | "Pagi saya bangun dia dah prepare everything, makan pun dah, tak payah fikir sangat" | Label *RAWATAN & PENJAGAAN* · whoosh |
| 18.1–26.3 | Pemakanan | "Saya nak kurangkan berat badan sikit, so kakak tahu porsi nasi macam mana… dia cukup-cukupkan lauk tu… berjaya sikit lah, turun-turun" | Label *PEMAKANAN BERPANTANG* · whoosh |
| 26.3–37.3 | Rutin | "Mandian herba dah siap, boleh mandi… dah tidur, kita orang buat rawatan, urut semua… kakak sediakan makanan semua, kalau ada baju nak kena basuh kakak tahulah" | Label *RUTIN HARIAN* · whoosh |
| 37.3–42.9 | Rating | "Kakak very accommodative lah… kakak faham lah kenapa saya tak boleh buat ni, buat itu semua" | **5/5** kuning + 5 bintang · pop + sparkle |
| 42.9–46.7 | Penutup | "Panggil je akak, ambil baby, senang sikit lah" | — |
| 46.4–49.9 | Logo | — | Kad logo Asyura Confinement · impact bass |

## Apa yang dibuat

- **Potongan:** 26 potongan daripada klip 3 min 37 s. Semua jeda lebih 0.25 s dibuang (tiada jeda lebih 0.5 s), "erm"/teragak-agak di dalam perkataan dipangkas, ayat ulangan dibuang.
- **Suara pewawancara dibuang sepenuhnya** — hanya ayat Puan Edlin disimpan (dipisah ikut kekuatan mic klip: Puan Edlin −17 hingga −31 dB, pewawancara −36 hingga −45 dB).
- **Suara Puan Edlin diseimbangkan:** turun-naik suara dari 16.9 LU → 3.0 LU; kelantangan −15.2 LUFS, puncak −1.4 dBTP. Rantaian: buang dengung/desis, kurangkan bunyi latar, EQ kejelasan, compressor, leveller, loudnorm.
- **Caption:** maksimum 3 perkataan, HURUF BESAR (Montserrat ExtraBold), nombor kuning `#FFD23F`, dalam 20% bawah skrin (y 1560–1710).
- **Punch-in** 1.0× / 1.3× / 1.35× / 1.6× bertukar pada setiap potongan supaya jump cut nampak disengajakan.
- **Gred warna premium** (HyperFrames media-treatment, resipi Natural Portrait): kurangkan highlight & cahaya oren lampu, angkat bayang, putih lebih bersih, kontras +, vignette halus.
- **Kesan bunyi** (bundled, lesen Pixabay): 6 whoosh/pop pada teks & label, pop + sparkle pada rating, impact bass pada logo. Tiada muzik latar.

## Perlu keputusan / perhatian

1. **Logo** — kad penutup sekarang guna *wordmark sementara* "ASYURA CONFINEMENT". Hantar fail logo (PNG lut sinar atau SVG) untuk ganti.
2. **"Lima" (rating 5)** — jawapan sebut "lima" terlalu perlahan untuk datang dari mic Puan Edlin (−45 dB), jadi ia dibuang bersama suara pewawancara. Rating ditunjuk dengan grafik 5/5. Kalau suara itu memang Puan Edlin, ia boleh dimasukkan semula.
3. **Caption di 20% bawah** — ikut permintaan, tapi di TikTok/Reels kawasan ini ditindih nama akaun & caption platform. Zon paling selamat ialah di atas y 1248 (≈65% tinggi). Boleh naikkan jika mahu.
4. **Hook** — teks hook ialah ringkasan saya; ayat sebenar Puan Edlin ada dalam caption.
5. **Muzik latar** — tiada (tiada sumber muzik berlesen disambung). Boleh tambah jika ada lagu.

## Jana semula & render (selepas lulus)

```bash
# 1. A-roll (perlu video asal dari Drive: Interview session Puan Edlin Nur)
python3 tools/cut_aroll.py <dji_export_…191942….MOV> edl.json assets/aroll.mp4 /tmp/cuts
# 2. Komposisi (jika EDL berubah)
python3 tools/build_comp.py edl.json
# 3. Semak & render
npx hyperframes check
npx hyperframes render
```

Cut list dijana dari `transcript/interview_words.json` oleh `tools/build_edl.py` (sunting `PHRASES` di sana untuk ubah ayat).
