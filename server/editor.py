import io
from pathlib import Path

import Fotos
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def a_bytes(imagen, formato):
    salida = io.BytesIO()
    imagen.save(salida, format=formato)
    return salida.getvalue()


def mostrar(imagen, nombre):
    archivo = Path("resultados") / nombre
    archivo.parent.mkdir(exist_ok=True)
    imagen.save(archivo)
    imagen.show()


class EditorFotosI(Fotos.EditorFotos):
    def desenfocar(self, foto, intensidad, current):
        print(f"Desenfocando: {len(foto)} bytes, intensidad {intensidad}")

        imagen = Image.open(io.BytesIO(foto))
        ImageOps.exif_transpose(imagen, in_place=True)
        borrosa = imagen.filter(ImageFilter.GaussianBlur(intensidad))
        mostrar(borrosa, "desenfocar.png")
        return a_bytes(borrosa, imagen.format)

    def marcadeagua(self, foto, texto, current):
        print(f"Marca de agua: {len(foto)} bytes, texto '{texto}'")

        imagen = Image.open(io.BytesIO(foto))
        ImageOps.exif_transpose(imagen, in_place=True)
        fuente = ImageFont.truetype("DejaVuSans.ttf", imagen.width // 15)
        lapiz = ImageDraw.Draw(imagen)
        lapiz.text((20, 20), texto, font=fuente, fill="white", stroke_width=4, stroke_fill="black")
        mostrar(imagen, "marcadeagua.png")
        return a_bytes(imagen, imagen.format)
