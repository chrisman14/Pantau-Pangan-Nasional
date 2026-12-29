"""Skrip pengambil & pembersih dataset WFP Indonesia Food Prices.

Sumber asli:
    https://data.humdata.org/dataset/wfp-food-prices-for-indonesia

Cara pakai:
    python3 scripts/prepare_data.py
    # atau unduh ulang dari sumber publik HDX bila berkas lokal belum ada:
    python3 scripts/prepare_data.py --download

Keluaran:
    data/wfp_clean.csv.gz  (ringkas < 5 MB, siap dipakai app.py & GitHub)
"""

from __future__ import annotations

import argparse
import csv
import gzip
from pathlib import Path
import urllib.request

HDX_CSV_URL = (
    "https://data.humdata.org/dataset/72cc0659-142b-41af-821a-cb981a852617/"
    "resource/2c0e732c-1d93-4366-8f19-0397064ac5d7/download/wfp_food_prices_idn.csv"
)

ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = ROOT / "data" / "opsi2_wfp_harga_pangan_indonesia" / "wfp_food_prices_idn.csv"
OUT_GZ = ROOT / "data" / "wfp_clean.csv.gz"

KEEP_COLS = [
    "date",
    "admin1",
    "admin2",
    "market",
    "category",
    "commodity",
    "unit",
    "priceflag",
    "price",
]


def download_raw(dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Mengunduh dataset dari HDX ke {dest} ...")
    urllib.request.urlretrieve(HDX_CSV_URL, dest)
    print("Unduhan selesai.")


def build_clean_dataset(raw_path: Path, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows_written = 0
    national_rows = 0
    skipped_invalid = 0

    with raw_path.open("r", encoding="utf-8", newline="") as fin, gzip.open(
        out_path, "wt", encoding="utf-8", newline="", compresslevel=9
    ) as fout:
        reader = csv.DictReader(fin)
        writer = csv.DictWriter(fout, fieldnames=KEEP_COLS)
        writer.writeheader()

        for idx, row in enumerate(reader):
            # Lewati baris tag HXL (#date, #adm1+name, dst.) pada baris kedua CSV asli
            if idx == 0 and str(row.get("date", "")).startswith("#"):
                continue

            price_str = (row.get("price") or "").strip()
            if not price_str:
                skipped_invalid += 1
                continue

            try:
                price_val = float(price_str)
            except ValueError:
                skipped_invalid += 1
                continue

            admin1 = (row.get("admin1") or "").strip()
            if not admin1:
                # Baris National Average (admin1 kosong) tetap ditandai eksplisit
                # agar tidak pernah tercampur atau terhitung ganda di agregasi provinsi.
                admin1 = "NATIONAL_AVERAGE"
                national_rows += 1

            writer.writerow(
                {
                    "date": (row.get("date") or "").strip(),
                    "admin1": admin1,
                    "admin2": (row.get("admin2") or "").strip(),
                    "market": (row.get("market") or "").strip(),
                    "category": (row.get("category") or "").strip(),
                    "commodity": (row.get("commodity") or "").strip(),
                    "unit": (row.get("unit") or "").strip(),
                    "priceflag": (row.get("priceflag") or "").strip(),
                    "price": f"{price_val:.2f}",
                }
            )
            rows_written += 1

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(
        f"Selesai: {out_path} ({size_mb:.2f} MB) | "
        f"{rows_written:,} baris (termasuk {national_rows:,} baris National Average), "
        f"{skipped_invalid} baris kosong dilewati."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Siapkan dataset bersih WFP Indonesia.")
    parser.add_argument(
        "--download",
        action="store_true",
        help="Unduh ulang CSV mentah dari HDX sebelum dibersihkan.",
    )
    args = parser.parse_args()

    if args.download or not RAW_CSV.exists():
        download_raw(RAW_CSV)

    build_clean_dataset(RAW_CSV, OUT_GZ)


if __name__ == "__main__":
    main()
