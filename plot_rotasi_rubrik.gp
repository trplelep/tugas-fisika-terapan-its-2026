# ==============================================================================
# Skrip Gnuplot Lengkap (Bahasa Indonesia) — Topik 1C: Pelambatan Flywheel
# Jalankan dari dalam folder 01_dinamika_rotasi_flywheel/:
#     gnuplot plot_rotasi_rubrik.gp
# ==============================================================================
set encoding utf8
set datafile missing "?"

set terminal pngcairo size 1000,650 enhanced font "Arial,12" lw 2
set style line 101 lc rgb "#cccccc" lt 1 lw 1
set grid back ls 101
set border 3 back lw 1.5 lc rgb "#333333"
set tics nomirror out scale 0.75

set style line 1 lc rgb "#1f77b4" lw 2.6 dt 1 pt 7 ps 0.9
set style line 2 lc rgb "#ff7f0e" lw 2.6 dt 2 pt 5 ps 0.9
set style line 3 lc rgb "#d62728" lw 2.8 dt 1 pt 7 ps 1.0
set style line 4 lc rgb "#2ca02c" lw 2.0 dt 1 pt 6 ps 1.1
set style line 5 lc rgb "#9467bd" lw 2.5 dt 4 pt 9 ps 0.9

# 1. Perbandingan Model Hambatan & Validasi 3 Lapis (Eksak arctan, RK4, Simulink ode45)
set output "latex/figures/fig1_rotasi_model.png"
set title "Perbandingan Model dan Validasi 3 Lapis Flywheel (Analitik Eksak, RK4, Simulink)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Sudut, {/Symbol w} (rad/s)" font "Arial,12"
set xrange [0:70]
set yrange [0:108]
set key top right box opaque spacing 1.15 font "Arial,9.5"
plot "data/rotasi_model_perbandingan.dat" u 1:2 w l ls 1 title "Gesek Konstan {/Symbol t}_0 (Analitik)", \
     "" u 1:3 w l ls 2 title "Redaman Linear c{/Symbol w} (Analitik)", \
     "" u 1:6 w l lc rgb "#111111" lw 3.0 dt 1 title "Gabungan Analitik Eksak (arctan)", \
     "" u 1:4 w l ls 3 dt 2 title "Gabungan Python RK4 ({/Symbol D}t = 0.01 s)", \
     "data/rotasi_simulink_ode45.dat" u 1:2 every 2 w p ls 4 pt 6 ps 1.25 title "Validasi MATLAB/Simulink (ode45)"

# 2. Eksperimen Parameter 1: Variasi Momen Inersia I
set output "latex/figures/fig2_rotasi_inersia.png"
set title "Eksperimen Parameter 1: Pengaruh Momen Inersia I (m = 2 kg, R = 0.15 m)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Sudut, {/Symbol w} (rad/s)" font "Arial,12"
set xrange [0:70]
set yrange [0:108]
set key top right box opaque spacing 1.2 font "Arial,10"
plot "data/rotasi_variasi_inersia.dat" u 1:2 w l ls 2 title "Bola Pejal (I = 0.0180 kg{/Symbol \327}m^2, t_{stop} = 24.05 s)", \
     "" u 1:3 w l ls 1 title "Silinder Pejal (I = 0.0225 kg{/Symbol \327}m^2, t_{stop} = 30.07 s)", \
     "" u 1:4 w l ls 3 title "Cincin Tipis (I = 0.0450 kg{/Symbol \327}m^2, t_{stop} = 60.14 s)"

# 3. Eksperimen Parameter 2: Variasi Koefisien Hambatan Aerodinamika k
set output "latex/figures/fig5_rotasi_variasi_k.png"
set title "Eksperimen Parameter 2: Pengaruh Hambatan Udara k (Silinder Pejal, I = 0.0225)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Sudut, {/Symbol w} (rad/s)" font "Arial,12"
set xrange [0:42]
set yrange [0:108]
set key top right box opaque spacing 1.2 font "Arial,10"
plot "data/rotasi_variasi_k.dat" u 1:2 w l ls 1 title "Vakum Parsial k = 0.5x10^{-5} (t_{stop} = 35.62 s, 199.8 rev)", \
     "" u 1:3 w l ls 3 title "Udara Standar k = 1.5x10^{-5} (t_{stop} = 30.07 s, 149.6 rev)", \
     "" u 1:4 w l ls 2 title "Bilah Kasar k = 3.0x10^{-5} (t_{stop} = 25.44 s, 112.2 rev)"

# 3b. Eksperimen Parameter 3: Variasi Kecepatan Sudut Awal omega0
set output "latex/figures/fig6_rotasi_variasi_omega0.png"
set title "Eksperimen Parameter 3: Pengaruh Kecepatan Awal {/Symbol w}_0 (Silinder Pejal, I = 0.0225)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Sudut, {/Symbol w} (rad/s)" font "Arial,12"
set xrange [0:40]
set yrange [0:160]
set key top right box opaque spacing 1.2 font "Arial,10"
plot "data/rotasi_variasi_omega0.dat" u 1:4 w l ls 3 title "{/Symbol w}_0 = 150 rad/s (E_{k0} = 253.1 J, t_{stop} = 33.28 s)", \
     "" u 1:3 w l ls 1 title "{/Symbol w}_0 = 100 rad/s (E_{k0} = 112.5 J, t_{stop} = 30.07 s)", \
     "" u 1:2 w l ls 2 title "{/Symbol w}_0 = 50 rad/s (E_{k0} = 28.1 J, t_{stop} = 23.08 s)"

# 4. Konservasi Energi & Jumlah Putaran
set output "latex/figures/fig3_rotasi_energi.png"
set title "Konservasi Energi (Integral Independen RK4) dan Akumulasi Putaran" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Energi (J)" font "Arial,12"
set y2label "Jumlah Putaran Kumulatif, N (putaran)" font "Arial,12"
set xrange [0:35]
set yrange [0:125]
set y2range [0:170]
set y2tics nomirror
set border 11 back lw 1.5 lc rgb "#333333"
set key center right box opaque spacing 1.2 font "Arial,9.8"
plot "data/rotasi_energi_sudut.dat" u 1:2 axes x1y1 w l ls 1 title "Energi Kinetik Rotasi E_k(t)", \
     "" u 1:3 axes x1y1 w l ls 3 title "Disipasi Integral Independen E_{dis}(t)", \
     "" u 1:4 axes x1y1 w l ls 5 title "Energi Total E_k + E_{dis} = 112.5 J", \
     "" u 1:5 axes x1y2 w l lc rgb "#2ca02c" lw 2.6 dt 2 title "Jumlah Putaran N(t) [sumbu kanan]"

# Reset y2
unset y2label
unset y2tics
set border 3 back lw 1.5 lc rgb "#333333"

# 5. Konvergensi Galat Euler vs RK4
set output "latex/figures/fig4_rotasi_error.png"
set title "Analisis Konvergensi Galat Numerik: Euler vs RK4 (Topik 1C - Flywheel)" font "Arial Bold,13"
set xlabel "Ukuran Langkah Waktu, {/Symbol D}t (s)" font "Arial,12"
set ylabel "Galat Relatif Maksimum (%)" font "Arial,12"
set logscale xy
set format x "10^{%L}"
set format y "10^{%L}"
set xtics 10
set mxtics 10
set autoscale y
set xrange [0.008:2.8]
set key bottom right box opaque spacing 1.2 font "Arial,10"
plot "data/rotasi_error_konvergensi.dat" u 1:2 w lp ls 3 title "Metode Euler - O({/Symbol D}t)", \
     "" u 1:3 w lp ls 1 title "Metode RK4 - O({/Symbol D}t^4)"

# 6. Diagram Skema Fisis Bersumbu (+z / +theta CCW) & Alur Kerja
reset
set encoding utf8
set terminal pngcairo size 1350,520 enhanced font "Arial,13" lw 2
set output "latex/figures/skema_rotasi_id.png"
set multiplot layout 1,2 margins 0.03,0.97,0.06,0.90 spacing 0.06,0.0
unset border
unset tics
unset key
unset title
unset xlabel
unset ylabel
unset grid

set xrange [-2.95:2.45]
set yrange [-2.10:2.20]
set size ratio -1
set label 1 "(a) Skema Benda Bebas dan Sumbu Koordinat Flywheel" at -0.20, 2.04 center font "Arial Bold,13" tc rgb "#111111"
set object 1 circle at 0,0 size 1.30 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.8 back
set object 2 circle at 0,0 size 0.22 fc rgb "#222222" fillstyle solid 1.0 border lc rgb "#111111" lw 1.5 front
set object 3 circle at 0,0 size 0.06 fc rgb "#ffffff" fillstyle solid 1.0 front

# Sumbu +x, +y, +z (keluar bidang) dan vektor R
set arrow 1 from 0,0 to 1.75,0 head filled size 0.13,20 lc rgb "#555555" lw 1.6 dt 2 front
set arrow 2 from 0,0 to 0,1.72 head filled size 0.13,20 lc rgb "#555555" lw 1.6 dt 2 front
set arrow 3 from 0,0 to -0.92,-0.92 head filled size 0.14,22 lc rgb "#111111" lw 2.2 front
set label 2 "+x" at 1.82, 0.0 left font "Arial Bold,11" tc rgb "#555555"
set label 3 "+y" at 0.0, 1.82 center font "Arial Bold,11" tc rgb "#555555"
set label 4 "Sumbu +z (CCW +)" at 0.62, -0.45 center font "Arial,10" tc rgb "#333333"
set label 5 "R = 0.15 m" at -0.55, -0.95 left font "Arial Bold,11" tc rgb "#111111"

# Busur +omega (CCW) dan torsi hambat (CW)
set arrow 4 from 0.58, 1.44 to 0.47, 1.49 head filled size 0.16,22 lc rgb "#1f5a99" lw 3.0 front
set arrow 5 from -1.48, 0.45 to -1.53, 0.30 head filled size 0.16,22 lc rgb "#c0392b" lw 3.0 front
set label 6 "+{/Symbol q}, +{/Symbol w}(t)" at 1.42, 1.15 left font "Arial Bold,13" tc rgb "#1f5a99"
set label 7 "{/Symbol t}_{hambat} =" at -1.56, 1.15 right font "Arial Bold,12" tc rgb "#c0392b"
set label 8 "{/Symbol t}_0 + c{/Symbol w} + k{/Symbol w}^2" at -1.56, 0.82 right font "Arial Bold,12" tc rgb "#c0392b"
set label 9 "m = 2.0 kg, {/Symbol w}_0 = 100 rad/s (Bola / Silinder / Cincin)" at -0.20, -1.84 center font "Arial,11" tc rgb "#444444"

plot "data/_skema_flywheel_arcs.dat" index 0 u 1:2 w l lc rgb "#1f5a99" lw 3.0, \
     "data/_skema_flywheel_arcs.dat" index 1 u 1:2 w l lc rgb "#c0392b" lw 3.0

unset object
unset arrow
unset label

set xrange [-2.4:2.4]
set yrange [-2.10:2.20]
set size noratio
set label 1 "(b) Alur Kerja Komputasi dan Verifikasi" at 0, 2.04 center font "Arial Bold,13" tc rgb "#111111"
set object 1 rect from -2.08, 1.06 to 2.08, 1.70 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 2 rect from -2.08, 0.12 to 2.08, 0.76 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 3 rect from -2.08,-0.82 to 2.08,-0.18 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 4 rect from -2.08,-1.76 to 2.08,-1.12 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set arrow 1 from 0, 1.06 to 0, 0.76 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set arrow 2 from 0, 0.12 to 0,-0.18 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set arrow 3 from 0,-0.82 to 0,-1.12 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set label 2 "1. Model Fisika, Sumbu +z, Satuan SI\ndan Solusi Analitik Eksak (arctan)" at 0, 1.38 center font "Arial,11" tc rgb "#111111"
set label 3 "2. Python 3 CLI (Euler dan RK4)\nEksperimen 3 Parameter (I, k, {/Symbol w}_0)" at 0, 0.44 center font "Arial,11" tc rgb "#111111"
set label 4 "3. Validasi Simulink (ode45), Konvergensi\ndan Grafik Ilmiah Gnuplot" at 0,-0.50 center font "Arial,11" tc rgb "#111111"
set label 5 "4. Rantai Instrumentasi Encoder\ndan Rekomendasi Teknis Terukur" at 0,-1.44 center font "Arial,11" tc rgb "#111111"
plot NaN notitle
unset multiplot

# 7. Diagram Blok Rantai Pengukuran Instrumentasi (Kriteria F)
unset object
unset arrow
unset label
set terminal pngcairo size 1400,360 enhanced font "Arial,12" lw 2
set output "latex/figures/rantai_ukur_rotasi_id.png"
set xrange [0:15.2]
set yrange [0:4.0]
unset border
unset tics
unset key

set label 1 "Rantai Pengukuran Instrumentasi Kecepatan Sudut dan Estimasi Torsi Gesek Flywheel" at 7.6, 3.62 center font "Arial Bold,14" tc rgb "#184E77"

set object 1 rect from 0.25, 1.15 to 2.85, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 2 rect from 3.35, 1.15 to 6.15, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 3 rect from 6.65, 1.15 to 9.35, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 4 rect from 9.85, 1.15 to 12.25, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 5 rect from 12.75, 1.15 to 14.95, 2.90 fc rgb "#dff0e5" fs solid 1.0 border lc rgb "#1e7e34" lw 2.0

set arrow 1 from 2.85, 2.02 to 3.35, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 2 from 6.15, 2.02 to 6.65, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 3 from 9.35, 2.02 to 9.85, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 4 from 12.25, 2.02 to 12.75, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front

set label 2 "1. Besaran Fisis\nPoros Flywheel\n{/Symbol w}(t) [rad/s]" at 1.55, 2.02 center font "Arial,11" tc rgb "#111111"
set label 3 "2. Sensor Optik\nRotary Encoder\n1024 PPR [pulsa/s]" at 4.75, 2.02 center font "Arial,11" tc rgb "#111111"
set label 4 "3. Pengondisi Sinyal\nSchmitt Trigger +\nTimer 1 MHz [{/Symbol D}T, s]" at 8.00, 2.02 center font "Arial,11" tc rgb "#111111"
set label 5 "4. Akuisisi MCU\nSTM32 / Arduino\nfs = 100 Hz [bit]" at 11.05, 2.02 center font "Arial,11" tc rgb "#111111"
set label 6 "5. Estimasi Model\nFit {/Symbol t}_0, c, k\n[N{/Symbol \327}m, rad/s]" at 13.85, 2.02 center font "Arial,11" tc rgb "#111111"

set label 7 "Resolusi sudut: 0.35 deg (4096 kuadratur) | Batas bias: kuantisasi pulsa saat {/Symbol w} < 1 rad/s dan torsi gesek bantalan encoder (0.002 N{/Symbol \327}m)" at 7.6, 0.52 center font "Arial,10.5" tc rgb "#444444"
plot NaN notitle
unset output
print "[OK] Semua 8 gambar Gnuplot Topik 1C (Flywheel) selesai dirender."
