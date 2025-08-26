# File: config.py
import os

# --- URLs ---
BASE_URL = "https://portal.exacttechnology.com/"
HARDWARE_URL = f"{BASE_URL}ETCadmin/hardware"
# --- IMPORTANT: You must replace the placeholder with the real URL ---
PRODUCTION_APP_URL = "https://www.appsheet.com/start/6fccc63e-22e7-44c1-9e7f-1a3948b15612?newUser=true&onboarding=true&platform=desktop#appName=FlexProductionAppv3-222445647&vss=H4sIAAAAAAAAA62OMQvCMBBG_4rcnEUUhKzqIKKLxcU4xORKg21SkrRaQv67iVR0VRzvHe_xBegV3g6eiyvQU3hfWxyAQmBQDC0yoAyWRntragaEwZ43I6xQXCcr7JVIIAIBh9yKqkDbJH82ny4gnsmr69EBDd9n6T-WKYnaq1Khzb1sp87opnc2M_jwIBJoOs8vNT7HJy_GxEojOofymCb9OMVt9Preci13RqZsyWuH8QFV2-EGjQEAAA==&view=Check%20Device" # <-- REPLACE THIS

# --- Credentials (for the first website, if needed) ---
USERNAME = os.environ.get("EXACT_USERNAME", "govind.raj@exacttechnology.com")
PASSWORD = os.environ.get("EXACT_PASSWORD", "Exact@2125")

# --- Validation Criteria ---
EXPECTED_FIRMWARE_VERSIONS = ["1.4.0", "2.0.0"]
MIN_BATTERY_VOLTAGE = 4.10
MIN_AMBIENT_TEMP = 22.0
MAX_AMBIENT_TEMP = 25.0
EXPECTED_POWER_MODE = "probe"