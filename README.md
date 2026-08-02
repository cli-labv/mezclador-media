# Mezclador Media

Empareja de forma ordenada los archivos de **dos carpetas** (una con puras imágenes, otra con puras músicas) y **mueve** cada par imagen + música a una subcarpeta de una carpeta de salida. Cada imagen se usa con una música distinta (emparejamiento 1:1 único, en orden alfabético).

## Requisitos (host)

- Python 3.8+.
- Conexión a internet **solo la primera vez** (para preparar el entorno aislado).

## Entorno aislado (no toca tu sistema)

El proyecto **no instala nada en tu Python**. En la primera ejecución, `start.sh`
crea un venv interno `.venv/` e instala ahí la única dependencia de terceros
(`simple-term-menu`, para el menú interactivo); el cache de pip también queda
dentro del proyecto (`.cache/pip`). Las siguientes ejecuciones reutilizan el venv
ya creado → arranque inmediato.

- Si borras `.venv/` y `.cache/`, la próxima ejecución lo reconstruye.
- Si ejecutas `python3 main.py` directamente (sin el venv), el menú cae a una
  implementación propia con `termios` — nunca se rompe por falta del paquete.

## Uso

```bash
./start.sh
```

Menú interactivo con **flechas ↑/↓ + Enter** (renderizado con `simple-term-menu`):

1. Procesar mezcla
2. Ver estado de carpetas
3. Salir

> Si la terminal no es interactiva, se pide un número en lugar de las flechas.

### Modo directo (sin menú)

```bash
./start.sh --imagenes /ruta/imagenes --musicas /ruta/musicas --salida /ruta/salida
./start.sh --imagenes input/imagenes --musicas input/musicas --salida output --si
./start.sh --imagenes A --musicas B --salida C --modo musica --si
```

- `--si` omite la confirmación (útil para scripts).
- `--modo` elige el nombrado de las subcarpetas: `imagen` (por defecto) | `musica` | `numerado`. Sin este flag, el menú te lo pregunta.

## Cómo funciona

- Escanea la carpeta de imágenes y la de músicas (solo archivos directos, orden alfabético).
- Empareja imagen[i] ↔ música[i] hasta el mínimo de ambas.
- Crea en la salida una subcarpeta por par: `01_...`, `02_...` (números con padding).
- **Mueve** la imagen y la música a su subcarpeta (los originales salen de sus carpetas).

## Nombrado de las subcarpetas de salida

Puedes elegir el modo:

| Modo | Formato | Ejemplo (foto.png + cancion.mp3) |
|------|---------|----------------------------------|
| `imagen` (default) | `{NN:02d}_{imagen}` | `01_foto` |
| `musica` | `{NN:02d}_{musica}` | `01_cancion` |
| `numerado` | `{NN:02d}` | `01` |

Dentro de cada subcarpeta los archivos conservan su nombre original.

## Cantidades distintas

Si hay más imágenes que músicas (o al revés), solo se emparejan hasta el número menor. Los sobrantes **no se mueven** y el resumen lo indica claramente:

```
⚠️ 2 música(s) más que imágenes → quedaron en input/musicas
```

## Extensiones válidas

- **Imagen:** `jpg jpeg png gif webp bmp tiff tif svg heic avif`
- **Música:** `mp3 wav m4a aac flac ogg opus wma aiff`

## Seguridad

- Nunca sobreescribe: si una subcarpeta de salida ya existe, ese par se salta y se avisa.
- Solo se escribe dentro de la carpeta de salida que elijas.

## Documentación

- `docs/codigraf/` — code graph del proyecto (00 índice, 01 design, 02 tasks, 03 aspects, 04 estado, 05 pruebas).
