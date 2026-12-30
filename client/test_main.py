import contextlib
import io
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import Fotos
import Ice

MAIN = str(Path(__file__).parent / "main.py")


class ClienteTest(unittest.TestCase):
    def setUp(self):
        carpeta = self.enterContext(tempfile.TemporaryDirectory())
        self.foto = Path(carpeta) / "foto.png"
        self.foto.write_bytes(b"original")
        # El servidor se reemplaza por un doble: no se usa la red
        self.servidor = mock.Mock()
        self.enterContext(
            mock.patch.object(Fotos, "EditorFotosPrx", return_value=self.servidor)
        )

    def ejecutar(self, *argumentos):
        salida = io.StringIO()
        with mock.patch("sys.argv", ["main.py", *map(str, argumentos)]):
            with contextlib.redirect_stdout(salida):
                runpy.run_path(MAIN, run_name="__main__")
        return salida.getvalue()

    def error(self, *argumentos):
        with self.assertRaises(SystemExit) as contexto:
            self.ejecutar(*argumentos)
        self.assertIsInstance(contexto.exception.code, str)
        self.assertEqual([self.foto], list(self.foto.parent.glob("foto*")))
        return contexto.exception.code

    def test_desenfocar(self):
        self.servidor.desenfocar.return_value = b"borrosa"
        self.assertIn("Listo", self.ejecutar("desenfocar", self.foto, 12, "localhost"))
        self.servidor.desenfocar.assert_called_once_with(b"original", 12)
        self.assertEqual(self.foto.with_stem("foto_desenfocar").read_bytes(), b"borrosa")

    def test_marcadeagua(self):
        self.servidor.marcadeagua.return_value = b"marcada"
        self.assertIn("Listo", self.ejecutar("marcadeagua", self.foto, "Hola", "localhost"))
        self.servidor.marcadeagua.assert_called_once_with(b"original", "Hola")
        self.assertEqual(self.foto.with_stem("foto_marcadeagua").read_bytes(), b"marcada")

    def test_filtro_inexistente(self):
        self.assertEqual(
            self.error("sepia", self.foto, 5, "localhost"),
            "Ese filtro no existe. Usa: desenfocar o marcadeagua",
        )

    def test_faltan_argumentos(self):
        self.assertIn("Uso:", self.error("desenfocar"))

    def test_foto_inexistente(self):
        self.assertIn("noexiste.png", self.error("desenfocar", "noexiste.png", 5, "localhost"))

    def test_intensidad_invalida(self):
        for valor in ("abc", 2**31):
            with self.subTest(valor=valor):
                self.assertIn("intensidad", self.error("desenfocar", self.foto, valor, "localhost"))

    def test_foto_demasiado_grande(self):
        self.foto.write_bytes(bytes(20 * 1024 * 1024))
        self.assertIn("20 MB", self.error("desenfocar", self.foto, 5, "localhost"))
        self.servidor.desenfocar.assert_not_called()

    def test_servidor_apagado(self):
        self.servidor.desenfocar.side_effect = Ice.ConnectionRefusedException("rechazada")
        self.assertIn("localhost", self.error("desenfocar", self.foto, 5, "localhost"))

    def test_servidor_no_puede_procesar(self):
        self.servidor.desenfocar.side_effect = Ice.UnknownException("detalle")
        self.assertIn("no pudo procesar", self.error("desenfocar", self.foto, 5, "localhost"))


if __name__ == "__main__":
    unittest.main()
