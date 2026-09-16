# RH QC Station

A small local web app to validate SHT31 RH sensors on the Flex PCBA.
Reads the sensor over USB serial, compares it against the room's reference
humidity and temperature, shows PASS/FAIL, and logs every result to CSV
(with optional Google Sheets sync).

## What it does

1. You enter the **reference** room humidity and temperature (from a
   calibrated bench hygrometer) and the tolerances (default ±10 %RH, ±2 °C).
2. Plug the sensor under test into the port.
3. Click **Read & record result**. The app reads the sensor's live RH/temp,
   checks it against the reference, and logs:
   the sensor's ROM (its unique serial), its RH/temp, the reference values,
   pass/fail, operator, timestamp.

Each SHT31 reports a unique ROM, so every logged result is tied to the exact
physical sensor tested.

## Setup (one time)

    pip install flask pyserial
    python app.py

Then open **http://localhost:5000** in your browser.

**Close PuTTY first** — only one program can hold the serial port at a time.
If the port isn't found automatically, set `PORT_OVERRIDE = "COM21"` near the
top of `app.py` (use whatever port shows in the top-right of the UI, or run
`python -m serial.tools.list_ports -v`).

## The log

Results are written to `rh_qc_log.csv` in this folder — this is the reliable
record and always works, no network needed. Columns: timestamp, rom,
sensor_temp_c, sensor_rh, ref_temp_c, ref_rh, temp_tol, rh_tol, temp_pass,
rh_pass, result, operator, notes.

## Google Sheets (optional, off by default)

See `gsheets.py` for setup. It needs a Google service account and usually
IT/admin help. The local CSV keeps working whether or not Sheets is enabled.

**Before** sending QC pass/fail data to a Google Sheet, check with your
manager / QMS owner where controlled quality records are supposed to live —
that's a process decision, not just a technical one.

## Moving to a Raspberry Pi later

The same code runs unchanged on a Pi. Differences:
- Port name is usually `/dev/ttyACM0` instead of `COMxx`.
- Add your user to the serial group once: `sudo usermod -a -G dialout $USER`
  (then log out/in).
- If the port is flaky, disable ModemManager: `sudo systemctl disable --now ModemManager`.
- To reach the UI from another machine on the bench network, change the last
  line of `app.py` to `app.run(host="0.0.0.0", port=5000)` and open
  `http://<pi-ip>:5000`.

## Note on the firmware

This relies on the `sht31 read_all` shell command, which is in the **modified
FW** engineering gave you. Confirm with them whether that command stays in the
build you'll standardize on — a future FW could remove it.
