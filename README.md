# 🖼️ ice-fotos

Editor de fotos distribuido con [ZeroC Ice](https://zeroc.com/ice) y Python. El cliente envía una foto, el servidor le aplica un filtro y la devuelve.

| Filtro | Qué recibe | Qué hace |
|---|---|---|
| `desenfocar` | Una foto y una intensidad | Desenfoca la foto |
| `marcadeagua` | Una foto y un texto | Escribe el texto sobre la foto |

## 🏗️ Arquitectura

![Arquitectura: el cliente envía la foto y el valor del filtro por ZeroC Ice, y el servidor devuelve la foto editada](docs/arquitectura.png)

- **Contrato (`Fotos.ice`)**: define qué se le puede pedir al servidor.
- **Cliente**: pide el trabajo. Llama al proxy `EditorFotosPrx` como si fuera un objeto local.
- **Servidor**: hace el trabajo. `EditorFotosI` implementa los filtros con Pillow.
- **Ice**: lleva la llamada y la respuesta por la red.

## 📋 Requisitos

- [uv](https://docs.astral.sh/uv/getting-started/installation/), que instala Python y las librerías
- Windows o Linux

En Linux, Ice se compila al instalarlo y tarda unos minutos. En Kali hizo falta esto antes:

```bash
sudo apt install g++ libssl-dev libbz2-dev
```

### Linux con OpenSSL 4

Ice 3.8.3 no compila con OpenSSL 4: la instalación falla con un error en `SSLUtil.cpp`. Revisa tu versión con `openssl version`. Si es la 4, clona el proyecto y, antes de generar el código de Ice, instala las librerías así desde la raíz:

```bash
export CFLAGS="-O0 -g0 -fno-lto -fpermissive"
export CXXFLAGS="$CFLAGS"
(cd server && uv sync)
(cd client && uv sync)
```

`-fpermissive` convierte ese error en una advertencia y las demás opciones aceleran la compilación. Es una solución temporal, hasta que Ice sea compatible con OpenSSL 4. Se probó con Ice 3.8.3 y OpenSSL 4.1.1.

## 🚀 Instalación

```bash
git clone https://github.com/smr10110/ice-fotos.git
cd ice-fotos
```

Genera el código de Ice a partir del contrato, en los dos lados:

```bash
cd server
uv run slice2py ../slice/Fotos.ice
cd ../client
uv run slice2py ../slice/Fotos.ice
```

## ▶️ Ejecución

### Servidor

Desde la carpeta `server`:

```bash
uv run main.py
```

Deberías ver:

```
Servidor de fotos listo en el puerto 4063...
```

### Cliente

En otra terminal, desde la carpeta `client`:

```bash
uv run main.py desenfocar imagenes/1.png 12 localhost
uv run main.py marcadeagua imagenes/1.png "Hola mundo" localhost
```

Los cuatro datos son: filtro, foto, valor del filtro e IP del servidor.

El resultado aparece en los dos lados:

- **Servidor:** se abre en pantalla y queda en `server/resultados/`
- **Cliente:** queda junto a la foto original, por ejemplo `imagenes/1_desenfocar.png`

Para usar tus fotos, cópialas en `client/imagenes/`. Pueden pesar hasta 20 MB y no se suben al repositorio.

## 🧪 Pruebas

Después de generar el código de Ice, ejecuta esto en `server` y en `client`:

```bash
uv run python -m unittest
```

No usan la red ni abren ventanas.

## 🌐 Dos computadores

1. Enciende el servidor en uno de ellos.
2. Busca su IP con `ipconfig` en Windows o `ip a` en Linux.
3. En el otro, usa esa IP en lugar de `localhost`:

```bash
uv run main.py marcadeagua imagenes/1.png "Hola mundo" 192.168.1.17
```

Los dos deben estar en la misma red. Se probó entre Windows y Kali Linux, en ambos sentidos.

## 📁 Estructura del proyecto

```
ice-fotos/
├── slice/
│   └── Fotos.ice          # Contrato
├── server/
│   ├── main.py            # Publica el servidor en el puerto 4063
│   ├── editor.py          # Lógica de los filtros
│   ├── test_editor.py     # Pruebas de los filtros
│   └── DejaVuSans.ttf     # Fuente de la marca de agua
├── client/
│   ├── main.py            # Envía la foto y guarda el resultado
│   ├── test_main.py       # Pruebas del cliente
│   └── imagenes/          # Fotos para probar
└── docs/
    └── arquitectura.png
```

La carpeta `Fotos/` que aparece en `server` y `client` la genera `slice2py`.

## 🛠️ Agregar un filtro

1. Agrega la operación en `slice/Fotos.ice`.
2. Ejecuta `slice2py` de nuevo en `server` y en `client`.
3. Escribe el método en `server/editor.py`.
4. Agrega la opción en `client/main.py`.
5. Reinicia el servidor.

## 📝 Notas

- Ice acepta mensajes de hasta 1 MB por defecto. Aquí el límite se subió a 20 MB con `Ice.MessageSizeMax`, en el cliente y en el servidor.
- La marca de agua usa [DejaVu Sans](https://dejavu-fonts.github.io/), de licencia libre, incluida para que funcione igual en Windows y en Linux.
