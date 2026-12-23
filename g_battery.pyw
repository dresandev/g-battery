"""Icono en la bandeja de Windows con la bateria del Logitech G733."""
import ctypes
import sys
import threading
import winreg
from pathlib import Path

import pystray
from PIL import Image, ImageDraw

from leer_bateria import SinRespuesta, leer

NOMBRE = "G Battery"
INTERVALO = 120  # segundos entre lecturas
AVISO = 20       # % para avisar de bateria baja
REARME = 30      # % a partir del cual se puede volver a avisar
CLAVE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
CLAVE_TEMA = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"

# Curva de descarga aproximada (mV, %); se interpola entre puntos.
CURVA = [(3500, 0), (3579, 2), (3646, 5), (3671, 10), (3717, 20), (3751, 30),
         (3778, 40), (3811, 50), (3859, 60), (3922, 70), (3989, 80),
         (4067, 90), (4186, 100)]


def porcentaje(mv):
    if mv <= CURVA[0][0]:
        return 0
    for (v0, p0), (v1, p1) in zip(CURVA, CURVA[1:]):
        if mv <= v1:
            return round(p0 + (p1 - p0) * (mv - v0) / (v1 - v0))
    return 100


def barra_clara():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLAVE_TEMA) as k:
            return winreg.QueryValueEx(k, "SystemUsesLightTheme")[0] == 1
    except FileNotFoundError:
        return False


def dibujar(pct, cargando=False, claro=None):
    """Bateria monocroma estilo iOS; el relleno es proporcional a la carga.

    Cargando: mas corta, con un rayo a la derecha. pct None (apagados): vacia, tenue y tachada.
    Se dibuja a 256 px: 16 unidades equivalen a 1 px del icono de 16 px.
    """
    if claro is None:
        claro = barra_clara()
    rgb = (0, 0, 0) if claro else (255, 255, 255)
    tinta, tenue, nada = rgb + (255,), rgb + (150,), (0, 0, 0, 0)
    img = Image.new("RGBA", (256, 256), nada)
    d = ImageDraw.Draw(img)

    cuerpo = 176 if cargando else 224
    d.rounded_rectangle((0, 48, cuerpo - 1, 191), 44, outline=tenue, width=16)
    if cargando:
        d.polygon([(232, 40), (182, 130), (212, 130), (200, 200), (255, 104),
                   (224, 104)], fill=tinta)
    else:
        d.rounded_rectangle((236, 96, 251, 143), 7, fill=tenue)
    if pct is None:
        linea = (48, 224, 176, 16)
        d.line(linea, fill=nada, width=56)
        d.line(linea, fill=tenue, width=20)
    else:
        ancho = max(16, round((cuerpo - 64) * pct / 100))
        d.rounded_rectangle((32, 80, 31 + ancho, 159), min(18, ancho // 2),
                            fill=tinta)
    return img.resize((64, 64), Image.Resampling.BOX)


def comando():
    if getattr(sys, "frozen", False):  # version instalada (.exe)
        return f'"{sys.executable}"'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    return f'"{pythonw}" "{Path(__file__).resolve()}"'


def inicia_con_windows():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLAVE_RUN) as k:
            return winreg.QueryValueEx(k, NOMBRE)[0] == comando()
    except FileNotFoundError:
        return False


def poner_inicio(activo):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, CLAVE_RUN) as k:
        if activo:
            winreg.SetValueEx(k, NOMBRE, 0, winreg.REG_SZ, comando())
        else:
            try:
                winreg.DeleteValue(k, NOMBRE)
            except FileNotFoundError:
                pass


class App:
    def __init__(self):
        self.despertar = threading.Event()
        self.salir = False
        self.avisado = False
        self.icono = pystray.Icon(
            "g_battery", dibujar(None), f"{NOMBRE}: leyendo…",
            pystray.Menu(
                pystray.MenuItem("Actualizar ahora", self.actualizar, default=True),
                pystray.MenuItem("Iniciar con Windows",
                                 lambda icono, item: poner_inicio(not item.checked),
                                 checked=lambda item: inicia_con_windows()),
                pystray.MenuItem("Salir", self.cerrar)))

    def actualizar(self, *_):
        self.despertar.set()

    def cerrar(self, *_):
        self.salir = True
        self.despertar.set()
        self.icono.stop()

    def refrescar(self):
        try:
            mv, estado = leer()
        except SinRespuesta:
            self.mostrar(None, "G733: apagados o sin respuesta")
            return
        except (OSError, ValueError):
            self.mostrar(None, "G733: receptor no disponible")
            return
        pct, cargando = porcentaje(mv), bool(estado & 0x02)
        if cargando:
            self.mostrar(pct, f"G733: cargando, ~{pct} % ({mv} mV)", True)
        else:
            self.mostrar(pct, f"G733: {pct} % ({mv} mV)")
        if cargando or pct >= REARME:
            self.avisado = False
        elif pct <= AVISO and not self.avisado:
            self.avisado = True
            self.icono.notify(f"Queda un {pct} %. Conecta el cable.",
                              "Batería baja en los G733")

    def mostrar(self, pct, titulo, cargando=False):
        self.icono.icon = dibujar(pct, cargando)
        self.icono.title = titulo

    def bucle(self, icono):
        icono.visible = True
        while not self.salir:
            self.despertar.clear()
            try:
                self.refrescar()
            except Exception as e:  # un fallo puntual no debe parar el icono
                icono.title = f"{NOMBRE}: error ({type(e).__name__})"
            if not self.salir:
                self.despertar.wait(INTERVALO)

    def ejecutar(self):
        self.icono.run(setup=self.bucle)


if __name__ == "__main__":
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    mutex = k32.CreateMutexW(None, False, "Local\\g_battery_g733")
    if ctypes.get_last_error() != 183:  # 183 = ya hay otra copia abierta
        App().ejecutar()
