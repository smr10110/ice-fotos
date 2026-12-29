# ice-fotos

Editor de fotos distribuido con [ZeroC Ice](https://zeroc.com/ice) y Python. El cliente envía una foto, el servidor le aplica un filtro y la devuelve.

| Filtro | Qué recibe | Qué hace |
|---|---|---|
| `desenfocar` | Una foto y una intensidad | Desenfoca la foto |
| `marcadeagua` | Una foto y un texto | Escribe el texto sobre la foto |

## Estructura

```
slice/Fotos.ice     Contrato: lo que se le puede pedir al servidor
server/editor.py    Lógica de los filtros
server/main.py      Publica el servidor en el puerto 4063
client/main.py      Envía la foto y guarda el resultado
client/imagenes/    Fotos de prueba
```

## Requisitos

- [uv](https://docs.astral.sh/uv/getting-started/installation/), que instala Python y las librerías
- Windows en el servidor, porque la marca de agua usa la fuente Arial

## Cómo ejecutarlo

### 1. Servidor

```powershell
cd server
uv run slice2py ../slice/Fotos.ice
uv run main.py
```

### 2. Cliente

En otra terminal:

```powershell
cd client
uv run slice2py ../slice/Fotos.ice
uv run main.py desenfocar imagenes/foto.png 10
uv run main.py marcadeagua imagenes/foto.png "Hola"
```

El resultado queda junto a la foto original, por ejemplo `imagenes/foto_desenfocar.png`.

`slice2py` genera la carpeta `Fotos/` a partir del contrato. Se ejecuta la primera vez y cada vez que cambia `Fotos.ice`.

## Usar dos computadores

En `client/main.py`, cambia `localhost` por la IP del computador que ejecuta el servidor. Los dos deben estar en la misma red.

## Límite

Ice rechaza por defecto los mensajes de más de 1 MB, así que las fotos deben pesar menos que eso.
