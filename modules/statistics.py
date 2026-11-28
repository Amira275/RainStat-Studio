import pandas as pd
import numpy as np

def hitung_statistik(data):
    hasil = []

    for stasiun, grup in data.groupby("Stasiun"):
        x = grup["Curah Hujan (mm)"].dropna().astype(float).values
        n = len(x)

        if n < 4 or np.any(x < 0):
            continue

        # Langkah 8 - 12: Rumus persis sesuai algoritma
        r_bar = np.sum(x) / n
        s = np.sqrt(np.sum((x - r_bar) ** 2) / (n - 1))
        cv = s / r_bar if r_bar != 0 else np.nan
        cs = (n * np.sum((x - r_bar) ** 3)) / ((n - 1) * (n - 2) * (s ** 3))
        ck = ((n ** 2) * np.sum((x - r_bar) ** 4)) / ((n - 1) * (n - 2) * (n - 3) * (s ** 4))

        # Parameter Logaritmik (untuk Log Normal & Log Pearson III)
        x_pos = x[x > 0]
        y = np.log10(x_pos)
        y_bar = np.sum(y) / len(y)
        sy = np.sqrt(np.sum((y - y_bar) ** 2) / (len(y) - 1))
        cs_log = (len(y) * np.sum((y - y_bar) ** 3)) / ((len(y) - 1) * (len(y) - 2) * (sy ** 3))

        # Langkah 13 - 16: Cek Syarat Distribusi
        syarat_normal = (abs(cs) <= 0.5) and (abs(ck - 3) <= 1)
        syarat_lognormal = (abs((cv**3 + 3*cv) - cs) <= 0.5) and (
            abs(ck - (cv**8 + 6*cv**6 + 15*cv**4 + 16*cv**2 + 3)) <= 1
        )
        syarat_gumbel = (abs(cs - 1.1396) <= 0.5) and (abs(ck - 5.4002) <= 1)

        if syarat_normal:
            kandidat = "Normal"
        elif syarat_lognormal:
            kandidat = "Log Normal"
        elif syarat_gumbel:
            kandidat = "Gumbel"
        else:
            kandidat = "Log Pearson III"

        hasil.append({
            "Stasiun": stasiun,
            "Jumlah Data (n)": n,
            "Rata-rata (Rbar)": round(r_bar, 4),
            "Simpangan Baku (S)": round(s, 4),
            "Cv": round(cv, 4),
            "Cs": round(cs, 4),
            "Ck": round(ck, 4),
            "Ybar (Log)": round(y_bar, 4),
            "SY (Log)": round(sy, 4),
            "Cs (Log)": round(cs_log, 4),
            "Syarat Normal": "Memenuhi" if syarat_normal else "Tidak",
            "Syarat Log Normal": "Memenuhi" if syarat_lognormal else "Tidak",
            "Syarat Gumbel": "Memenuhi" if syarat_gumbel else "Tidak",
            "Kandidat Distribusi": kandidat
        })

    return pd.DataFrame(hasil)