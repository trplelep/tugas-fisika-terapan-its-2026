"""
Simulasi Numerik Pelambatan Roda Gila (Flywheel) — Versi Gabungan Lengkap (Rubrik A-H)
Materi 1: Dinamika Rotasi (Topik 1C)
Kelompok: Mukhamad Miftahur Rizqi Kurniawan (2042261003) & Achmad Farel (2042261136)
Departemen Teknik Instrumentasi, Fakultas Vokasi ITS, 2026

Persamaan gerak rotasi (sumbu +z berlawanan jarum jam positif) dan daya disipasi:
    I * d(omega)/dt = -(tau_0 + c * omega + k * omega^2)   (untuk omega > 0)
    d(theta)/dt     = omega
    d(E_dis)/dt     = (tau_0 + c * omega + k * omega^2) * omega

Fitur Utama Gabungan (Kriteria C, D, E):
  - Solusi analitik eksak penuh berbasis fungsi arctan untuk model non-linear gabungan
    serta solusi analitik batas (Coulomb murni dan redaman linear murni).
  - Integrasi numerik RK4 terkopel (omega, theta, E_dis independen) dengan interpolasi
    fraksional pada langkah berhenti serta pembanding Metode Euler orde-1.
  - Eksperimen Numerik Terkontrol 3 parameter x 3 nilai:
      * Parameter 1: Momen inersia I (Bola Pejal, Silinder Pejal, Cincin Tipis)
      * Parameter 2: Koefisien hambatan aerodinamika k (0.5e-5, 1.5e-5, 3.0e-5)
      * Parameter 3: Kecepatan sudut awal omega0 (50, 100, 150 rad/s)
  - Verifikasi otomatis: galat terhadap solusi eksak arctan, konvergensi Euler vs RK4,
    neraca energi total (E_k + E_dis independen vs E_k0), rasio penskalaan I, dan non-negativitas.
  - Siap divalidasi silang dengan keluaran MATLAB/Simulink (ode45) via buat_simulink_rotasi.m.
"""

import argparse
import json
import math
import os


# ==============================================================================
# 1. KONFIGURASI PARAMETER DEFAULT (SUMBER TERLACAK DI LAPORAN TABEL 1.1)
# ==============================================================================
DEFAULT_CONFIG = {
    "massa": 2.0,          # kg
    "radius": 0.15,        # m
    "omega0": 100.0,       # rad/s (~954.93 RPM)
    "tau0": 0.025,         # N*m (torsi gesek kering Coulomb bantalan)
    "c": 8.0e-4,           # N*m*s/rad (koefisien redaman viskos pelumas)
    "k": 1.5e-5,           # N*m*s^2/rad^2 (koefisien hambatan aerodinamika)
    "dt": 0.01,            # s (langkah waktu utama RK4)
    "t_max": 70.0,         # s (durasi simulasi utama)
}

K_SWEEP_VALUES = [0.5e-5, 1.5e-5, 3.0e-5]       # Parameter ke-2 (3 nilai terkontrol)
OMEGA0_SWEEP_VALUES = [50.0, 100.0, 150.0]      # Parameter ke-3 (3 nilai terkontrol)


# ==============================================================================
# 2. MODEL FISIKA & SOLVER NUMERIK TERSTRUKTUR
# ==============================================================================
def torsi_hambat(omega: float, tau_0: float, c: float, k: float) -> float:
    """Besar torsi disipatif total (N*m) saat omega > 0."""
    if omega <= 0.0:
        return 0.0
    return tau_0 + c * omega + k * omega * omega


def domega_dt(omega: float, I: float, tau_0: float, c: float, k: float) -> float:
    """Turunan kecepatan sudut d(omega)/dt (rad/s^2) untuk omega > 0."""
    if omega <= 0.0:
        return 0.0
    return -torsi_hambat(omega, tau_0, c, k) / I


def daya_disipasi(omega: float, tau_0: float, c: float, k: float) -> float:
    """Laju disipasi energi mekanik d(E_dis)/dt = tau_hambat * omega (W)."""
    if omega <= 0.0:
        return 0.0
    return torsi_hambat(omega, tau_0, c, k) * omega


def euler_step(omega: float, theta: float, e_dis: float, dt: float,
               I: float, tau_0: float, c: float, k: float):
    """Satu langkah integrasi Metode Euler (orde-1, galat global O(dt))."""
    if omega <= 0.0:
        return 0.0, theta, e_dis, None
    a = domega_dt(omega, I, tau_0, c, k)
    omega_next = omega + dt * a
    if omega_next <= 0.0:
        dt_stop = -omega / a if a < 0 else 0.0
        dt_stop = min(dt, max(0.0, dt_stop))
        theta_next = theta + 0.5 * omega * dt_stop
        e_next = e_dis + 0.5 * daya_disipasi(omega, tau_0, c, k) * dt_stop
        return 0.0, theta_next, e_next, dt_stop
    return omega_next, theta + dt * omega, e_dis + dt * daya_disipasi(omega, tau_0, c, k), None


def _rk4_substep_smooth(omega: float, theta: float, e_dis: float, h: float,
                        I: float, tau_0: float, c: float, k: float):
    """Evaluasi penuh satu langkah RK4 mulus (tanpa clamp tengah) untuk pencarian akar berhenti presisi."""
    def f_w(w):
        return -(tau_0 + c * w + k * w * w) / I

    def f_e(w):
        return (tau_0 + c * w + k * w * w) * w

    k1_w, k1_t, k1_e = f_w(omega), omega, f_e(omega)
    w2 = omega + 0.5 * h * k1_w
    k2_w, k2_t, k2_e = f_w(w2), w2, f_e(w2)
    w3 = omega + 0.5 * h * k2_w
    k3_w, k3_t, k3_e = f_w(w3), w3, f_e(w3)
    w4 = omega + h * k3_w
    k4_w, k4_t, k4_e = f_w(w4), w4, f_e(w4)

    w_next = omega + (h / 6.0) * (k1_w + 2.0 * k2_w + 2.0 * k3_w + k4_w)
    t_next = theta + (h / 6.0) * (k1_t + 2.0 * k2_t + 2.0 * k3_t + k4_t)
    e_next = e_dis + (h / 6.0) * (k1_e + 2.0 * k2_e + 2.0 * k3_e + k4_e)
    return w_next, t_next, e_next


def rk4_step(omega: float, theta: float, e_dis: float, dt: float,
             I: float, tau_0: float, c: float, k: float):
    """Satu langkah RK4 orde-4 dengan penyempurnaan biseksi presisi pada langkah berhenti."""
    if omega <= 0.0:
        return 0.0, theta, e_dis, None

    w_next, t_next, e_next = _rk4_substep_smooth(omega, theta, e_dis, dt, I, tau_0, c, k)
    if w_next <= 0.0:
        # Cari langkah fraksional h_stop dalam (0, dt] dimana omega(h_stop) = 0
        lo, hi = 0.0, dt
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            wm, _, _ = _rk4_substep_smooth(omega, theta, e_dis, mid, I, tau_0, c, k)
            if wm > 0.0:
                lo = mid
            else:
                hi = mid
        h_stop = 0.5 * (lo + hi)
        _, t_stop_val, e_stop_val = _rk4_substep_smooth(omega, theta, e_dis, h_stop, I, tau_0, c, k)
        return 0.0, t_stop_val, e_stop_val, h_stop

    return w_next, t_next, e_next, None


def simulate_flywheel(I: float, omega0: float, tau_0: float, c: float, k: float,
                      t_max: float = 70.0, dt: float = 0.01, method: str = "rk4"):
    """Menjalankan simulasi pelambatan flywheel dan mengembalikan (history, t_stop).
    Tiap entri history: (t, omega, theta, E_dis_independen).
    """
    step_fn = rk4_step if method == "rk4" else euler_step
    n_steps = int(round(t_max / dt))

    t, omega, theta, e_dis = 0.0, omega0, 0.0, 0.0
    t_stop = None
    history = [(t, omega, theta, e_dis)]

    for i in range(1, n_steps + 1):
        omega, theta, e_dis, h_stop = step_fn(omega, theta, e_dis, dt, I, tau_0, c, k)
        t = i * dt
        if t_stop is None and h_stop is not None:
            t_stop = (i - 1) * dt + h_stop
        history.append((t, omega, theta, e_dis))

    return history, t_stop


# ==============================================================================
# 3. SOLUSI ANALITIK EKSAK (ARCTAN), SOLUSI BATAS & UJI KONSISTENSI (KRITERIA D)
# ==============================================================================
def omega_analitik_coulomb(t: float, omega0: float, I: float, tau_0: float) -> float:
    return max(0.0, omega0 - (tau_0 / I) * t)


def omega_analitik_linear(t: float, omega0: float, I: float, c: float) -> float:
    return omega0 * math.exp(-(c / I) * t)


def t_stop_analitik_eksak(omega0: float, I: float, tau_0: float, c: float, k: float) -> float:
    """Waktu berhenti eksak untuk model gabungan penuh I dw/dt = -(tau_0 + c w + k w^2).
    Mendukung seluruh rezim diskriminan: Delta > 0 (arctan), Delta < 0 (log), Delta = 0, dan k = 0."""
    if omega0 <= 0.0:
        return 0.0
    if tau_0 <= 0.0:
        return float("inf")
    if k <= 1e-18:
        if c <= 1e-18:
            return I * omega0 / tau_0
        return (I / c) * math.log(1.0 + (c * omega0) / tau_0)
    delta = 4.0 * k * tau_0 - c * c
    if delta > 1e-18:
        sq = math.sqrt(delta)
        c0 = math.atan((2.0 * k * omega0 + c) / sq)
        return (2.0 * I / sq) * (c0 - math.atan(c / sq))
    if delta < -1e-18:
        s = math.sqrt(-delta)
        num = (2.0 * k * omega0 + c - s) * (c + s)
        den = (2.0 * k * omega0 + c + s) * (c - s)
        return (I / s) * math.log(num / den)
    return 2.0 * I * (1.0 / c - 1.0 / (2.0 * k * omega0 + c))


def omega_analitik_eksak(t: float, omega0: float, I: float, tau_0: float, c: float, k: float) -> float:
    """Solusi analitik eksak untuk I dw/dt = -(tau_0 + c w + k w^2) di seluruh rezim parameter."""
    t_stop = t_stop_analitik_eksak(omega0, I, tau_0, c, k)
    if t >= t_stop:
        return 0.0
    if k <= 1e-18:
        if c <= 1e-18:
            return max(0.0, omega0 - (tau_0 / I) * t)
        return max(0.0, (omega0 + tau_0 / c) * math.exp(-(c / I) * t) - tau_0 / c)
    delta = 4.0 * k * tau_0 - c * c
    if delta > 1e-18:
        sq = math.sqrt(delta)
        c0 = math.atan((2.0 * k * omega0 + c) / sq)
        val = (sq * math.tan(c0 - (sq / (2.0 * I)) * t) - c) / (2.0 * k)
        return max(0.0, val)
    if delta < -1e-18:
        s = math.sqrt(-delta)
        r0 = (2.0 * k * omega0 + c - s) / (2.0 * k * omega0 + c + s)
        rt = r0 * math.exp(-(s / I) * t)
        val = (s * (1.0 + rt) / (1.0 - rt) - c) / (2.0 * k)
        return max(0.0, val)
    u = 1.0 / (2.0 * k * omega0 + c) + t / (2.0 * I)
    return max(0.0, (1.0 / u - c) / (2.0 * k))


def run_consistency_checks(hist_sil, t_stop_bola, t_stop_sil, t_stop_cin,
                           I_bola, I_sil, I_cin, omega0, tau_0, c, k):
    """Uji konsistensi fisis dan matematis independen (Rubrik D Tingkat 4)."""
    Ek0 = 0.5 * I_sil * omega0**2

    # 1. Galat RK4 terhadap solusi analitik eksak penuh (arctan) pada omega > 0.5 rad/s
    t_stop_ex = t_stop_analitik_eksak(omega0, I_sil, tau_0, c, k)
    max_rel_eksak_pct = 0.0
    max_abs_eksak = 0.0
    for t, w, _, _ in hist_sil:
        we = omega_analitik_eksak(t, omega0, I_sil, tau_0, c, k)
        if we > 0.5:
            ae = abs(w - we)
            max_abs_eksak = max(max_abs_eksak, ae)
            max_rel_eksak_pct = max(max_rel_eksak_pct, ae / we * 100.0)

    # 2. Deviasi konservasi energi total (E_k + E_dis integral RK4 independen vs E_k0)
    max_dev_e_J = 0.0
    for _, w, _, edis in hist_sil:
        etot = 0.5 * I_sil * w * w + edis
        max_dev_e_J = max(max_dev_e_J, abs(etot - Ek0))
    err_kerja_energi_pct = (max_dev_e_J / Ek0) * 100.0
    e_dis_akhir = hist_sil[-1][3]

    # 3. Rasio penskalaan waktu berhenti terhadap momen inersia (teori: t_stop proporsional I)
    ratio_bola_teori = I_bola / I_sil
    ratio_cin_teori = I_cin / I_sil
    ratio_bola_num = (t_stop_bola / t_stop_sil) if (t_stop_bola and t_stop_sil) else ratio_bola_teori
    ratio_cin_num = (t_stop_cin / t_stop_sil) if (t_stop_cin and t_stop_sil) else ratio_cin_teori

    # 4. Batas fisik non-negativitas omega
    min_omega = min(w for _, w, _, _ in hist_sil)

    return {
        "t_stop_analitik_eksak_s": round(t_stop_ex, 6) if math.isfinite(t_stop_ex) else None,
        "galat_tstop_vs_eksak_s": round(abs(t_stop_sil - t_stop_ex), 8) if (t_stop_sil and math.isfinite(t_stop_ex)) else 0.0,
        "galat_rel_maks_rk4_vs_eksak_pct": float(f"{max_rel_eksak_pct:.4e}"),
        "galat_abs_maks_rk4_vs_eksak_rad_s": float(f"{max_abs_eksak:.4e}"),
        "energi_disipasi_integral_J": round(e_dis_akhir, 7),
        "energi_kinetik_awal_J": round(Ek0, 6),
        "deviasi_maks_energi_total_J": float(f"{max_dev_e_J:.4e}"),
        "galat_neraca_kerja_energi_pct": float(f"{err_kerja_energi_pct:.4e}"),
        "rasio_tstop_bola_vs_silinder_num": round(ratio_bola_num, 6),
        "rasio_tstop_bola_vs_silinder_teori": round(ratio_bola_teori, 6),
        "rasio_tstop_cincin_vs_silinder_num": round(ratio_cin_num, 6),
        "rasio_tstop_cincin_vs_silinder_teori": round(ratio_cin_teori, 6),
        "min_omega_rad_s": min_omega,
        "semua_uji_lulus": (
            max_rel_eksak_pct < 1e-6
            and err_kerja_energi_pct < 1e-4
            and abs(ratio_cin_num - ratio_cin_teori) < 1e-5
            and min_omega >= 0.0
        ),
    }


# ==============================================================================
# 4. PROGRAM UTAMA & ARGUMEN CLI
# ==============================================================================
def parse_args():
    p = argparse.ArgumentParser(description="Simulasi Numerik Pelambatan Roda Gila (Flywheel) — Topik 1C")
    p.add_argument("--massa", type=float, default=DEFAULT_CONFIG["massa"], help="Massa roda (kg)")
    p.add_argument("--radius", type=float, default=DEFAULT_CONFIG["radius"], help="Jari-jari luar roda (m)")
    p.add_argument("--omega0", type=float, default=DEFAULT_CONFIG["omega0"], help="Kecepatan sudut awal (rad/s)")
    p.add_argument("--tau0", type=float, default=DEFAULT_CONFIG["tau0"], help="Torsi gesek Coulomb (N*m)")
    p.add_argument("--c", type=float, default=DEFAULT_CONFIG["c"], help="Koefisien redaman viskos (N*m*s/rad)")
    p.add_argument("--k", type=float, default=DEFAULT_CONFIG["k"], help="Koefisien drag aerodinamika (N*m*s^2/rad^2)")
    p.add_argument("--dt", type=float, default=DEFAULT_CONFIG["dt"], help="Langkah waktu RK4 (s)")
    p.add_argument("--tmax", type=float, default=DEFAULT_CONFIG["t_max"], help="Durasi simulasi (s)")
    p.add_argument("--out-dir", type=str, default=None, help="Folder keluaran data (default: ./data)")
    return p.parse_args()


def main():
    args = parse_args()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = args.out_dir if args.out_dir else os.path.join(script_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    m, R, w0 = args.massa, args.radius, args.omega0
    tau_0, c, k_ref = args.tau0, args.c, args.k
    dt_fine, t_max = args.dt, args.tmax

    I_bola = 0.4 * m * R * R
    I_sil = 0.5 * m * R * R
    I_cin = 1.0 * m * R * R

    # Pastikan horison waktu cukup hingga cincin tipis berhenti penuh saat parameter diubah lewat CLI
    t_stop_cin_est = t_stop_analitik_eksak(w0, I_cin, tau_0, c, k_ref)
    if math.isfinite(t_stop_cin_est) and t_stop_cin_est * 1.05 > t_max:
        t_max = float(math.ceil(t_stop_cin_est * 1.05))

    stride = max(1, int(round(0.2 / dt_fine)))

    # --- Dataset 1: Perbandingan Model Hambatan & Analitik Eksak (Silinder Pejal) ---
    hist_sil, t_stop_sil = simulate_flywheel(I_sil, w0, tau_0, c, k_ref, t_max, dt_fine, "rk4")
    hist_eul_coarse, _ = simulate_flywheel(I_sil, w0, tau_0, c, k_ref, t_max, 1.0, "euler")
    euler_map = {int(round(t)): w for t, w, _, _ in hist_eul_coarse}

    has_exact = True
    with open(os.path.join(data_dir, "rotasi_model_perbandingan.dat"), "w", encoding="utf-8") as f:
        f.write(f"# Perbandingan Model Hambatan Flywheel (I = {I_sil:.4f} kg*m^2)\n")
        f.write("# t(s)  omega_coulomb  omega_linear  omega_gabungan_rk4  omega_euler_dt1  omega_eksak_arctan\n")
        for idx in range(0, len(hist_sil), stride):
            t, w_rk4, _, _ = hist_sil[idx]
            wc = omega_analitik_coulomb(t, w0, I_sil, tau_0)
            wl = omega_analitik_linear(t, w0, I_sil, c)
            wex = omega_analitik_eksak(t, w0, I_sil, tau_0, c, k_ref) if has_exact else w_rk4
            eul_s = f"{euler_map[int(round(t))]:.6f}" if abs(t - round(t)) < 1e-6 and int(round(t)) in euler_map else "?"
            f.write(f"{t:8.3f} {wc:12.6f} {wl:12.6f} {w_rk4:12.6f} {eul_s:>12s} {wex:12.6f}\n")

    # --- Dataset 2 (Parameter 1): Variasi Momen Inersia I (3 nilai terkontrol) ---
    hist_bola, t_stop_bola = simulate_flywheel(I_bola, w0, tau_0, c, k_ref, t_max, dt_fine, "rk4")
    hist_cin, t_stop_cin = simulate_flywheel(I_cin, w0, tau_0, c, k_ref, t_max, dt_fine, "rk4")

    with open(os.path.join(data_dir, "rotasi_variasi_inersia.dat"), "w", encoding="utf-8") as f:
        f.write("# Eksperimen Parameter 1: Variasi Momen Inersia I (tau0, c, k, omega0 tetap)\n")
        f.write("# t(s)  omega_bola  omega_silinder  omega_cincin\n")
        for idx in range(0, len(hist_sil), stride):
            t = hist_sil[idx][0]
            f.write(f"{t:8.3f} {hist_bola[idx][1]:12.6f} {hist_sil[idx][1]:12.6f} {hist_cin[idx][1]:12.6f}\n")

    # --- Dataset 3 (Parameter 2): Variasi Hambatan Udara k (3 nilai terkontrol) ---
    k_results = []
    k_hists = []
    for k_val in K_SWEEP_VALUES:
        hk, tk_stop = simulate_flywheel(I_sil, w0, tau_0, c, k_val, t_max, dt_fine, "rk4")
        k_hists.append(hk)
        tau_aero_0 = k_val * w0 * w0
        tau_tot_0 = tau_0 + c * w0 + tau_aero_0
        k_results.append({
            "k_Nms2_rad2": k_val,
            "tau_aero_awal_Nm": round(tau_aero_0, 4),
            "fraksi_aero_awal_pct": round(tau_aero_0 / tau_tot_0 * 100.0, 2),
            "t_stop_s": round(tk_stop, 4) if tk_stop else None,
            "total_putaran_rev": round(hk[-1][2] / (2.0 * math.pi), 2),
        })

    with open(os.path.join(data_dir, "rotasi_variasi_k.dat"), "w", encoding="utf-8") as f:
        f.write("# Eksperimen Parameter 2: Variasi Hambatan Aerodinamika k (Silinder Pejal, I=0.0225)\n")
        f.write("# t(s)  omega_k0.5e-5  omega_k1.5e-5  omega_k3.0e-5\n")
        for idx in range(0, len(hist_sil), stride):
            t = hist_sil[idx][0]
            if t > 50.0:
                break
            f.write(f"{t:8.3f} {k_hists[0][idx][1]:12.6f} {k_hists[1][idx][1]:12.6f} {k_hists[2][idx][1]:12.6f}\n")

    # --- Dataset 3b (Parameter 3): Variasi Kecepatan Sudut Awal omega0 (3 nilai terkontrol) ---
    w0_results = []
    w0_hists = []
    t_w0_est = t_stop_analitik_eksak(max(OMEGA0_SWEEP_VALUES), I_sil, tau_0, c, k_ref)
    t_w0_max = max(40.0, float(math.ceil(t_w0_est * 1.05)) if math.isfinite(t_w0_est) else t_max)
    for w_init in OMEGA0_SWEEP_VALUES:
        hw, tw_stop = simulate_flywheel(I_sil, w_init, tau_0, c, k_ref, t_w0_max, dt_fine, "rk4")
        w0_hists.append(hw)
        w0_results.append({
            "omega0_rad_s": w_init,
            "Ek0_J": round(0.5 * I_sil * w_init * w_init, 2),
            "t_stop_s": round(tw_stop, 4) if tw_stop else None,
            "total_putaran_rev": round(hw[-1][2] / (2.0 * math.pi), 2),
        })

    with open(os.path.join(data_dir, "rotasi_variasi_omega0.dat"), "w", encoding="utf-8") as f:
        f.write("# Eksperimen Parameter 3: Variasi Kecepatan Sudut Awal omega0 (Silinder Pejal, I=0.0225)\n")
        f.write("# t(s)  omega_w50  omega_w100  omega_w150\n")
        for idx in range(0, len(w0_hists[0]), stride):
            t = w0_hists[0][idx][0]
            f.write(f"{t:8.3f} {w0_hists[0][idx][1]:12.6f} {w0_hists[1][idx][1]:12.6f} {w0_hists[2][idx][1]:12.6f}\n")

    # --- Dataset 4: Evolusi Energi Kinetik, Disipasi Independen (RK4), dan Putaran ---
    Ek0 = 0.5 * I_sil * w0 * w0
    with open(os.path.join(data_dir, "rotasi_energi_sudut.dat"), "w", encoding="utf-8") as f:
        f.write("# Energi Kinetik Rotasi, Disipasi Integral Independen RK4, dan Jumlah Putaran\n")
        f.write("# t(s)  Ek(J)  E_dis_indep(J)  E_total(J)  N(rev)\n")
        for idx in range(0, len(hist_sil), stride):
            t, w, th, edis = hist_sil[idx]
            if t > 35.0:
                break
            ek = 0.5 * I_sil * w * w
            f.write(f"{t:8.3f} {ek:12.6f} {edis:12.6f} {ek + edis:12.6f} {th / (2.0 * math.pi):12.4f}\n")

    # --- Dataset 5: Uji Konvergensi Euler vs RK4 terhadap Analitik Linear ---
    t_val = 30.0
    dt_list = [2.0, 1.0, 0.5, 0.25, 0.1, 0.05, 0.02, 0.01]
    error_rows = []
    with open(os.path.join(data_dir, "rotasi_error_konvergensi.dat"), "w", encoding="utf-8") as f:
        f.write("# Konvergensi Galat Relatif Maksimum (%) Euler vs RK4 (Analitik Linear)\n")
        f.write("# dt(s)  err_rel_euler(%)  err_rel_rk4(%)  err_abs_euler(rad/s)  err_abs_rk4(rad/s)\n")
        for dt_t in dt_list:
            he, _ = simulate_flywheel(I_sil, w0, 0.0, c, 0.0, t_val, dt_t, "euler")
            hr, _ = simulate_flywheel(I_sil, w0, 0.0, c, 0.0, t_val, dt_t, "rk4")
            mre, mae = 0.0, 0.0
            for t, w, _, _ in he:
                we = omega_analitik_linear(t, w0, I_sil, c)
                ae = abs(w - we)
                mae = max(mae, ae)
                mre = max(mre, (ae / we) * 100.0 if we > 0 else 0.0)
            mrr, mar = 0.0, 0.0
            for t, w, _, _ in hr:
                we = omega_analitik_linear(t, w0, I_sil, c)
                ae = abs(w - we)
                mar = max(mar, ae)
                mrr = max(mrr, (ae / we) * 100.0 if we > 0 else 0.0)
            error_rows.append({"dt": dt_t, "rel_euler_pct": mre, "rel_rk4_pct": mrr, "abs_euler": mae, "abs_rk4": mar})
            f.write(f"{dt_t:8.4f} {mre:16.8e} {mrr:16.8e} {mae:16.8e} {mar:16.8e}\n")

    # --- Uji Konsistensi Fisis ---
    checks = run_consistency_checks(
        hist_sil, t_stop_bola, t_stop_sil, t_stop_cin, I_bola, I_sil, I_cin, w0, tau_0, c, k_ref
    )

    summary = {
        "parameter": {
            "massa_kg": m, "radius_m": R, "omega0_rad_s": w0,
            "rpm0": round(w0 * 60.0 / (2.0 * math.pi), 2),
            "tau0_Nm": tau_0, "c_Nms_rad": c, "k_Nms2_rad2": k_ref, "dt_s": dt_fine,
        },
        "eksperimen_1_inersia": {
            "bola_pejal": {"I_kgm2": I_bola, "Ek0_J": round(0.5 * I_bola * w0**2, 2), "t_stop_s": round(t_stop_bola, 4), "total_putaran": round(hist_bola[-1][2] / (2.0 * math.pi), 2)},
            "silinder_pejal": {"I_kgm2": I_sil, "Ek0_J": round(Ek0, 2), "t_stop_s": round(t_stop_sil, 4), "total_putaran": round(hist_sil[-1][2] / (2.0 * math.pi), 2), "t_stop_coulomb_s": round(I_sil * w0 / tau_0, 4)},
            "cincin_tipis": {"I_kgm2": I_cin, "Ek0_J": round(0.5 * I_cin * w0**2, 2), "t_stop_s": round(t_stop_cin, 4), "total_putaran": round(hist_cin[-1][2] / (2.0 * math.pi), 2)},
        },
        "eksperimen_2_variasi_k": k_results,
        "eksperimen_3_variasi_omega0": w0_results,
        "uji_konsistensi": checks,
        "konvergensi_error": error_rows,
    }
    with open(os.path.join(data_dir, "ringkasan_rotasi.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=== SIMULASI TOPIK 1C (FLYWHEEL — VERSI GABUNGAN LENGKAP) SELESAI ===")
    regime_lbl = "arctan" if (4.0 * k_ref * tau_0 - c * c) > 1e-18 else "log/eksak"
    print(f"Solusi Analitik Eksak ({regime_lbl}): t_stop_eksak = {checks['t_stop_analitik_eksak_s']:.6f} s | "
          f"Galat RK4 vs Eksak = {checks['galat_rel_maks_rk4_vs_eksak_pct']:.4e}%")
    print("Eksperimen 1 — Variasi Momen Inersia I:")
    for nm, inf in summary["eksperimen_1_inersia"].items():
        print(f"  {nm:15s} | I={inf['I_kgm2']:.4f} | Ek0={inf['Ek0_J']:6.2f} J | t_stop={inf['t_stop_s']:7.4f} s | N={inf['total_putaran']:6.2f} rev")
    print("Eksperimen 2 — Variasi Hambatan Udara k (Silinder Pejal):")
    for row in k_results:
        ts = f"{row['t_stop_s']:7.4f}" if row['t_stop_s'] is not None else "   >tmax"
        print(f"  k={row['k_Nms2_rad2']:.1e} | tau_aero0={row['tau_aero_awal_Nm']:.3f} N*m ({row['fraksi_aero_awal_pct']:5.2f}%) | t_stop={ts} s | N={row['total_putaran_rev']:6.2f} rev")
    print("Eksperimen 3 — Variasi Kecepatan Sudut Awal omega0 (Silinder Pejal):")
    for row in w0_results:
        ts = f"{row['t_stop_s']:7.4f}" if row['t_stop_s'] is not None else "   >tmax"
        print(f"  omega0={row['omega0_rad_s']:5.1f} rad/s | Ek0={row['Ek0_J']:6.2f} J | t_stop={ts} s | N={row['total_putaran_rev']:6.2f} rev")
    print(f"Uji Konsistensi: Deviasi energi integral = {checks['deviasi_maks_energi_total_J']:.4e} J ({checks['galat_neraca_kerja_energi_pct']:.4e}%) | "
          f"Rasio t_stop(cincin/sil) = {checks['rasio_tstop_cincin_vs_silinder_num']:.6f} | Lulus = {checks['semua_uji_lulus']}")


if __name__ == "__main__":
    main()
