import time
import board
import digitalio
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keycode import Keycode
import os

# ========== CONFIGURACIÓN ==========
ARCHIVO_PAYLOAD = "payload.dd"
PIN_MODALIDAD = board.GP0  # Pin para modo configuración
TIEMPO_ESPERA_INICIAL = 1  # Segundos antes de empezar

# ========== INICIALIZAR TECLADO ==========
print("\n" + "="*50)
print("🎬 RUBBER DUCKY DESDE CERO")
print("="*50)

# Esperar un momento
time.sleep(TIEMPO_ESPERA_INICIAL)

# Inicializar teclado HID
try:
    keyboard = Keyboard(usb_hid.devices)
    layout = KeyboardLayoutUS(keyboard)
    print("✅ Teclado HID inicializado")
except Exception as e:
    print(f"❌ Error con teclado: {e}")
    keyboard = None
    layout = None

# ========== VERIFICAR MODO ==========
def modo_configuracion():
    """Verificar si estamos en modo configuración (GP0 a GND)"""
    try:
        pin = digitalio.DigitalInOut(PIN_MODALIDAD)
        pin.direction = digitalio.Direction.INPUT
        pin.pull = digitalio.Pull.UP
        return not pin.value  # True si está en GND
    except:
        return False

# ========== MAPA DE TECLAS DUCKY ==========
TECLAS_DUCKY = {
    # Teclas especiales
    'ENTER': Keycode.ENTER,
    'GUI': Keycode.GUI,  # Windows/Command
    'WINDOWS': Keycode.GUI,
    'COMMAND': Keycode.GUI,
    'MENU': Keycode.ALT,
    'APP': Keycode.APPLICATION,
    'SHIFT': Keycode.SHIFT,
    'ALT': Keycode.ALT,
    'CONTROL': Keycode.CONTROL,
    'CTRL': Keycode.CONTROL,
    
    # Flechas
    'UP': Keycode.UP_ARROW,
    'DOWN': Keycode.DOWN_ARROW,
    'LEFT': Keycode.LEFT_ARROW,
    'RIGHT': Keycode.RIGHT_ARROW,
    
    # Teclas función
    'F1': Keycode.F1, 'F2': Keycode.F2, 'F3': Keycode.F3, 'F4': Keycode.F4,
    'F5': Keycode.F5, 'F6': Keycode.F6, 'F7': Keycode.F7, 'F8': Keycode.F8,
    'F9': Keycode.F9, 'F10': Keycode.F10, 'F11': Keycode.F11, 'F12': Keycode.F12,
    
    # Teclas navegación
    'HOME': Keycode.HOME,
    'END': Keycode.END,
    'INSERT': Keycode.INSERT,
    'DELETE': Keycode.DELETE,
    'PAGEUP': Keycode.PAGE_UP,
    'PAGEDOWN': Keycode.PAGE_DOWN,
    'ESC': Keycode.ESCAPE,
    'ESCAPE': Keycode.ESCAPE,
    'TAB': Keycode.TAB,
    'CAPSLOCK': Keycode.CAPS_LOCK,
    'PRINTSCREEN': Keycode.PRINT_SCREEN,
    'SCROLLLOCK': Keycode.SCROLL_LOCK,
    'PAUSE': Keycode.PAUSE,
    'BREAK': Keycode.PAUSE,
    
    # Teclas especiales
    'SPACE': Keycode.SPACE,
    'BACKSPACE': Keycode.BACKSPACE,
    'NUMLOCK': Keycode.KEYPAD_NUMLOCK,
}

# ========== FUNCIONES PRINCIPALES ==========
def leer_payload():
    """Leer y parsear archivo .dd"""
    comandos = []
    
    if ARCHIVO_PAYLOAD not in os.listdir('/'):
        print(f"⚠️ Archivo {ARCHIVO_PAYLOAD} no encontrado")
        return comandos
    
    try:
        with open(ARCHIVO_PAYLOAD, 'r') as f:
            for num_linea, linea in enumerate(f, 1):
                linea = linea.strip()
                
                # Ignorar líneas vacías y comentarios
                if not linea or linea.startswith('REM') or linea.startswith('#'):
                    continue
                
                # Separar comando y parámetro
                partes = linea.split(' ', 1)
                comando = partes[0].upper()
                
                if len(partes) > 1:
                    parametro = partes[1]
                else:
                    parametro = ""
                
                comandos.append({
                    'linea': num_linea,
                    'comando': comando,
                    'parametro': parametro,
                    'original': linea
                })
        
        print(f"📄 {len(comandos)} comandos cargados de {ARCHIVO_PAYLOAD}")
        
    except Exception as e:
        print(f"❌ Error leyendo {ARCHIVO_PAYLOAD}: {e}")
    
    return comandos

def ejecutar_comando(comando_info):
    """Ejecutar un solo comando Ducky"""
    comando = comando_info['comando']
    parametro = comando_info['parametro']
    linea = comando_info['linea']
    
    print(f"[{linea:03d}] {comando} {parametro}")
    
    try:
        # COMANDO: DELAY
        if comando == 'DELAY':
            tiempo_ms = int(parametro)
            tiempo_seg = tiempo_ms / 1000.0
            time.sleep(tiempo_seg)
            return True
            
        # COMANDO: DEFAULT_DELAY
        elif comando == 'DEFAULT_DELAY':
            # Guardar para uso futuro si quieres
            return True
            
        # COMANDO: STRING
        elif comando == 'STRING':
            if layout and keyboard:
                layout.write(parametro)
            else:
                print(f"   Texto: {parametro}")
            return True
            
        # COMANDO: Tecla simple (ENTER, TAB, etc)
        elif comando in TECLAS_DUCKY:
            if keyboard:
                keyboard.press(TECLAS_DUCKY[comando])
                time.sleep(0.05)
                keyboard.release_all()
            return True
            
        # COMANDO: Combinaciones (GUI r, CTRL ALT DELETE)
        elif '+' in comando or ' ' in comando:
            # Procesar combinaciones
            if keyboard:
                teclas = []
                
                # Manejar tanto '+' como espacios
                if '+' in comando:
                    partes = comando.split('+')
                else:
                    partes = comando.split(' ')
                
                for tecla in partes:
                    tecla = tecla.strip().upper()
                    if tecla in TECLAS_DUCKY:
                        teclas.append(TECLAS_DUCKY[tecla])
                    elif tecla == 'DELETE':  # Caso especial CTRL ALT DELETE
                        teclas.append(Keycode.DELETE)
                
                # Presionar todas las teclas
                for tecla in teclas:
                    keyboard.press(tecla)
                    time.sleep(0.01)
                
                time.sleep(0.1)
                keyboard.release_all()
            return True
            
        else:
            print(f"⚠️ Comando no reconocido: {comando}")
            return False
            
    except Exception as e:
        print(f"❌ Error ejecutando {comando}: {e}")
        return False

def ejecutar_payload():
    """Ejecutar todos los comandos del payload"""
    print("\n🚀 INICIANDO PAYLOAD...")
    print("="*50)
    
    comandos = leer_payload()
    
    if not comandos:
        print("📝 Creando payload.dd de ejemplo...")
        crear_ejemplo()
        comandos = leer_payload()
    
    exitos = 0
    total = len(comandos)
    
    for i, cmd in enumerate(comandos, 1):
        if ejecutar_comando(cmd):
            exitos += 1
    
    print("\n" + "="*50)
    print(f"✅ COMPLETADO: {exitos}/{total} comandos")
    if exitos == total:
        print("🎉 ¡Payload ejecutado exitosamente!")
    else:
        print("⚠️ Algunos comandos fallaron")
    print("🔌 Desconecta y reconecta para repetir")

def crear_ejemplo():
    """Crear archivo payload.dd de ejemplo"""
    ejemplo = """REM ===========================================
REM RUBBER DUCKY - PAYLOAD DE EJEMPLO
REM ===========================================
REM Espera 2 segundos
DELAY 2000

REM Abrir ejecutar (Windows + R)
GUI r
DELAY 1000

REM Abrir notepad
STRING notepad
ENTER
DELAY 1500

REM Escribir mensaje
STRING ¡Hola! Este es mi Rubber Ducky casero.
ENTER
STRING Creado desde cero con CircuitPython.
ENTER
STRING Fecha: 2024
ENTER
DELAY 2000

REM Cerrar notepad
ALT F4
DELAY 500
LEFT
ENTER

REM Fin del payload
REM ==========================================="""
    
    try:
        with open(ARCHIVO_PAYLOAD, 'w') as f:
            f.write(ejemplo)
        print(f"✅ {ARCHIVO_PAYLOAD} de ejemplo creado")
    except Exception as e:
        print(f"❌ Error creando ejemplo: {e}")

# ========== PROGRAMA PRINCIPAL ==========
def main():
    """Función principal"""
    # Verificar modo configuración
    if modo_configuracion():
        print("⚙️  MODO CONFIGURACIÓN ACTIVADO")
        print("📝 Edita payload.dd y reinicia sin puente")
        print("🔌 Pin GP0 conectado a GND")
        return
    
    print("🎯 MODO PAYLOAD ACTIVADO")
    print(f"📂 Buscando: {ARCHIVO_PAYLOAD}")
    
    # Ejecutar payload automáticamente
    ejecutar_payload()
    
    # Mantener encendido
    print("\n💡 Dispositivo listo para usar de nuevo")
    print("   Desconecta y vuelve a conectar para repetir")

# ========== EJECUCIÓN ==========
if __name__ == "__main__":
    main()
    
    # Loop infinito para mantener el dispositivo activo
    while True:
        time.sleep(1)