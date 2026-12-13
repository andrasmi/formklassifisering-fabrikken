import time

from pymodbus.client import ModbusTcpClient

FORM_KODE = {"ingenting": 0, "sirkel": 1, "trekant": 2, "firkant": 3}

# %MW0 ligger på holding-register 1024, %MW1 på 1025, %MX0.0 på coil 1024
REG_FORM = 1024
REG_SVAR = 1025
COIL_TREKANT = 0


def send_form(client, navn):
    client.write_register(REG_FORM, FORM_KODE[navn])
    time.sleep(0.3)  # PLC-syklusen trenger litt tid
    svar = client.read_holding_registers(REG_SVAR, count=1).registers[0]
    er_trekant = client.read_coils(COIL_TREKANT, count=1).bits[0]
    print(f"{navn:10s} -> svar={svar}, er_trekant={er_trekant}")


if __name__ == "__main__":
    client = ModbusTcpClient("127.0.0.1", port=502)
    if not client.connect():
        raise SystemExit("Fikk ikke kontakt med OpenPLC (kjører den, og er Modbus på?)")
    for navn in ["sirkel", "trekant", "firkant", "ingenting"]:
        send_form(client, navn)
    client.close()