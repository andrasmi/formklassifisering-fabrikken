import time
from pymodbus.client import ModbusTcpClient

c = ModbusTcpClient("127.0.0.1", port=502)
c.connect()
c.write_register(1024, 2)  # trekant
time.sleep(0.5)
print("svar:", c.read_holding_registers(1025, count=1).registers)
print("coils:", c.read_coils(0, count=8).bits)
c.close()