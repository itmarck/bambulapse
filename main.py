import os
import time

from bambulabs_api import Printer
from dotenv import load_dotenv

load_dotenv()

IP = os.getenv('BAMBU_IP_ADDRESS')
ACCESS_CODE = os.getenv('BAMBU_ACCESS_CODE')
SERIAL = os.getenv('BAMBU_SERIAL')

print("Waiting for printer...")
printer = Printer(IP, ACCESS_CODE, SERIAL)
printer.mqtt_start()

print("Waiting for MQTT connection ready...")
while (printer.mqtt_client_ready() == False):
    time.sleep(0.2)

state = printer.get_current_state()
print(f'Printer status: {state}')

layer_num = printer.current_layer_num()
total_layer_num = printer.total_layer_num()

print(f'Layer: {layer_num} of {total_layer_num}')

print("Disconnecting...")
printer.mqtt_stop()
