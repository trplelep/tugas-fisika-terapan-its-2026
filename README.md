# Laporan Proyek Fisika Terapan — Topik 1C: Pelambatan Roda Gila (*Flywheel*)

**Kelompok:**
1. Mukhamad Miftahur Rizqi Kurniawan (NRP: `2042261003`)
2. Achmad Farel (NRP: `2042261136`)

**Institusi:** Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember (ITS)  
**Dosen Pengampu:** Bapak Ahmad Radhy  

---

## 1. Struktur Berkas Paket Kumpul (Kriteria C & G)
```text
01_dinamika_rotasi_flywheel/
├── README.md                                  # Panduan keterulangan hasil (file ini)
├── simulasi_rotasi_flywheel.py                # Program Python 3 CLI (Euler, RK4, arctan eksak, 3 parameter)
├── buat_simulink_rotasi.m                     # Skrip MATLAB pembangkit model Simulink & data ode45
├── model_rotasi_flywheel.slx                  # Model diagram blok MATLAB/Simulink (ode45)
├── plot_rotasi_rubrik.gp                      # Skrip Gnuplot 6.0 (render 8 grafik & diagram Bahasa Indonesia)
├── data/                                      # Dihasilkan otomatis saat program dijalankan
│   ├── rotasi_model_perbandingan.dat          # Perbandingan Coulomb, Linear, Eksak arctan, RK4, Euler
│   ├── rotasi_simulink_ode45.dat              # Keluaran validasi silang MATLAB/Simulink (ode45)
│   ├── rotasi_variasi_inersia.dat             # Eksperimen Parameter 1: Variasi Momen Inersia I (3 nilai)
│   ├── rotasi_variasi_k.dat                   # Eksperimen Parameter 2: Variasi Hambatan Udara k (3 nilai)
│   ├── rotasi_variasi_omega0.dat              # Eksperimen Parameter 3: Variasi Kecepatan Awal omega0 (3 nilai)
│   ├── rotasi_energi_sudut.dat                # Energi kinetik, disipasi integral independen RK4, dan putaran
│   ├── rotasi_error_konvergensi.dat           # Uji konvergensi galat Euler O(dt) vs RK4 O(dt^4)
│   └── ringkasan_rotasi.json                  # Ringkasan metrik kuantitatif & uji konsistensi fisis
├── latex/                                     # Sumber Laporan Overleaf LaTeX + 9 gambar (.png)
├── presentasi_latex/                          # Sumber Presentasi LaTeX Beamer (16:9) + 8 gambar (.png)
├── laporan_1_dinamika_rotasi_overleaf.zip     # Paket Laporan siap unggah langsung ke Overleaf
├── presentasi_1_dinamika_rotasi_overleaf.zip  # Paket Presentasi Beamer siap unggah ke Overleaf
├── Laporan_1_Dinamika_Rotasi_Flywheel.docx    # Laporan resmi Microsoft Word (Rubrik A-H gabungan)
├── Laporan_1_Dinamika_Rotasi_Flywheel.pdf     # Laporan PDF terverifikasi visual siap kumpul
├── Presentasi_1_Dinamika_Rotasi_Flywheel.pptx # Slide Presentasi 16:9 PowerPoint (12 slide)
└── Presentasi_1_Dinamika_Rotasi_Flywheel.pdf  # Slide Presentasi PDF siap tampil & kumpul
```

## 2. Prasyarat
* **Python 3.8+** (hanya menggunakan pustaka standar: `argparse`, `json`, `math`, `os` — tanpa `pip install`).
* **Gnuplot 5.4 / 6.0+** (untuk merender ulang grafik `.png`).
* **MATLAB/Simulink** (opsional, untuk membuka/menjalankan ulang `buat_simulink_rotasi.m` dan `model_rotasi_flywheel.slx`).

## 3. Cara Menjalankan dari Awal (Reproduksibilitas)
Jalankan dari dalam folder `01_dinamika_rotasi_flywheel`:

```bash
python simulasi_rotasi_flywheel.py
gnuplot plot_rotasi_rubrik.gp
```

Untuk meregenerasi validasi MATLAB/Simulink (`ode45`) dan diagram blok:
```bash
matlab -batch "buat_simulink_rotasi"
```

## 4. Cara Mengubah Parameter (Demo Kriteria C & H)
Seluruh parameter fisis dan numerik dapat diubah langsung melalui argumen baris perintah tanpa menyunting rumus:

```bash
# Contoh 1: Mengubah kecepatan sudut awal menjadi 150 rad/s dan massa 3.0 kg
python simulasi_rotasi_flywheel.py --omega0 150 --massa 3.0

# Contoh 2: Menguji kondisi vakum parsial (hambatan udara k diperkecil 10x)
python simulasi_rotasi_flywheel.py --k 1.5e-6 --tmax 120

# Contoh 3: Melihat seluruh daftar argumen parameter
python simulasi_rotasi_flywheel.py --help
```

## 5. Verifikasi Keluaran Otomatis (Kriteria D)
Setiap kali dijalankan, skrip otomatis mengeksekusi dan melaporkan:
1. Perbandingan solusi numerik terhadap **solusi analitik eksak penuh (`arctan`, $t_{\text{stop,eksak}} = 30{,}067540\text{ s}$)** serta dua solusi batas (Coulomb murni dan redaman linear murni).
2. **Uji konvergensi** orde-1 Euler vs orde-4 RK4 pada 8 variasi langkah waktu (`dt = 2.0` hingga `0.01 s`; 7 baris utama diringkas pada Tabel 3.1 laporan).
3. **Uji konsistensi fisis**: kekekalan energi melalui integrasi independen daya disipasi (`deviasi 5,58×10⁻¹² J`), rasio penskalaan `t_stop / I` (`2,000000` & `0,800000`), serta batas non-negativitas kecepatan sudut (`omega >= 0`).
4. **Validasi silang MATLAB/Simulink (`ode45`)** melalui `buat_simulink_rotasi.m` (`model_rotasi_flywheel.slx`, galat maks `2,80×10⁻¹¹%`).
