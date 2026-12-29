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
- Windows o Linux. En Linux, Ice se compila al instalarlo y tarda unos minutos. En Kali hizo falta esto antes:

```bash
sudo apt install g++ libssl-dev libbz2-dev
```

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
uv run main.py desenfocar imagenes/foto.png 10 localhost
uv run main.py marcadeagua imagenes/foto.png "Hola" localhost
```

Los cuatro datos son: filtro, foto, valor del filtro e IP del servidor.

El resultado aparece en los dos lados:

- **Servidor:** se abre en pantalla y queda en `server/resultados/`
- **Cliente:** queda junto a la foto original, por ejemplo `imagenes/foto_desenfocar.png`

`slice2py` genera la carpeta `Fotos/` a partir del contrato. Se ejecuta la primera vez y cada vez que cambia `Fotos.ice`.

## Usar dos computadores

Reemplaza `localhost` por la IP del computador que ejecuta el servidor. Los dos deben estar en la misma red:

```powershell
uv run main.py marcadeagua imagenes/foto.png "Hola" 192.168.1.17
```

La IP se obtiene con `ipconfig` en Windows o `ip a` en Linux.

## Límite

Ice rechaza por defecto los mensajes de más de 1 MB, así que las fotos deben pesar menos que eso.

## Fuente incluida

La marca de agua usa [DejaVu Sans](https://dejavu-fonts.github.io/), de licencia libre, incluida en `server/` para que funcione igual en Windows y en Linux.
