import numpy as np
import pandas as pd
from scipy.stats import norm, chi2, pearson3
from modules.distributions import get_yn_sn, get_kt_lp3

# Tabel Delta Kritis Smirnov-Kolmogorov (alpha = 5%)
TABEL_KS_KRITIS = {
    5: 0.56, 6: 0.52, 7: 0.49, 8: 0.46, 9: 0.43,
    10: 0.41, 11: 0.39, 12: 0.38, 13: 0.36, 14: 0.35,
    15: 0.34, 20: 0.29, 25: 0.27, 30: 0.24, 35: 0.23, 40: 0.21
}

def get_ks_kritis(n):
    if n in TABEL_KS_KRITIS:
        return TABEL_KS_KRITIS[n]
    if n > 40:
        return 1.36 / np.sqrt(n)
    keys = sorted(TABEL_KS_KRITIS.keys())
    return float(np.interp(n, keys, [TABEL_KS_KRITIS[k] for k in keys]))

def hitung_xt_dari_peluang_terlampaui(p_exc, metode, stats):
    """Menghitung batas XT pada peluang terlampaui p_exc (0 < p_exc < 1)."""
    p_non_exc = 1.0 - p_exc
    if metode == "Normal":
        kt = norm.ppf(p_non_exc)
        return stats["r_bar"] + kt * stats["s"]
    elif metode == "Log Normal":
        kt = norm.ppf(p_non_exc)
        return 10 ** (stats["y_bar"] + kt * stats["sy"])
    elif metode == "Gumbel":
        yt = -np.log(-np.log(p_non_exc))
        kt = (yt - stats["yn"]) / stats["sn"]
        return stats["r_bar"] + kt * stats["s"]
    else:  # Log Pearson III
        kt = get_kt_lp3(stats["cs_log"], p_exc)
        return 10 ** (stats["y_bar"] + kt * stats["sy"])

def hitung_pt_terlampaui(x_val, metode, stats):
    """Menghitung Peluang Teoritis terlampaui PT (0 - 1) dari nilai hujan x_val."""
    if metode == "Normal":
        kt = (x_val - stats["r_bar"]) / stats["s"]
        return 1.0 - norm.cdf(kt)
    elif metode == "Log Normal":
        kt = (np.log10(x_val) - stats["y_bar"]) / stats["sy"]
        return 1.0 - norm.cdf(kt)
    elif metode == "Gumbel":
        kt = (x_val - stats["r_bar"]) / stats["s"]
        yt = stats["yn"] + kt * stats["sn"]
        return 1.0 - np.exp(-np.exp(-yt))
    else:  # Log Pearson III
        g_smirnov = (np.log10(x_val) - stats["y_bar"]) / stats["sy"]
        if abs(stats["cs_log"]) < 1e-6:
            return 1.0 - norm.cdf(g_smirnov)
        return 1.0 - pearson3.cdf(g_smirnov, skew=stats["cs_log"])

def uji_kesesuaian(data, alpha=0.05):
    hasil = []
    metode_list = ["Normal", "Log Normal", "Gumbel", "Log Pearson III"]

    for stasiun, grup in data.groupby("Stasiun"):
        x = grup["Curah Hujan (mm)"].dropna().astype(float).values
        x = x[x > 0]
        n = len(x)
        if n < 4:
            continue

        r_bar = np.sum(x) / n
        s = np.sqrt(np.sum((x - r_bar) ** 2) / (n - 1))
        y = np.log10(x)
        y_bar = np.sum(y) / n
        sy = np.sqrt(np.sum((y - y_bar) ** 2) / (n - 1))
        cs_log = (n * np.sum((y - y_bar) ** 3)) / ((n - 1) * (n - 2) * (sy ** 3))
        yn, sn = get_yn_sn(n)

        stats = {
            "r_bar": r_bar, "s": s,
            "y_bar": y_bar, "sy": sy, "cs_log": cs_log,
            "yn": yn, "sn": sn
        }

        # Langkah 18 & 20: Jumlah kelas k dan Expected Frequency (EF)
        k = max(3, int(round(1 + 3.322 * np.log10(n))))
        ef = n / k

        # Langkah 29 & 30: Urutkan besar ke kecil, hitung PE = m / (n + 1)
        x_sorted = np.sort(x)[::-1]
        m = np.arange(1, n + 1)
        pe = m / (n + 1)
        delta_kritis = get_ks_kritis(n)

        for metode in metode_list:
            # --- 1. UJI CHI-SQUARE ---
            p_param = 3 if metode == "Log Pearson III" else 2
            dk = max(1, k - (p_param + 1))

            # Batas kelas berdasarkan interval probabilitas 100/k (%)
            prob_batas = [i / k for i in range(1, k)]
            batas_xt = sorted([hitung_xt_dari_peluang_terlampaui(p, metode, stats) for p in prob_batas])
            bins = [-np.inf] + batas_xt + [np.inf]

            of = np.histogram(x, bins=bins)[0]
            x2_hitung = float(np.sum(((ef - of) ** 2) / ef))
            x2_kritis = float(chi2.ppf(1.0 - alpha, dk))
            lolos_chi = x2_hitung < x2_kritis

            # --- 2. UJI SMIRNOV-KOLMOGOROV ---
            pt = np.array([hitung_pt_terlampaui(val, metode, stats) for val in x_sorted])
            delta = np.abs(pe - pt)
            delta_max = float(np.max(delta))
            lolos_ks = delta_max < delta_kritis

            status_akhir = "Lolos Kedua Uji" if (lolos_chi and lolos_ks) else "Tidak Lolos"

            hasil.append({
                "Stasiun": stasiun,
                "Distribusi": metode,
                "Jumlah Kelas (k)": k,
                "DK": dk,
                "X2 Hitung": round(x2_hitung, 4),
                "X2 Kritis": round(x2_kritis, 4),
                "Uji Chi-Square": "Lolos" if lolos_chi else "Tidak Lolos",
                "Delta Max": round(delta_max, 4),
                "Delta Kritis": round(delta_kritis, 4),
                "Uji K-S": "Lolos" if lolos_ks else "Tidak Lolos",
                "Status Akhir": status_akhir
            })

    return pd.DataFrame(hasil)