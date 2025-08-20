# File: config.py
import os

# --- URLs ---
BASE_URL = "https://portal.exacttechnology.com/"
HARDWARE_URL = f"{BASE_URL}ETCadmin/hardware"

PRODUCTION_APP_URL = "https://www.appsheet.com/start/60976b4f-659d-41e1-be74-378671b18ca6?platform=desktop#appName=FlexProductionAppv3-222445647&vss=H4sIAAAAAAAAA62OMQvCMBBG_4rcnCGFTlnVQUQXi4txiMkVQ9u0NGm1hPx3E6noqjjeO97j8zBqvB2ckBWwk39fW5yAgedQTB1yYByWrXF9W3MgHPaimeEVZbVY4ahlBAEIWBS9vBbYN9HPKKVZTnMIZ_JqO7TA_Pdp9o91WqFxutTYp16yY2d24zuZCXx4EAg0gxOXGp_joxdCZGUrB4vqGCf9OMVuzPreCaN2rYrZUtQWwwO1s2KKkQEAAA==&view=Check%20Device" # <-- REPLACE WITH THE REAL URL


# --- Credentials (Store securely as environment variables) ---
USERNAME = os.environ.get("EXACT_USERNAME", "govind.raj@exacttechnology.com")
PASSWORD = os.environ.get("EXACT_PASSWORD", "Exact@2125")

# --- File Paths ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_CSV_PATH = os.path.join(SCRIPT_DIR, "serial_numbers.csv")

# --- Validation Criteria ---
EXPECTED_FIRMWARE = "1.4.0"
MIN_BATTERY_VOLTAGE = 4.10
MIN_AMBIENT_TEMP = 20.0
MAX_AMBIENT_TEMP = 25.0
EXPECTED_POWER_MODE = "probe"