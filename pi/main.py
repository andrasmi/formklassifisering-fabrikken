import sys

import cv2
from pymodbus.client import ModbusTcpClient

from modbus_test import send_form
from shape_detection import detect

if len(sys.argv) < 2:
    raise SystemExit("Bruk: python3 main.py bilder/trekant_01.jpg")

img = cv2.imread(sys.argv[1])
if img is None:
    raise SystemExit(f"Fant ikke bildet: {sys.argv[1]}")

_, _, results = detect(img)
navn = results[0]["form"] if results else "ingenting"
if navn == "ukjent":
    navn = "ingenting"
print(f"Gjenkjent: {navn}")

client = ModbusTcpClient("127.0.0.1", port=502)
if not client.connect():
    raise SystemExit("Fikk ikke kontakt med OpenPLC")
send_form(client, navn)
client.close()