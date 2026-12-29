import io

import Fotos
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def a_bytes(imagen, formato):
    salida = io.BytesIO()
    imagen.save(salida, format=formato)
    return salida.getvalue()


class EditorFotosI(Fotos.EditorFotos):
    def desenfocar(self, foto, intensidad, current):
        print(f"Desenfocando: {len(foto)} bytes, intensidad {intensidad}")

        imagen = Image.open(io.BytesIO(foto))
        borrosa = imagen.filter(ImageFilter.GaussianBlur(intensidad))
        return a_bytes(borrosa, imagen.format)

    def marcadeagua(self, foto, texto, current):
        print(f"Marca de agua: {len(foto)} bytes, texto '{texto}'")

        imagen = Image.open(io.BytesIO(foto))
        fuente = ImageFont.truetype("arial.ttf", imagen.width // 15)
        lapiz = ImageDraw.Draw(imagen)
        lapiz.text((20, 20), texto, font=fuente, fill="white", stroke_width=4, stroke_fill="black")
        return a_bytes(imagen, imagen.format)
