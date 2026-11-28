import numpy as np
import pandas as pd
from scipy.stats import norm, pearson3

# Tabel Reduced Mean (Yn) dan Reduced Standard Deviation (Sn) Gumbel (sesuai Lampiran)
TABEL_GUMBEL = {
    8: (0.4843, 0.9043), 9: (0.4902, 0.9288), 10: (0.4952, 0.9496),
    11: (0.4996, 0.9676), 12: (0.5035, 0.9833), 13: (0.5070, 0.9971),
    14: (0.5100, 1.0095), 15: (0.5128, 1.0206), 16: (0.5157, 1.0316),
    17: (0.5181, 1.0411), 18: (0.5202, 1.0493), 19: (0.5220, 1.0565),
    20: (0.5236, 1.0628), 25: (0.5309, 1.0915), 30: (0.5362, 1.1124),
    40: (0.5436, 1.1413), 50: (0.5485, 1.1607)
}

def get_yn_sn(n):
    if n in TABEL_GUMBEL:
        return TABEL_GUMBEL[n]
    keys = sorted(TABEL_GUMBEL.keys())
    if n < keys[0]:
        return TABEL_GUMBEL[keys[0]]
    if n > keys[-1]:
        return TABEL_GUMBEL[keys[-1]]
    yn = float(np.interp(n, keys, [TABEL_GUMBEL[k][0] for k in keys]))
    sn = float(np.interp(n, keys, [TABEL_GUMBEL[k][1] for k in keys]))
    return yn, sn

def get_kt_lp3(cs_log, p_exceedance):
    q = 1.0 - p_exceedance
    if abs(cs_log) < 1e-6:
        return float(norm.ppf(q))
    return float(pearson3.ppf(q, skew=cs_log))

def get_tabel_referensi():
    """Menyiapkan dataframe tabel referensi Yn/Sn dan Gauss KT untuk ditampilkan di UI."""
    df_yn_sn = pd.DataFrame([
        {"n": k, "Yn (Reduced Mean)": v[0], "Sn (Reduced Std Dev)": v[1]}
        for k, v in TABEL_GUMBEL.items()
    ])
    df_gauss = pd.DataFrame([
        {"Kala Ulang (Tahun)": 2, "Peluang": 0.50, "KT (Gauss)": 0.000},
        {"Kala Ulang (Tahun)": 5, "Peluang": 0.20, "KT (Gauss)": 0.842},
        {"Kala Ulang (Tahun)": 10, "Peluang": 0.10, "KT (Gauss)": 1.282},
        {"Kala Ulang (Tahun)": 25, "Peluang": 0.04, "KT (Gauss)": 1.751},
        {"Kala Ulang (Tahun)": 50, "Peluang": 0.02, "KT (Gauss)": 2.054},
        {"Kala Ulang (Tahun)": 100, "Peluang": 0.01, "KT (Gauss)": 2.326},
    ])
    return df_yn_sn, df_gauss

def hitung_distribusi(data):
    periode_ulang = [2, 5, 10, 25, 50, 100]
    hasil = []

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

        for t in periode_ulang:
            p_non_exc = 1.0 - (1.0 / t)
            p_exc = 1.0 / t

            kt_norm = float(norm.ppf(p_non_exc))
            xt_normal = r_bar + kt_norm * s
            xt_lognormal = 10 ** (y_bar + kt_norm * sy)

            yt = float(-np.log(-np.log(p_non_exc)))
            kt_gumbel = (yt - yn) / sn
            xt_gumbel = r_bar + kt_gumbel * s

            kt_lp3 = get_kt_lp3(cs_log, p_exc)
            xt_lp3 = 10 ** (y_bar + kt_lp3 * sy)

            hasil.append({
                "Stasiun": stasiun,
                "Kala Ulang T (Tahun)": t,
                "Yn": round(yn, 4),
                "Sn": round(sn, 4),
                "KT Normal": round(kt_norm, 4),
                "KT Gumbel": round(kt_gumbel, 4),
                "KT LP3": round(kt_lp3, 4),
                "Normal (mm)": round(xt_normal, 2),
                "Log Normal (mm)": round(xt_lognormal, 2),
                "Gumbel (mm)": round(xt_gumbel, 2),
                "Log Pearson III (mm)": round(xt_lp3, 2)
            })

    return pd.DataFrame(hasil)