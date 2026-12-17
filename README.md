# Petualangan Ular Pintar: Jelajah Kosakata SD

Game edukasi berbasis Python & Pygame untuk membantu anak Sekolah Dasar (SD) belajar membaca, merangkai suku kata, dan menyusun kalimat bahasa Indonesia dengan cara yang seru dan interaktif.

## Fitur Utama

- **4 Level Edukatif (20 Soal)**:
  - **Level 1 — Suku Kata Dasar**: Merangkai 2 suku kata terbuka (`BATU`, `BOLA`, `MEJA`, `BUKU`, `SAPI`).
  - **Level 2 — Suku Kata Tertutup**: Merangkai suku kata berakhiran konsonan (`SALAK`, `GAJAH`, `BEBEK`, `KAPAL`, `RUMAH`).
  - **Level 3 — Kata 3 Suku Kata**: Merangkai kosakata lebih panjang (`SEPEDA`, `KELAPA`, `PERAHU`, `BENDERA`, `SEKOLAH`).
  - **Level 4 — Menyusun Kalimat**: Merangkai kata menjadi kalimat utuh (`IBU MEMASAK NASI`, `BUDI MEMBACA BUKU`, `KUCING MAKAN IKAN`, `ADIK MINUM SUSU`, `AYAH MENANAM BUNGA`).
- **Petunjuk Arti & Slot Visual**: Setiap soal menampilkan petunjuk makna kata dan kotak progres susunan suku kata.
- **2 Mode Gerak Ramah Anak**:
  - **Santai (Per Langkah)**: Ular maju saat tombol ditekan/ditahan — cocok untuk anak kelas 1–2 SD.
  - **Klasik (Jalan Otomatis)**: Ular bergerak otomatis dengan kecepatan ramah anak.
- **Sistem Bintang & Simpan Progres**: Bintang (1–3) dan skor terbaik per soal tersimpan otomatis secara lokal di `progress_snake.json`.
- **Visual & Audio Ceria**: Efek partikel, teks melayang, tombol bantuan (`Hint`), tombol jeda (`Pause`), serta SFX sintetis tanpa aset eksternal (plus tombol `Mute`).

## Kontrol Permainan

| Tombol | Fungsi |
| :--- | :--- |
| `Panah` / `W A S D` | Menggerakkan ular |
| `H` | Mengaktifkan bantuan (menyorot jawaban benar dengan kilau emas) |
| `P` | Jeda / lanjutkan permainan |
| `M` | Matikan / nyalakan suara (Mute) |
| `ENTER` | Lanjut ke soal berikutnya (saat menang) |
| `SPASI` | Main lagi |
| `ESC` | Kembali ke menu sebelumnya |
| `1` – `5` | Pilih cepat level atau soal |

## Cara Menjalankan

1. Pastikan **Python 3.10+** sudah terpasang.
2. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan game:
   ```bash
   python snake_edukasi.py
   ```
   *(Di Windows jika menggunakan Python 3.13: `py -3.13 snake_edukasi.py`)*

## Struktur Proyek

```text
ular-pintar-kosakata-sd/
├── snake_edukasi.py   # Kode utama game
├── requirements.txt   # Daftar dependensi (pygame)
├── .gitignore         # File/folder yang dikecualikan dari Git
└── README.md          # Dokumentasi proyek
```
