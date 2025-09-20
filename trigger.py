#!/usr/bin/env python3

import asyncio
from bleak import BleakClient

# Dirección MAC de tu cámara Sony ZVE10
CAMERA_ADDRESS = "DC:FE:23:FB:9F:B4"  # Dirección MAC encontrada automáticamente
COMMAND_CHAR_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"

# Comandos básicos
FOCUS_DOWN = bytearray([0x01, 0x07])
FOCUS_UP = bytearray([0x01, 0x06])
SHUTTER_DOWN = bytearray([0x01, 0x09])
SHUTTER_UP = bytearray([0x01, 0x08])

async def take_photo_simple(camera_address):
    """Función simple para tomar una foto"""
    try:
        print(f"🔗 Conectando a la cámara {camera_address}...")
        
        async with BleakClient(camera_address) as client:
            print("✅ Conectado!")
            
            # Secuencia de disparo
            # print("📸 Enfocando...")
            # await client.write_gatt_char(COMMAND_CHAR_UUID, FOCUS_DOWN)
            # await asyncio.sleep(0.5)
            
            print("📸 Disparando...")
            await client.write_gatt_char(COMMAND_CHAR_UUID, SHUTTER_DOWN)
            # await asyncio.sleep(0.2)
            
            print("📸 Soltando botones...")
            await client.write_gatt_char(COMMAND_CHAR_UUID, SHUTTER_UP)
            await client.write_gatt_char(COMMAND_CHAR_UUID, FOCUS_UP)
            
            print("✅ ¡Foto tomada exitosamente!")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    while True:
        print(f"📷 Intentando disparar cámara en: {CAMERA_ADDRESS}")
        asyncio.run(take_photo_simple(CAMERA_ADDRESS))
        print("😴 Dormir 5 segundos...")
        asyncio.sleep(5)
