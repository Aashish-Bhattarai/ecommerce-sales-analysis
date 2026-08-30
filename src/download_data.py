"""Download the UCI Online Retail II dataset.

Source
------
Online Retail II, UCI Machine Learning Repository (dataset 502):

    https://archive.ics.uci.edu/dataset/502/online+retail+ii

All transactions for a UK-registered, non-store online retailer selling
giftware, between 2009-12-01 and 2011-12-09. Many customers are wholesalers.
1,067,371 invoice lines across two Excel sheets ("Year 2009-2010" and
"Year 2010-2011").

Citation: Chen, D. (2019). Online Retail II [Dataset]. UCI Machine Learning
Repository. https://doi.org/10.24432/C5CG6D
Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).

The download is a ~45 MB zip containing one ~45 MB xlsx. Parsing the Excel
takes a few minutes, so this script caches a Parquet copy; downstream code
reads the Parquet.

Run:  python -m src.download_data
"""

import zipfile
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ZIP_PATH = DATA_DIR / "online_retail_II.zip"
PARQUET_PATH = DATA_DIR / "online_retail_II.parquet"

EXPECTED_ROWS = 1_067_371


def download(force: bool = False) -> Path:
    DATA_DIR.mkdir(exist_ok=True)
    if ZIP_PATH.exists() and not force:
        print(f"already present: {ZIP_PATH}")
        return ZIP_PATH

    print(f"downloading {URL} (~45 MB)")
    # The UCI host drops long connections; retry rather than fail the run.
    last_error = None
    for attempt in range(1, 9):
        try:
            with urlopen(URL, timeout=600) as response:
                payload = response.read()
            zip_ok = zipfile.is_zipfile(__import__("io").BytesIO(payload))
            if not zip_ok:
                raise ValueError("payload is not a valid zip (truncated download)")
            break
        except Exception as exc:            # noqa: BLE001 - report and retry
            last_error = exc
            print(f"  attempt {attempt} failed: {exc}")
    else:
        raise RuntimeError(f"could not download dataset: {last_error}")

    ZIP_PATH.write_bytes(payload)
    print(f"wrote {ZIP_PATH} ({len(payload):,} bytes)")
    return ZIP_PATH


def to_parquet(force: bool = False) -> Path:
    """Parse both Excel sheets into a single Parquet file.

    Invoice and StockCode are read as strings on purpose: cancellation invoices
    are prefixed with 'C' and stock codes include non-numeric service codes
    (POST, BANK CHARGES, ...), so an inferred integer dtype would fail or, worse,
    silently coerce.
    """
    if PARQUET_PATH.exists() and not force:
        print(f"already present: {PARQUET_PATH}")
        return PARQUET_PATH

    print("parsing Excel (this takes a few minutes)")
    with zipfile.ZipFile(download()) as archive:
        handle = archive.open("online_retail_II.xlsx")
        excel = pd.ExcelFile(handle, engine="openpyxl")
        frames = []
        for sheet in excel.sheet_names:
            frame = excel.parse(
                sheet,
                dtype={"Invoice": str, "StockCode": str, "Customer ID": "Float64"},
            )
            frame["source_sheet"] = sheet
            print(f"  {sheet}: {len(frame):,} rows")
            frames.append(frame)

    data = pd.concat(frames, ignore_index=True)
    for column in ("Invoice", "StockCode", "Description"):
        data[column] = data[column].astype(str)

    if len(data) != EXPECTED_ROWS:
        raise ValueError(f"expected {EXPECTED_ROWS:,} rows, got {len(data):,}")

    data.to_parquet(PARQUET_PATH, index=False)
    print(f"wrote {PARQUET_PATH} ({len(data):,} rows)")
    return PARQUET_PATH


if __name__ == "__main__":
    to_parquet()
