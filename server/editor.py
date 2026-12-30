import io
from pathlib import Path

import Fotos
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def abrir(foto):
    imagen = Image.open(io.BytesIO(foto))
    formato = imagen.format
    ImageOps.exif_transpose(imagen, in_place=True)
    # Pillow no puede filtrar paletas ni 1 bit, y PNG no admite CMYK
    if imagen.mode in ("P", "PA", "1", "CMYK"):
        imagen = imagen.convert("RGBA" if imagen.has_transparency_data else "RGB")
    return imagen, formato


def a_bytes(imagen, formato):
    salida = io.BytesIO()
    imagen.save(salida, format=formato)
    return salida.getvalue()


def mostrar(imagen, nombre):
    # Es solo una copia local: si falla, el cliente igual recibe su foto
    try:
        archivo = Path("resultados") / nombre
        archivo.parent.mkdir(exist_ok=True)
        imagen.save(archivo)
        imagen.show()
    except OSError as error:
        print(f"No se pudo guardar o mostrar la copia: {error}")


class EditorFotosI(Fotos.EditorFotos):
    def desenfocar(self, foto, intensidad, current):
        print(f"Desenfocando: {len(foto)} bytes, intensidad {intensidad}")

        imagen, formato = abrir(foto)
        borrosa = imagen.filter(ImageFilter.GaussianBlur(intensidad))
        mostrar(borrosa, "desenfocar.png")
        return a_bytes(borrosa, formato)

    def marcadeagua(self, foto, texto, current):
        print(f"Marca de agua: {len(foto)} bytes, texto '{texto}'")

        imagen, formato = abrir(foto)
        fuente = ImageFont.truetype("DejaVuSans.ttf", max(1, imagen.width // 15))
        lapiz = ImageDraw.Draw(imagen)
        lapiz.text((20, 20), texto, font=fuente, fill="white", stroke_width=4, stroke_fill="black")
        mostrar(imagen, "marcadeagua.png")
        return a_bytes(imagen, formato)
