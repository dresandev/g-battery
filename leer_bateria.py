"""Lee la bateria del Logitech G733 mediante HID++ (funcion 0x1F20, ADC)."""
import time
import hid

VID, USAGE_PAGE = 0x046D, 0xFF43
PIDS = (0x0AB5, 0x0AFE, 0x0B1F)  # revisiones del G733; solo 0AB5 esta probada
SW_ID = 0x0A


class SinRespuesta(Exception):
    pass


def pedir(dev, indice, funcion, *params, espera=2.0):
    cab = [0x11, 0xFF, indice, (funcion << 4) | SW_ID]
    msg = cab + list(params)
    if dev.write(bytes(msg + [0] * (20 - len(msg)))) < 0:
        raise OSError("no se pudo escribir en el receptor")
    fin = time.monotonic() + espera
    while time.monotonic() < fin:
        r = dev.read(64, 200)
        if not r or len(r) < 7 or r[0] != 0x11:
            continue
        if r[2] == 0xFF and r[3:5] == cab[2:4]:
            raise SinRespuesta(f"error HID++ 0x{r[5]:02x}")
        if r[2:4] == cab[2:4]:
            return r[4:]
    raise SinRespuesta("tiempo agotado")


def leer():
    """Devuelve (milivoltios, byte de estado)."""
    ruta = next((d["path"] for d in hid.enumerate(VID)
                 if d["product_id"] in PIDS and d["usage_page"] == USAGE_PAGE), None)
    if ruta is None:
        raise OSError("receptor no encontrado")
    dev = hid.device()
    dev.open_path(ruta)
    try:
        indice = pedir(dev, 0, 0, 0x1F, 0x20)[0]
        if not indice:
            raise SinRespuesta("el dispositivo no ofrece la funcion 0x1F20")
        r = pedir(dev, indice, 0)
        return (r[0] << 8) | r[1], r[2]
    finally:
        dev.close()


if __name__ == "__main__":
    mv, estado = leer()
    print(f"{mv} mV, estado 0x{estado:02x}")
