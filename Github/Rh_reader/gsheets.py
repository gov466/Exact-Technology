"""
Optional Google Sheets sync for RH QC Station.

This is OFF by default. The app always writes the local CSV (rh_qc_log.csv) --
that is your reliable record. Google Sheets is a convenience mirror on top.

TO ENABLE (only after checking with whoever owns your QMS where QC records
should live -- see note at the bottom):

1. Create a Google Cloud service account and download its JSON key.
   (Google Cloud Console -> IAM & Admin -> Service Accounts -> Keys.)
   This step usually needs your Google Workspace admin / IT.

2. Save the JSON key next to app.py as:  service_account.json

3. Create a Google Sheet, share it (Editor) with the service account's
   email (looks like  name@project.iam.gserviceaccount.com ), and copy
   the sheet ID from its URL:
   https://docs.google.com/spreadsheets/d/<THIS_PART_IS_THE_ID>/edit

4. Fill in SHEET_ID below and set SHEET_TAB to the tab name.

5. Install the libraries:
      pip install gspread google-auth

6. In app.py set:  ENABLE_GSHEETS = True
"""

SHEET_ID = ""              # <-- paste your sheet ID
SHEET_TAB = "Sheet1"       # <-- tab/worksheet name
CREDS_FILE = "service_account.json"

_ws = None


def _worksheet():
    global _ws
    if _ws is not None:
        return _ws
    import gspread
    from google.oauth2.service_account import Credentials
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=scopes)
    gc = gspread.authorize(creds)
    _ws = gc.open_by_key(SHEET_ID).worksheet(SHEET_TAB)
    return _ws


def append_row(values):
    """Append one row (list of values) to the sheet. Raises on failure."""
    _worksheet().append_row(values, value_input_option="USER_ENTERED")


# ---------------------------------------------------------------------------
# NOTE ON QC RECORDS:
# Pass/fail data is a quality record. Before sending it to a personal or ad-hoc
# Google Sheet, confirm with your manager / QMS owner where controlled QC
# records are supposed to be stored (traceability, retention, access). The
# local CSV is always kept regardless, so you are never blocked -- but the
# "system of record" question is a process decision, not just a technical one.
# ---------------------------------------------------------------------------
