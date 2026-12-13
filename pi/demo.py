import time
from pathlib import Path

import cv2
from pymodbus.client import ModbusTcpClient

from shape_detection import detect

KODE = {"ingenting": 0, "sirkel": 1, "trekant": 2, "firkant": 3}

client = ModbusTcpClient("127.0.0.1", port=502)
if not client.connect():
    raise SystemExit("Fikk ikke kontakt med OpenPLC (er PLC-en startet?)")

riktige = 0
filer = sorted(Path("bilder").glob("*.jpg"))
print(f"{'bilde':18s} {'forventet':10s} {'gjenkjent':10s} {'svar':>5s}  {'er_trekant'}")

for fil in filer:
    img = cv2.imread(str(fil))
    _, _, results = detect(img)
    navn = results[0]["form"] if results else "ingenting"
    if navn == "ukjent":
        navn = "ingenting"

    client.write_register(1024, KODE[navn])
    time.sleep(0.3)
    svar = client.read_holding_registers(1025, count=1).registers[0]
    trekant = client.read_coils(0, count=1).bits[0]

    forventet = fil.stem.split("_")[0]
    ok = "✓" if navn == forventet else "✗"
    riktige += navn == forventet
    print(f"{fil.name:18s} {forventet:10s} {navn:10s} {svar:5d}  {trekant}  {ok}")
    input("  Enter for neste bilde...")

print(f"\n{riktige} av {len(filer)} riktig")
client.close()