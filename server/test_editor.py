import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

import editor

FUENTE = Path(__file__).parent / "DejaVuSans.ttf"


def foto(modo, formato, tamano=(60, 40)):
    salida = io.BytesIO()
    Image.effect_noise(tamano, 60).convert("RGB").convert(modo).save(salida, formato)
    return salida.getvalue()


class EditorFotosTest(unittest.TestCase):
    def setUp(self):
        # Los resultados van a una carpeta temporal y no se abre ninguna ventana
        carpeta = self.enterContext(tempfile.TemporaryDirectory())
        shutil.copy(FUENTE, carpeta)
        self.enterContext(contextlib.chdir(carpeta))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(mock.patch.object(Image.Image, "show"))
        self.editor = editor.EditorFotosI()

    def comprobar(self, original, resultado):
        antes = Image.open(io.BytesIO(original))
        despues = Image.open(io.BytesIO(resultado))
        despues.load()
        self.assertEqual(despues.format, antes.format)
        self.assertEqual(despues.size, antes.size)
        self.assertNotEqual(
            despues.convert("RGB").tobytes(), antes.convert("RGB").tobytes()
        )

    def test_formatos(self):
        casos = [
            ("RGB", "PNG"),
            ("RGBA", "PNG"),
            ("L", "PNG"),
            ("P", "PNG"),
            ("1", "PNG"),
            ("P", "GIF"),
            ("RGB", "JPEG"),
            ("CMYK", "JPEG"),
        ]
        for modo, formato in casos:
            original = foto(modo, formato)
            with self.subTest(filtro="desenfocar", modo=modo, formato=formato):
                self.comprobar(original, self.editor.desenfocar(original, 5, None))
                self.assertTrue(Path("resultados/desenfocar.png").exists())
            with self.subTest(filtro="marcadeagua", modo=modo, formato=formato):
                self.comprobar(original, self.editor.marcadeagua(original, "Hola", None))
                self.assertTrue(Path("resultados/marcadeagua.png").exists())

    def test_conserva_la_transparencia_de_la_paleta(self):
        imagen = Image.new("P", (60, 40), 0)
        imagen.putpalette([255, 0, 0, 0, 0, 255])
        salida = io.BytesIO()
        imagen.save(salida, "PNG", transparency=0)
        resultado = self.editor.desenfocar(salida.getvalue(), 2, None)
        pixel = Image.open(io.BytesIO(resultado)).convert("RGBA").getpixel((30, 20))
        self.assertEqual(pixel[3], 0)

    def test_marca_de_agua_en_foto_muy_pequena(self):
        # El texto empieza en (20, 20): no se ve, pero la foto debe volver sana
        original = foto("RGB", "PNG", (10, 10))
        resultado = self.editor.marcadeagua(original, "Hola", None)
        self.assertEqual(Image.open(io.BytesIO(resultado)).size, (10, 10))

    def test_responde_aunque_no_se_pueda_guardar_la_copia(self):
        Path("resultados").write_text("ocupa el lugar de la carpeta")
        original = foto("RGB", "PNG")
        self.comprobar(original, self.editor.desenfocar(original, 5, None))


if __name__ == "__main__":
    unittest.main()
