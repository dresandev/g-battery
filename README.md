# G Battery

Muestra la batería de los audífonos **Logitech G733** en la bandeja de Windows, sin necesidad de G HUB.

- Icono monocromático que se rellena según la carga y se adapta al tema claro u oscuro.
- Porcentaje al pasar el ratón por encima.
- Aviso al bajar al 20 %.
- Inicio con Windows opcional.

## Instalar

1. Descarga **GBattery-Setup.exe** desde la [última versión](../../releases/latest).
2. Ábrelo y sigue los pasos. No necesita permisos de administrador ni tener Python.

El instalador no está firmado, así que Windows SmartScreen puede mostrar un aviso. Si confías en la descarga, pulsa **Más información > Ejecutar de todas formas**.

Si no ves el icono junto al reloj, búscalo en la flecha **^** y arrástralo a la barra.

Para actualizar, cierra la app (clic derecho > **Salir**) y ejecuta el instalador nuevo. Para quitarla, usa **Configuración > Aplicaciones**.

## Limitaciones

- El porcentaje es una estimación a partir del voltaje y puede variar unos puntos. Mientras carga, sale más alto que el real.
- Probado en Windows 11 de 64 bits con el receptor `046D:0AB5`. Las revisiones `0AFE` y `0B1F` están incluidas, pero sin probar.

## Ejecutar o compilar desde el código

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pythonw g_battery.pyw
```

Para crear el instalador hace falta [Inno Setup 6](https://jrsoftware.org/isinfo.php):

```powershell
.venv\Scripts\pip install pyinstaller
.venv\Scripts\pyinstaller --noconfirm --clean --windowed --onedir --name GBattery --icon icono.ico g_battery.pyw
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" instalador.iss
```

## Licencia

Copyright (C) 2026 Dresan. Distribuido bajo la [GPL-3.0](LICENSE).

---

Proyecto independiente, sin relación con Logitech. Logitech y G733 son marcas de Logitech.
