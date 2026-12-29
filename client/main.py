import sys
from pathlib import Path

import Fotos
import Ice

with Ice.Communicator(sys.argv) as communicator:
    editor = Fotos.EditorFotosPrx(communicator, "editor:tcp -h localhost -p 4063")

    filtro, ruta, valor = sys.argv[1:]
    entrada = Path(ruta)
    foto = entrada.read_bytes()

    if filtro == "desenfocar":
        resultado = editor.desenfocar(foto, int(valor))
    else:
        resultado = editor.marcadeagua(foto, valor)

    salida = entrada.with_stem(f"{entrada.stem}_{filtro}")
    salida.write_bytes(resultado)
    print(f"Listo: revisa {salida}")