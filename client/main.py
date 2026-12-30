import sys
from pathlib import Path

import Fotos
import Ice

# 20 MB, menos un margen para los demás datos del mensaje
LIMITE = 20 * 1024 * 1024 - 64 * 1024

if len(sys.argv) != 5:
    sys.exit("Uso: uv run main.py <desenfocar|marcadeagua> <foto> <valor> <ip>")

filtro, ruta, valor, ip = sys.argv[1:]

if filtro not in ("desenfocar", "marcadeagua"):
    sys.exit("Ese filtro no existe. Usa: desenfocar o marcadeagua")

if filtro == "desenfocar":
    try:
        valor = int(valor)
    except ValueError:
        sys.exit("La intensidad debe ser un número entero")
    if abs(valor) >= 2**31:
        sys.exit("La intensidad es demasiado grande")

entrada = Path(ruta)
try:
    foto = entrada.read_bytes()
except OSError as error:
    sys.exit(f"No se pudo leer la foto {entrada}: {error.strerror}")

if len(foto) > LIMITE:
    sys.exit("La foto es demasiado grande: el máximo es 20 MB")

try:
    with Ice.Communicator(["--Ice.MessageSizeMax=20480"]) as communicator:
        editor = Fotos.EditorFotosPrx(communicator, f"editor:tcp -h {ip} -p 4063")

        if filtro == "desenfocar":
            resultado = editor.desenfocar(foto, valor)
        else:
            resultado = editor.marcadeagua(foto, valor)
except Ice.UnknownException as error:
    sys.exit(f"El servidor no pudo procesar la foto: {error}")
except Ice.LocalException as error:
    sys.exit(f"Falló la comunicación con el servidor en {ip}: {error}")

salida = entrada.with_stem(f"{entrada.stem}_{filtro}")
salida.write_bytes(resultado)
print(f"Listo: revisa {salida}")
