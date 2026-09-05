"""
Read student data from Google Sheets using service account credentials.
Supports writing back CERT_ID and STATUS after processing.
"""
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from pep_certificate.config import (
    CREDENTIALS_PATH, SHEET_ID, GOOGLE_SCOPES, COLUMN_MAP
)


# ── Auth ───────────────────────────────────────────────────────────────────────

def _get_worksheet():
    """Authenticate and return the first worksheet."""
    creds = Credentials.from_service_account_file(
        str(CREDENTIALS_PATH), scopes=GOOGLE_SCOPES
    )
    gc = gspread.authorize(creds)
    spreadsheet = gc.open_by_key(SHEET_ID)
    return spreadsheet.sheet1


# ── Read ───────────────────────────────────────────────────────────────────────

def get_all_students() -> pd.DataFrame:
    """Return all rows from the sheet as a DataFrame with clean column names."""
    ws = _get_worksheet()
    records = ws.get_all_records()

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    # Rename known sheet headers to internal keys
    rename = {k: v for k, v in COLUMN_MAP.items() if k in df.columns}
    df = df.rename(columns=rename)

    # Ensure write-back columns exist (may not be in sheet yet)
    for col in ["cert_id", "status"]:
        if col not in df.columns:
            df[col] = ""

    return df


def get_ready_students() -> pd.DataFrame:
    """
    Return students who:
      - have a CERTIFICATE TYPE set (mentor approved)
      - have NOT already been sent a certificate
    """
    df = get_all_students()
    if df.empty:
        return df

    cert_filled = df["cert_type"].astype(str).str.strip().ne("")
    not_sent    = ~df["status"].astype(str).str.contains("Certificate Sent", na=False)

    return df[cert_filled & not_sent].reset_index(drop=True)


# ── Write-back ─────────────────────────────────────────────────────────────────

def write_back_status(df_row_index: int, cert_id: str, status: str):
    """
    Write the CERT_ID and STATUS back to the Google Sheet.
    df_row_index → 0-based row in the filtered DataFrame.
    We reconstruct the actual sheet row via the worksheet records.
    """
    ws = _get_worksheet()
    headers = ws.row_values(1)

    # Locate or create CERT_ID column
    def _col_index(header_name):
        try:
            return headers.index(header_name) + 1  # 1-based
        except ValueError:
            new_col = len(headers) + 1
            ws.update_cell(1, new_col, header_name)
            headers.append(header_name)
            return new_col

    cert_id_col = _col_index("CERT_ID")
    status_col  = _col_index("STATUS")

    # df_row_index is 0-based among *ready* rows; we need the actual sheet row.
    # Re-fetch all records to find the row by cert_type filled and status empty
    all_records = ws.get_all_records()
    ready_row_numbers = []
    for i, rec in enumerate(all_records, start=2):  # row 2 = first data row
        cert_type = str(rec.get("CERTIFICATE TYPE", "")).strip()
        row_status = str(rec.get("STATUS", "")).strip()
        if cert_type and "Certificate Sent" not in row_status:
            ready_row_numbers.append(i)

    if df_row_index < len(ready_row_numbers):
        sheet_row = ready_row_numbers[df_row_index]
        ws.update_cell(sheet_row, cert_id_col, cert_id)
        ws.update_cell(sheet_row, status_col, status)
        print(f"📊 Sheet updated — row {sheet_row}: {cert_id} | {status}")
    else:
        print(f"⚠️  Could not map df_row_index={df_row_index} to a sheet row.")
