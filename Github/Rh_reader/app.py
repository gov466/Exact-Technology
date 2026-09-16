"""
RH QC Station -- local web UI for validating SHT31 RH sensors on the Flex PCBA.

Flow:
  1. Operator enters the reference room humidity and temperature (from a
     calibrated bench hygrometer) and the tolerances.
  2. App reads the sensor under test over serial (sht31 read_all).
  3. App compares sensor vs reference, shows PASS/FAIL, and logs the result
     to a local CSV. Optional: also append to a Google Sheet.

Run:
    pip install flask pyserial
    python app.py
    # then open http://localhost:5000 in a browser

The board is the Flex PCBA on a USB serial port. Close PuTTY first -- only one
program can hold the port at a time.
"""

from flask import Flask, render_template, request, jsonify
from serial import Serial, SerialException
from serial.tools import list_ports
import time
import re
import csv
import os
import datetime

app = Flask(__name__)

# ---------------------------------------------------------------- config ----
BAUDRATE = 115200
VID = "2FE3"                      # Flex PCBA USB vendor ID
PORT_OVERRIDE = None             # set to "COM21" / "/dev/ttyACM0" to skip discovery
CSV_PATH = "rh_qc_log.csv"
DEBUG = True                     # prints raw serial lines to the console

# Google Sheets sync is OFF unless you fill in credentials (see gsheets.py).
ENABLE_GSHEETS = False

ENABLE_VSENS = "\netc_vsens_en 1\n"
READ_RH      = "\nsht31 read_all\n"
RH_LINE_RE = re.compile(
    r"Sensor\s+(\d+)\s+\(ROM\s+(0x[0-9A-Fa-f]+)\):\s+"
    r"([-\d.]+)\s*C,\s*([-\d.]+)\s*%RH"
)

CSV_FIELDS = ["timestamp", "rom", "sensor_temp_c", "sensor_rh",
              "ref_temp_c", "ref_rh", "temp_tol", "rh_tol",
              "temp_pass", "rh_pass", "result", "operator", "notes"]

# One persistent serial connection, reopened on demand.
_ser = {"conn": None, "port": None}


# ------------------------------------------------------------- serial io ----
def _find_port():
    if PORT_OVERRIDE:
        return PORT_OVERRIDE
    for d in list_ports.comports():
        if d.vid is not None and "{:04X}".format(d.vid) == VID:
            return d.device
    return None


def _get_serial():
    """Return an open Serial, (re)opening if needed. None if unavailable."""
    if _ser["conn"] is not None:
        return _ser["conn"]
    name = _find_port()
    if not name:
        return None
    try:
        conn = Serial(name, BAUDRATE, timeout=1)
    except SerialException:
        return None
    time.sleep(1.0)
    _ser["conn"], _ser["port"] = conn, name
    return conn


def _drop_serial():
    if _ser["conn"]:
        try:
            _ser["conn"].close()
        except Exception:
            pass
    _ser["conn"], _ser["port"] = None, None


def read_sensor(attempts=4):
    """
    Read one fresh SHT31 sample. Returns dict {rom, temp_c, rh} or
    {"error": "..."} on failure. Retries across board reboots.
    """
    for i in range(attempts):
        conn = _get_serial()
        if conn is None:
            time.sleep(0.5)
            continue
        try:
            # Some USB-serial stacks need these lines asserted to talk.
            try:
                conn.dtr = True
                conn.rts = True
            except Exception:
                pass
            conn.write(ENABLE_VSENS.encode())
            time.sleep(0.2)
            # drain
            conn.timeout = 0
            while conn.readline():
                pass
            conn.timeout = 1
            conn.write(READ_RH.encode())
        except (SerialException, OSError) as e:
            if DEBUG:
                print(f"[serial] write failed: {e}")
            _drop_serial()
            continue

        deadline = time.time() + 5   # was 3; give the board more time to answer
        result = None
        got_anything = False
        while time.time() < deadline:
            try:
                line = conn.readline().decode("utf-8", errors="replace").strip()
            except (SerialException, OSError) as e:
                if DEBUG:
                    print(f"[serial] read failed: {e}")
                _drop_serial()
                line = None
                break
            if not line:
                continue
            got_anything = True
            if DEBUG:
                print(f"[serial] <- {line!r}")
            m = RH_LINE_RE.search(line)
            if m:
                result = {"rom": m.group(2),
                          "temp_c": float(m.group(3)),
                          "rh": float(m.group(4))}
            if result and line.endswith("$"):
                break
        if DEBUG and not got_anything:
            print("[serial] (nothing received this attempt -- port may be held "
                  "by another program, or board not echoing)")
        if result:
            return result
        # no reading this attempt; brief wait then retry
        time.sleep(0.4)
    return {"error": "No sensor reading. Check the sensor is seated and the "
                     "board is powered (close PuTTY if it's open)."}


# --------------------------------------------------------------- logging ----
def ensure_csv():
    if not os.path.exists(CSV_PATH):
        with open(CSV_PATH, "w", newline="") as f:
            csv.writer(f).writerow(CSV_FIELDS)


def append_csv(row):
    ensure_csv()
    with open(CSV_PATH, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=CSV_FIELDS).writerow(row)


def maybe_append_gsheet(row):
    if not ENABLE_GSHEETS:
        return None
    try:
        import gsheets
        gsheets.append_row([row[k] for k in CSV_FIELDS])
        return "synced"
    except Exception as e:
        return f"sheet sync failed: {e}"


# ----------------------------------------------------------------- routes ----
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/read", methods=["POST"])
def api_read():
    """Read the sensor only (no logging) -- live preview."""
    return jsonify(read_sensor())


@app.route("/api/status")
def api_status():
    return jsonify({"port": _find_port()})


@app.route("/api/record", methods=["POST"])
def api_record():
    """Read the sensor, evaluate against references, log the result."""
    data = request.get_json(force=True)
    try:
        ref_rh   = float(data["ref_rh"])
        ref_temp = float(data["ref_temp"])
        rh_tol   = float(data["rh_tol"])
        temp_tol = float(data["temp_tol"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Enter reference humidity, reference "
                                 "temperature, and both tolerances first."}), 400

    operator = (data.get("operator") or "").strip()
    notes    = (data.get("notes") or "").strip()

    reading = read_sensor()
    if "error" in reading:
        return jsonify(reading), 400

    rh_pass   = abs(reading["rh"] - ref_rh) <= rh_tol
    temp_pass = abs(reading["temp_c"] - ref_temp) <= temp_tol
    result = "PASS" if (rh_pass and temp_pass) else "FAIL"

    row = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "rom": reading["rom"],
        "sensor_temp_c": f"{reading['temp_c']:.2f}",
        "sensor_rh": f"{reading['rh']:.2f}",
        "ref_temp_c": f"{ref_temp:.2f}",
        "ref_rh": f"{ref_rh:.2f}",
        "temp_tol": f"{temp_tol:.2f}",
        "rh_tol": f"{rh_tol:.2f}",
        "temp_pass": "Y" if temp_pass else "N",
        "rh_pass": "Y" if rh_pass else "N",
        "result": result,
        "operator": operator,
        "notes": notes,
    }
    append_csv(row)
    sync = maybe_append_gsheet(row)

    return jsonify({
        "reading": reading,
        "rh_pass": rh_pass, "temp_pass": temp_pass,
        "rh_delta": round(reading["rh"] - ref_rh, 2),
        "temp_delta": round(reading["temp_c"] - ref_temp, 2),
        "result": result,
        "sync": sync,
    })


@app.route("/api/recent")
def api_recent():
    """Last 15 logged rows for the on-screen history."""
    if not os.path.exists(CSV_PATH):
        return jsonify([])
    with open(CSV_PATH, newline="") as f:
        rows = list(csv.DictReader(f))
    return jsonify(rows[-15:][::-1])


if __name__ == "__main__":
    ensure_csv()
    print("RH QC Station -> http://localhost:5000  (close PuTTY first)")
    app.run(host="127.0.0.1", port=5000, debug=False)
