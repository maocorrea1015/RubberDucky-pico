import board
import digitalio
import storage
import usb_hid
import time

# ========== CONFIGURACIÓN INICIAL ==========
print("\n" + "="*50)
print("🦆 BOOT - RUBBER DUCKY CASERO")
print("="*50)

# Configurar pin para modo configuración
try:
    config_pin = digitalio.DigitalInOut(board.GP0)
    config_pin.direction = digitalio.Direction.INPUT
    config_pin.pull = digitalio.Pull.UP
    modo_config = not config_pin.value  # True si está en GND
except:
    modo_config = False

# Si estamos en modo configuración, habilitar almacenamiento
if modo_config:
    print("⚙️  MODO CONFIGURACIÓN: Almacenamiento habilitado")
    storage.remount("/", readonly=False)
else:
    print("🎯 MODO PAYLOAD: Ejecutando code.py")
    # Asegurar que HID está habilitado;
    usb_hid.enable((usb_hid.Device.KEYBOARD,))