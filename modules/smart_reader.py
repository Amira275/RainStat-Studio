import re
import pandas as pd
from datetime import datetime

def clean_station_name(value):
    if value is None:
        return None
    text = str(value).strip()
    match = re.search(r"Nama\s*Pos\s*:\s*(.+)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None

def detect_year(value):
    if value is None:
        return None
    match = re.search(r"TAHUN\s*(20\d{2})", str(value), re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "mei": 5, "jun": 6, "jul": 7,
    "aug": 8, "agu": 8, "sep": 9, "oct": 10,
    "okt": 10, "nov": 11, "dec": 12, "des": 12
}

def detect_month(value):
    if value is None:
        return None
    text = str(value).strip().lower()
    text = re.sub(r"[^a-z]", "", text)
    for name, number in MONTHS.items():
        if text.startswith(name):
            return number
    return None

def read_bmkg_excel(file):
    excel = pd.ExcelFile(file)
    records = []
    stations_found = set()
    years_found = set()

    for sheet_name in excel.sheet_names:
        raw = pd.read_excel(excel, sheet_name=sheet_name, header=None)

        # Cari baris yang memuat informasi TAHUN
        year_rows = []
        for row_index in range(len(raw)):
            for col_index in range(raw.shape[1]):
                year = detect_year(raw.iat[row_index, col_index])
                if year:
                    year_rows.append((row_index, year))
                    break

        # Proses setiap blok tahun
        for year_index, (year_row, year) in enumerate(year_rows):
            next_year_row = (
                year_rows[year_index + 1][0]
                if year_index + 1 < len(year_rows)
                else len(raw)
            )
            years_found.add(year)

            # Cari posisi setiap stasiun (Nama Pos)
            for row_index in range(year_row + 1, min(year_row + 10, next_year_row)):
                for col_index in range(raw.shape[1]):
                    station = clean_station_name(raw.iat[row_index, col_index])
                    if not station:
                        continue

                    stations_found.add(station)

                    # Batasi pencarian kolom bulan HANYA di sekitar kolom stasiun ini
                    col_start = max(0, col_index - 2)
                    col_end = min(raw.shape[1], col_index + 16)

                    month_row = None
                    month_columns = {}

                    for search_row in range(row_index + 1, min(row_index + 8, next_year_row)):
                        detected = {}
                        for c in range(col_start, col_end):
                            month = detect_month(raw.iat[search_row, c])
                            if month:
                                detected[c] = month
                        if len(detected) >= 10:
                            month_row = search_row
                            month_columns = detected
                            break

                    if month_row is None:
                        continue

                    first_month_col = min(month_columns.keys())
                    day_col = first_month_col - 1

                    # Baca data harian khusus untuk stasiun dan tahun ini
                    for data_row in range(month_row + 1, next_year_row):
                        day_value = raw.iat[data_row, day_col]
                        try:
                            day = int(float(day_value))
                        except (ValueError, TypeError):
                            continue

                        if day < 1 or day > 31:
                            continue

                        for col, month in month_columns.items():
                            value = raw.iat[data_row, col]
                            if pd.isna(value) or str(value).strip() == "-":
                                rainfall = None
                                status = "kosong"
                            else:
                                try:
                                    rainfall = float(str(value).strip().replace(",", "."))
                                    status = "angka"
                                except ValueError:
                                    rainfall = None
                                    status = "tidak_valid"

                            try:
                                date = datetime(year, month, day)
                            except ValueError:
                                continue

                            records.append({
                                "Tanggal": date,
                                "Tahun": year,
                                "Bulan": month,
                                "Hari": day,
                                "Stasiun": station,
                                "Curah Hujan (mm)": rainfall,
                                "Status Data": status,
                                "Sheet": sheet_name
                            })

    if not records:
        raise ValueError("Pola tabel hujan BMKG belum berhasil dikenali.")

    result = pd.DataFrame(records)
    result = result.drop_duplicates(subset=["Tanggal", "Stasiun", "Sheet"])
    result = result.sort_values(["Stasiun", "Tanggal"]).reset_index(drop=True)

    return result, sorted(stations_found), sorted(years_found)

def read_uploaded_file(file):
    import io
    file_name = file.name.lower()
    if file_name.endswith((".xlsx", ".xls")):
        file.seek(0)
        raw_bytes = file.read()

        # 1. Coba baca sebagai format asli BMKG terlebih dahulu
        try:
            result = read_bmkg_excel(io.BytesIO(raw_bytes))
            return {
                "jenis": "BMKG",
                "data": result[0],
                "stasiun": result[1],
                "tahun": result[2]
            }
        except Exception as bmkg_error:
            # 2. Jika bukan format BMKG, cek semua sheet untuk Template Standar (3 kolom)
            try:
                excel = pd.ExcelFile(io.BytesIO(raw_bytes))
                for sheet_name in excel.sheet_names:
                    df = pd.read_excel(excel, sheet_name=sheet_name)
                    df.columns = [str(c).strip() for c in df.columns]
                    kolom_wajib = {"Stasiun", "Tahun", "Curah Hujan (mm)"}
                    if kolom_wajib.issubset(set(df.columns)):
                        return {
                            "jenis": "TEMPLATE",
                            "data": df,
                            "stasiun": sorted(df["Stasiun"].dropna().astype(str).str.strip().unique().tolist()),
                            "tahun": sorted(pd.to_numeric(df["Tahun"], errors="coerce").dropna().astype(int).unique().tolist())
                        }
            except Exception as tpl_error:
                raise ValueError(f"Gagal membaca Template Excel: {tpl_error}")

            raise ValueError(f"File Excel belum berhasil dikenali: {bmkg_error}")
    elif file_name.endswith(".csv"):
        file.seek(0)
        data = pd.read_csv(file, sep=None, engine="python", encoding="utf-8-sig")
        data.columns = [str(c).strip() for c in data.columns]
        return {
            "jenis": "CSV",
            "data": data,
            "stasiun": [],
            "tahun": []
        }
    else:
        raise ValueError("Format file belum didukung.")
