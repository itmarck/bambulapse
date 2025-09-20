import os
import time
import asyncio

from bleak import BleakClient
from bambulabs_api import Printer
from dotenv import load_dotenv

load_dotenv()

IP = os.getenv('BAMBU_IP_ADDRESS')
ACCESS_CODE = os.getenv('BAMBU_ACCESS_CODE')
SERIAL = os.getenv('BAMBU_SERIAL')
CAMERA_MAC = os.getenv('CAMERA_MAC')

COMMAND_CHAR_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"

FOCUS_DOWN = bytearray([0x01, 0x07])
FOCUS_UP = bytearray([0x01, 0x06])
SHUTTER_DOWN = bytearray([0x01, 0x09])
SHUTTER_UP = bytearray([0x01, 0x08])

print("Waiting for printer...")
printer = Printer(IP, ACCESS_CODE, SERIAL)
printer.mqtt_start()

print("Waiting for MQTT connection ready...")
while (printer.mqtt_client_ready() == False):
    time.sleep(0.2)

state = printer.get_current_state()
print(f'Printer status: {state}')


async def take_photo():
    async with BleakClient(CAMERA_MAC) as camera:
        prevLayer = -1
        while (True):
            layer = printer.current_layer_num()
            print(prevLayer, layer)
            if (layer != prevLayer):
                prevLayer = layer
                print(f'Layer: {prevLayer}')
                time.sleep(0)
                await camera.write_gatt_char(COMMAND_CHAR_UUID, SHUTTER_DOWN)
                await camera.write_gatt_char(COMMAND_CHAR_UUID, SHUTTER_UP)
                print("📸 Photo taken")

asyncio.run(take_photo())
    

print("Disconnecting...")
printer.mqtt_stop()
