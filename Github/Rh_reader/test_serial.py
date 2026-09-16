"""
Minimal serial test -- bypasses the web app entirely.
Run:  python test_serial.py
Prints EXACTLY what the board sends back when we ask for a reading.
Close PuTTY and stop app.py first (only one program can hold the port).
"""
from serial import Serial
from serial.tools import list_ports
import time

# find the board by VID, or hard-code:  PORT = "COM21"
PORT = None
for d in list_ports.comports():
    if d.vid is not None and "{:04X}".format(d.vid) == "2FE3":
        PORT = d.device
if not PORT:
    PORT = "COM21"
print("Using port:", PORT)

s = Serial(PORT, 115200, timeout=1)
s.dtr = True
s.rts = True
time.sleep(1)

# clear anything waiting
s.reset_input_buffer()

print("Sending: etc_vsens_en 1")
s.write(b"\netc_vsens_en 1\n")
time.sleep(0.3)

print("Sending: sht31 read_all")
s.write(b"\nsht31 read_all\n")

print("---- raw response for 5 seconds ----")
end = time.time() + 5
while time.time() < end:
    line = s.readline()
    if line:
        print(repr(line))
print("---- done ----")
s.close()
