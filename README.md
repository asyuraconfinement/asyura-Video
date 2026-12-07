# asyura-Video

Video testimoni pelanggan Asyura Confinement (Tira), disunting dengan [HyperFrames](https://hyperframes.heygen.com).

- **Video akhir:** `output/testimoni-tira-asyura.mp4`. Format 9:16, 1080x1920, 30 fps, kira-kira 70 saat.
- **Projek HyperFrames:** `testimoni-tira/`. Fail utama ialah `index.html`. Babak lain ada dalam `compositions/`: hook, chip waktu, caption dan end card.
- **Skrip suntingan:** `tools/`.

## Aliran kerja

1. **Transkripsi.** Whisper large-v3 (bahasa Melayu) dengan cap masa setiap perkataan. Pas kedua guna prompt "filler" supaya bunyi *aaa/haa/erm* turut dikesan.
2. **Cut list.** Senarai potongan disimpan dalam `tools/cuts.json` dan dihasilkan oleh `tools/assemble.py`.
   - Soalan dan suara interviewer dibuang.
   - Bunyi filler, ayat berulang ("pukul pukul", "scrub scrub", "rehat rehat") dan ayat yang diperbetulkan semula juga dibuang.
   - Setiap jeda dalaman lebih 0.3 s dipendekkan. Tiada jeda lebih 0.5 s yang tinggal.
   - Potongan dibuat ikut grid frame 30 fps supaya video kekal sync dengan suara.
3. **Audio suara pelanggan.** Rantaian ffmpeg: highpass, denoise (`afftdn`), EQ (kurangkan bunyi "lumpur", tambah presence), compressor dan `dynaudnorm`. LRA turun dari 6.9 LU ke 3.0 LU, jadi suara lebih stabil.
4. **Komposisi.** `tools/build_composition.py` menjana `index.html` dan `compositions/*.html` daripada `tools/pieces.json` dan `tools/captions.json`.
5. **Grade warna.** Resipi *Natural Portrait* (`skin-soft`) HyperFrames digunakan melalui `hyperframes media-treatment`.

## Jana semula

```bash
python3 tools/build_composition.py
cd testimoni-tira
npx hyperframes@0.10.18 check
npx hyperframes@0.10.18 render -o ../output/testimoni-tira-asyura.mp4 -q delivery
```

Dua fail tidak disimpan dalam git kerana terlalu besar:

- `assets/aroll.mp4`: dijana oleh potongan ffmpeg dalam `tools/assemble.py` daripada `IMG_6041.MOV`.
- `assets/bts.mp4`: klip TikTok BTS yang di-upscale ke 1080x1920.

## Kredit

- **Footage:** temubual pelanggan dan klip BTS TikTok milik pelanggan.
- **Muzik:** "Frozen Ripples" oleh cookies+policy (Freesound #572447), CC0.
- **SFX:** pustaka bundle HyperFrames (Pixabay Content License).
- **Logo:** asyuraconfinement.com.
