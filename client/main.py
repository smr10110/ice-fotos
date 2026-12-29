import sys
from pathlib import Path

import Fotos
import Ice

with Ice.Communicator(["--Ice.MessageSizeMax=20480"]) as communicator:
    filtro, ruta, valor, ip = sys.argv[1:]
    editor = Fotos.EditorFotosPrx(communicator, f"editor:tcp -h {ip} -p 4063")

    entrada = Path(ruta)
    foto = entrada.read_bytes()

    if filtro == "desenfocar":
        resultado = editor.desenfocar(foto, int(valor))
    else:
        resultado = editor.marcadeagua(foto, valor)

    salida = entrada.with_stem(f"{entrada.stem}_{filtro}")
    salida.write_bytes(resultado)
    print(f"Listo: revisa {salida}")