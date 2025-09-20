#!/usr/bin/env python3
"""
Control remoto Bluetooth para cámara Sony ZVE10
Basado en el protocolo BLE documentado en:
- https://github.com/coral/freemote
- https://gregleeds.com/reverse-engineering-sony-camera-bluetooth/
- https://there.oughta.be/a/bluetooth-remote
"""

import asyncio
import sys
from bleak import BleakClient, BleakScanner, BleakGATTCharacteristic
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData

# UUIDs para el servicio de control remoto Sony
REMOTE_SERVICE_UUID = "8000ff00-ff00-ffff-ffff-ffffffffffff"
COMMAND_CHAR_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"
STATUS_CHAR_UUID = "0000ff02-0000-1000-8000-00805f9b34fb"

# Comandos de la cámara (basados en la documentación del protocolo)
COMMANDS = {
    'focus_half_down': bytearray([0x01, 0x07]),    # Enfocar (medio presionar)
    'focus_half_up': bytearray([0x01, 0x06]),      # Soltar enfoque
    'shutter_full_down': bytearray([0x01, 0x09]),  # Disparar completamente
    'shutter_full_up': bytearray([0x01, 0x08]),    # Soltar disparo
    'record_down': bytearray([0x01, 0x0f]),        # Iniciar grabación
    'record_up': bytearray([0x01, 0x0e]),          # Parar grabación
}

class SonyCameraRemote:
    def __init__(self):
        self.client = None
        self.camera_address = None
        self.camera_name = None
        
    def is_sony_camera(self, device: BLEDevice, advertisement_data: AdvertisementData) -> bool:
        """Detecta si el dispositivo es una cámara Sony compatible"""
        # Sony usa manufacturer data con Company Identifier 0x012D
        if advertisement_data.manufacturer_data:
            for company_id, data in advertisement_data.manufacturer_data.items():
                if company_id == 0x012D:  # Sony Corporation
                    # Verificar si es una cámara (tipo 0x0003)
                    if len(data) >= 2 and data[0] == 0x03 and data[1] == 0x00:
                        return True
        return False
    
    async def scan_for_camera(self, timeout=10):
        """Escanea por cámaras Sony disponibles"""
        print("🔍 Escaneando cámaras Sony...")
        
        def detection_callback(device: BLEDevice, advertisement_data: AdvertisementData):
            if self.is_sony_camera(device, advertisement_data):
                print(f"📷 Cámara Sony encontrada: {device.name or 'Desconocida'} ({device.address})")
                if not self.camera_address:  # Tomar la primera cámara encontrada
                    self.camera_address = device.address
                    self.camera_name = device.name or "Sony Camera"
        
        scanner = BleakScanner(detection_callback=detection_callback)
        await scanner.start()
        await asyncio.sleep(timeout)
        await scanner.stop()
        
        if self.camera_address:
            print(f"✅ Cámara seleccionada: {self.camera_name} ({self.camera_address})")
            return True
        else:
            print("❌ No se encontraron cámaras Sony. Asegúrate de que:")
            print("   - La cámara esté encendida")
            print("   - El Bluetooth esté habilitado en la cámara")
            print("   - La cámara esté en modo de emparejamiento")
            return False
    
    async def connect(self):
        """Conecta a la cámara"""
        if not self.camera_address:
            print("❌ No hay dirección de cámara. Ejecuta scan_for_camera() primero.")
            return False
            
        try:
            print(f"🔗 Conectando a {self.camera_name}...")
            self.client = BleakClient(self.camera_address)
            await self.client.connect()
            
            # Verificar que el servicio de control remoto esté disponible
            services = await self.client.get_services()
            if REMOTE_SERVICE_UUID.lower() not in [s.uuid.lower() for s in services]:
                print("❌ Servicio de control remoto no encontrado")
                await self.client.disconnect()
                return False
                
            print("✅ Conectado exitosamente")
            return True
            
        except Exception as e:
            print(f"❌ Error al conectar: {e}")
            return False
    
    async def send_command(self, command_name: str):
        """Envía un comando a la cámara"""
        if not self.client or not self.client.is_connected:
            print("❌ No hay conexión con la cámara")
            return False
            
        if command_name not in COMMANDS:
            print(f"❌ Comando desconocido: {command_name}")
            return False
            
        try:
            command = COMMANDS[command_name]
            await self.client.write_gatt_char(COMMAND_CHAR_UUID, command)
            print(f"📤 Comando enviado: {command_name}")
            return True
        except Exception as e:
            print(f"❌ Error enviando comando {command_name}: {e}")
            return False
    
    async def take_photo(self):
        """Toma una foto (secuencia completa de enfoque y disparo)"""
        print("📸 Tomando foto...")
        
        # Secuencia: Enfocar -> Disparar -> Soltar disparo -> Soltar enfoque
        await self.send_command('focus_half_down')
        await asyncio.sleep(0.5)  # Tiempo para enfocar
        
        await self.send_command('shutter_full_down')
        await asyncio.sleep(0.2)  # Tiempo para el disparo
        
        await self.send_command('shutter_full_up')
        await self.send_command('focus_half_up')
        
        print("✅ Foto tomada")
    
    async def start_recording(self):
        """Inicia grabación de video"""
        print("🎥 Iniciando grabación...")
        await self.send_command('record_down')
        await asyncio.sleep(0.1)
        await self.send_command('record_up')
        print("✅ Grabación iniciada")
    
    async def stop_recording(self):
        """Detiene grabación de video"""
        print("⏹️ Deteniendo grabación...")
        await self.send_command('record_down')
        await asyncio.sleep(0.1)
        await self.send_command('record_up')
        print("✅ Grabación detenida")
    
    async def disconnect(self):
        """Desconecta de la cámara"""
        if self.client and self.client.is_connected:
            await self.client.disconnect()
            print("🔌 Desconectado de la cámara")

async def main():
    """Función principal de demostración"""
    remote = SonyCameraRemote()
    
    try:
        # Buscar cámara
        if not await remote.scan_for_camera():
            return
        
        # Conectar
        if not await remote.connect():
            return
        
        # Menú interactivo
        while True:
            print("\n" + "="*50)
            print("🎮 CONTROL REMOTO SONY ZVE10")
            print("="*50)
            print("1. 📸 Tomar foto")
            print("2. 🎥 Iniciar grabación")
            print("3. ⏹️ Detener grabación")
            print("4. 🔍 Buscar otra cámara")
            print("5. ❌ Salir")
            print("="*50)
            
            choice = input("Selecciona una opción (1-5): ").strip()
            
            if choice == '1':
                await remote.take_photo()
            elif choice == '2':
                await remote.start_recording()
            elif choice == '3':
                await remote.stop_recording()
            elif choice == '4':
                await remote.disconnect()
                if await remote.scan_for_camera():
                    await remote.connect()
            elif choice == '5':
                break
            else:
                print("❌ Opción inválida")
                
    except KeyboardInterrupt:
        print("\n🛑 Interrumpido por el usuario")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
    finally:
        await remote.disconnect()

if __name__ == "__main__":
    print("🚀 Iniciando control remoto Sony ZVE10...")
    print("📋 Asegúrate de que:")
    print("   - Tu cámara Sony ZVE10 esté encendida")
    print("   - El Bluetooth esté habilitado en la cámara")
    print("   - La cámara esté lista para emparejamiento")
    print()
    
    asyncio.run(main())
