# asyura-Video

Video testimoni pelanggan Asyura Confinement (Tira), disunting dengan [HyperFrames](https://hyperframes.heygen.com).

- **Status:** draf v2 (belum di-render). `output/testimoni-tira-asyura.mp4` ialah render v1 yang lama.
- **Format:** 9:16, 1080x1920, 30 fps, kira-kira 70 saat. Tiada muzik latar; hanya suara pelanggan dan SFX.
- **Projek HyperFrames:** `testimoni-tira/`. Fail utama ialah `index.html`. Babak lain ada dalam `compositions/`: hook, chip waktu, caption dan end card.
- **Skrip suntingan:** `tools/`.

## Aliran kerja

1. **Transkripsi.** Whisper large-v3 (bahasa Melayu) dengan cap masa setiap perkataan. Pas kedua guna prompt "filler" supaya bunyi *aaa/haa/erm* turut dikesan.
2. **Cut list.** Senarai potongan disimpan dalam `tools/cuts.json` dan dihasilkan oleh `tools/assemble.py`.
   - Soalan dan suara interviewer dibuang.
   - Bunyi filler, ayat berulang ("pukul pukul", "scrub scrub", "rehat rehat") dan ayat yang diperbetulkan semula juga dibuang.
   - Setiap jeda dalaman lebih 0.3 s dipendekkan. Tiada jeda lebih 0.5 s yang tinggal.
   - Potongan dibuat ikut grid frame 30 fps supaya video kekal sync dengan suara.
3. **Audio suara pelanggan (v2).** Rantaian ffmpeg yang lebih lembut supaya suara tidak "pecah": highpass 75 Hz, denoise ringan (`afftdn nr=6`), EQ halus, compressor nisbah 2:1, `dynaudnorm` perlahan dan limiter -1 dBTP. Dinormalkan ke -16 LUFS.
4. **Komposisi.** `tools/build_composition.py` menjana `index.html` dan `compositions/*.html` daripada `tools/pieces.json` dan `tools/captions.json`.
5. **Grade warna.** Resipi *Natural Portrait* (`skin-soft`) HyperFrames digunakan melalui `hyperframes media-treatment`.

## Jana semula

```bash
python3 tools/build_composition.py
cd testimoni-tira
npx hyperframes@0.10.18 check
npx hyperframes@0.10.18 render -o ../output/testimoni-tira-asyura.mp4 -q delivery
```

Fail berikut tidak disimpan dalam git kerana terlalu besar:

- `assets/aroll.mp4`: dijana oleh potongan ffmpeg dalam `tools/assemble.py` daripada `IMG_6041.MOV`.
- `assets/bts.mp4`: klip TikTok BTS yang di-upscale ke 1080x1920.
- `assets/broll/*.mp4`: footage raw dari folder Drive (mandian herba, tungku, buah, salmon, urut), dipotong ke 1080x1920 tanpa audio.

## Kredit

- **Footage:** temubual pelanggan dan klip BTS TikTok milik pelanggan.
- **SFX:** pustaka bundle HyperFrames (Pixabay Content License).
- **Logo:** logo rasmi Asyura Confinement (`Logo asyura.pdf`), ditukar ke PNG lutsinar.
