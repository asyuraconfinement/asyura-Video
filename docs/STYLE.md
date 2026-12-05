# Panduan Gaya — "Founder's Series"

Dibina daripada 4 video dalam folder Drive **Reference**. Gaya utama diambil
daripada Ref 2 dan Ref 1 (paling dekat dengan bahan kita: sesi interview
Puan Edlin Nur + footage behind the scenes). Ref 3 dan Ref 4 dipakai untuk
rentak potongan dan satu momen "punch" sahaja.

Moodboard: [`style/moodboard.jpg`](style/moodboard.jpg) · contact sheet setiap
rujukan dalam [`style/`](style/) · **mockup atas footage kita:**
[`style/mockup.jpg`](style/mockup.jpg) (kad tajuk, kad soalan, subtitle).
Token CSS untuk HyperFrames: [`../style/tokens.css`](../style/tokens.css).

![mockup](style/mockup.jpg)

---

## 1. Apa yang ada dalam rujukan

| # | Akaun | Panjang* | Jenis | Yang kita ambil |
|---|---|---|---|---|
| Ref 1 | @padovalab | ~27 s | 3 model pegang mic jawab satu soalan, diselang b-roll pantai dan ruang | Caption serif campur roman + *italic* pada kata kunci; b-roll warna emas hangat |
| Ref 2 | @aeris.beaute | ~60 s | "A Founder's Series — Chapter 1": interview pengasas dalam butik + b-roll produk | **Gaya utama**: kad tajuk, kad soalan atas latar kabur, subtitle serif kecil, tutup dengan logo |
| Ref 3 | @averactive | ~3 min | Cerita pengasas, interview duduk + b-roll pejabat/gudang/drone | Rentak potongan laju, b-roll ikut ayat |
| Ref 4 | @refinedambition_ | ~20 s | Petikan nasihat, tipografi kinetik besar berwarna | Hanya untuk satu petikan "hook" — jangan guna sepanjang video |

\* tidak termasuk kad penutup TikTok (~4 s).

### Ukuran rentak (diukur dengan ffmpeg)

| | Ref 1 | Ref 2 | Ref 3 | Ref 4 |
|---|---|---|---|---|
| Purata panjang shot | 1.5 s | 2.3 s | 1.9 s | 2.7 s |
| Median shot | 1.6 s | 1.7 s | 1.4 s | 2.1 s |
| Kelantangan (LUFS) | −13.9 | −14.7 | −22.8 | −15.2 |

**Kesimpulan:** potong setiap **1.5–2.5 saat**. Shot interview boleh panjang
sampai ~6–8 s hanya bila jawapan kuat; selain itu selang dengan b-roll.

---

## 2. Spesifikasi teknikal

- **Format:** 1080 × 1920 (9:16), **24 fps** (ikut klip interview — jangan
  tukar ke 30 supaya gerakan tak tersentak), H.264, AAC 48 kHz.
- **Kelantangan akhir:** −14 LUFS integrated, true peak ≤ −1 dBTP.
- **Zon selamat:** jangan letak teks di 15% bawah (ikon TikTok/IG, caption
  platform) dan ~10% kanan (butang like/share). Watermark platform dalam
  rujukan duduk di kanan bawah, ~75–85% tinggi.
- **Panjang sasaran:** 45–75 s untuk satu "chapter" (seperti Ref 2).

---

## 3. Struktur video

Ikut struktur Ref 2:

| Masa | Bahagian | Isi |
|---|---|---|
| 0–3 s | **Hook** | Satu ayat paling kuat daripada interview, terus tanpa intro. Boleh guna gaya kinetik Ref 4 untuk ayat ini sahaja. |
| 3–6 s | **Kad tajuk** | Atas footage subjek: `A Founder's Series` / *`Chapter 1`* / `EDLIN NUR` / *`Founder of …`* |
| 6–10 s | **Pengenalan** | "Hi, nama saya…" — subjek perkenalkan diri. |
| 10–55 s | **Soal jawab** | 2–4 soalan. Setiap soalan dibuka dengan **kad soalan** (≈1.5–2 s), kemudian jawapan dengan b-roll menyelang. |
| akhir 3–4 s | **Penutup** | Close-up produk/jenama → logo di tengah atas latar bersih. |

---

## 4. Tipografi

Dua keluarga sahaja. Kedua-duanya Google Fonts, boleh dipakai dalam HyperFrames.

| Peranan | Font | Gaya | Saiz (1080 px lebar) | Kedudukan |
|---|---|---|---|---|
| Subtitle (ucapan) | **Cormorant Garamond** | Medium 500, roman | 46–52 px | Tengah, ~70% tinggi |
| Kata kunci dalam subtitle | Cormorant Garamond | *Italic* 500 | sama | dalam baris |
| Kad soalan | Cormorant Garamond | *Italic* 500, dalam “ ” | 72–80 px, baris 1.15 | Tengah skrin (~45%) |
| Kad tajuk — siri | Cormorant Garamond | Regular 400 | 64 px | Tengah, ~14% (ruang dinding kosong atas kepala subjek) |
| Kad tajuk — chapter / jawatan | Cormorant Garamond | *Italic* 400 | 44 px | bawah baris atas |
| Kad tajuk — nama | Cormorant Garamond | Semibold 600, HURUF BESAR, jarak huruf 0.08em | 56 px | ~22% |
| Hook kinetik (pilihan) | **Inter Tight** | ExtraBold 800 *italic*, jarak huruf −0.03em | 140–200 px | Tengah |

Peraturan subtitle:
- **Maksimum 1 baris, 3–6 perkataan** setiap paparan. Pecah ikut frasa, bukan
  ikut panjang.
- Warna **putih #FFFFFF**, tiada kotak latar. Bayang berlapis
  `0 1px 3px rgba(0,0,0,.45), 0 2px 18px rgba(0,0,0,.55)`.
- Baju Puan Edlin bercorak dan cerah — subtitle tenggelam tanpa bantuan.
  Guna **scrim** (gradien gelap lembut 45% bawah, kelas `.scrim`) pada shot
  yang sibuk. Ia bukan kotak; hampir tak nampak.
- Muncul/hilang dengan **fade 120 ms**. Tiada animasi lantun, tiada
  penonjolan perkataan demi perkataan (itu gaya Ref 3, bukan kita).
- Satu kata kunci sahaja di-*italic* setiap ayat (contoh Ref 1:
  *idílio*, *something*, *summer*).
- Bahasa ikut percakapan (Melayu/Inggeris bercampur seperti Ref 2 tidak
  mengapa). Huruf besar hanya di awal ayat.

---

## 5. Warna & grade

Palet diambil daripada Ref 2 (butik) dan Ref 1 (b-roll):

| Token | Hex | Guna |
|---|---|---|
| `--cream` | `#F3EDE3` | Latar kad penutup, logo |
| `--sand` | `#C9B79C` | Aksen garis halus |
| `--camel` | `#9C7A55` | Aksen hangat |
| `--olive` | `#8E9A6E` | Aksen sekunder |
| `--ink` | `#1C1A17` | Teks atas latar cerah |
| `--white` | `#FFFFFF` | Semua subtitle & kad atas footage |

Grade footage:
- **Hangat dan lembut**: suhu +5 hingga +8, kontras rendah, hitam diangkat
  sedikit (tiada hitam pekat), saturasi −10%.
- Highlight dijaga — jangan biar tingkap/langit putih terbakar.
- B-roll suasana (pemandangan, ruang) boleh lebih emas/sepia seperti pantai
  Ref 1.
- Rujukan FFmpeg (titik mula, laras ikut footage):
  `eq=contrast=0.92:saturation=0.9:gamma=1.03,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03`

---

## 6. Kamera & b-roll

- **A-roll (interview):** folder *Interview session Puan Edlin Nur* ada
  **satu klip, satu sudut statik** (3 min 37 s, 1080×1920, 24 fps): dua
  wanita atas sofa putih, ruang kayu hangat dengan lampu LED. Sebab hanya
  satu sudut, cipta variasi dengan **punch-in**:
  - *Lebar* — frame asal (100%), untuk pengenalan dan reaksi.
  - *Sederhana* — crop 1.3× ke subjek (pinggang ke atas).
  - *Dekat* — crop 1.6× ke muka/bahu, untuk ayat paling kuat sahaja
    (kualiti mula turun selepas ~1.6×).
  - Tukar saiz pada setiap potongan dalam A-roll supaya lompatan
    (jump cut) nampak disengajakan. Tiada zoom bergerak.
- **B-roll (folder Behind the scenes):** utamakan
  - close-up tangan, produk, tekstur kain/bahan (Ref 2: penyangkut, beg);
  - subjek bergerak dalam ruang (berjalan, susun barang, telefon);
  - shot suasana tanpa orang 1–2 s sebagai "nafas".
- Potong b-roll **pada hujung frasa**, bukan tengah perkataan. Audio
  interview teruskan bawah b-roll (J-cut/L-cut).
- **Kad soalan:** guna shot subjek sendiri, **dikaburkan** (blur ~20 px,
  gelap 25%), teks italic di tengah — seperti Ref 2.
- Pergerakan: tiada zoom digital laju, tiada transisi berkesan (swipe,
  spin). Hanya **potong terus**; fade ke hitam hanya sebelum logo penutup.

---

## 7. Audio

- Suara interview paling depan; bersihkan bunyi latar (`afftdn`) dan
  ratakan (`loudnorm` ke −14 LUFS).
- Muzik latar (jika ada): instrumental lembut — piano/strings/ambient —
  **−20 hingga −24 dB di bawah suara**, naik sedikit pada kad tajuk dan
  penutup. Tiada lirik bila subjek bercakap.

---

## 8. Jangan

- Kotak latar berwarna pada subtitle.
- Lebih daripada dua font.
- Emoji, sticker, atau caption gaya highlight kuning.
- Tipografi kinetik Ref 4 lebih daripada sekali dalam satu video.
- Shot interview tanpa potong lebih 8 s.
