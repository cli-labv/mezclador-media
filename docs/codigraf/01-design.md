# 01 — DESIGN (Qué construir)

> Primera parte del code graph. Define la arquitectura, módulos, contratos y tipos de datos. **No contiene tareas ni código.**

---

## 1.1 Visión general

Herramienta pequeña en Python que mezcla de forma **ordenada** dos carpetas de entrada:

- **Carpeta A**: puras imágenes.
- **Carpeta B**: puras músicas.

Cada imagen se empareja con una música (emparejamiento **1:1 único**: ninguna imagen ni música se repite) y el par se **mueve** (no se copia) a una subcarpeta de una tercera carpeta de salida, numerada y con el nombre de ambos archivos para que el par sea evidente.

**Regla de cantidades distintas:** si el número de imágenes ≠ número de músicas, solo se emparejan los primeros `min(N_img, N_mus)` en orden; los sobrantes **NO se mueven** (quedan en su carpeta de origen) y el resumen final lo reporta explícitamente ("más músicas que imágenes" o "más imágenes que músicas").

## 1.2 Stack y estado del sistema

| Capa | Tecnología | Nota |
|------|-----------|------|
| Lenguaje | Python 3 (stdlib) | `pathlib`, `shutil`, `argparse` — sin dependencias externas para la lógica |
| Interfaz | Menú interactivo en terminal (flechas ↑/↓ + Enter) | Usa `simple-term-menu` (paquete de terceros) instalado SOLO en el venv interno; fallback propio con `termios` si falta |
| Entrada | `./start.sh` | Valida Python, prepara el venv aislado (1ª vez) y delega en `main.py` |
| Salida | Subcarpetas numeradas en la salida | Nombrado configurable: imagen | música | numerado |

## 1.2.1 Aislamiento del entorno (sin tocar el sistema)

- Las dependencias de terceros (`simple-term-menu`) viven **exclusivamente** en `.venv/`, un venv interno del proyecto creado por `start.sh` en la **primera ejecución**.
- El cache de pip también es interno: `.cache/pip`. Nada se instala en el Python del sistema ni requiere permisos de admin.
- Ejecuciones posteriores reutilizan el venv ya creado → arranque inmediato (~0.1 s).
- `main.py` funciona también con el Python del sistema: si `simple-term-menu` no está disponible, cae a la implementación propia con `termios`/`tty` (ver `cli/menu.py`).

## 1.3 Estructura de carpetas

```text
mezclador-media/
├── docs/codigraf/            # code graph (00-05)
├── start.sh                  # punto de entrada (valida python, prepara .venv aislado, lanza main.py)
├── requirements.txt          # deps de terceros SOLO del menú (simple-term-menu)
├── main.py                   # orquestación + argparse + menú
├── core/                     # lógica de negocio (sin I/O de terminal)
│   ├── __init__.py
│   ├── config.py             # extensiones válidas, sanitización de nombres
│   ├── scanner.py            # listar archivos de imagen / música
│   ├── matcher.py            # emparejar 1:1 y calcular sobrantes
│   └── mover.py              # crear subcarpetas y mover los pares
├── cli/
│   ├── __init__.py
│   ├── colors.py             # ANSI ok/warn/err/info
│   └── menu.py               # menú interactivo (simple-term-menu + fallback)
├── .venv/                    # venv interno (creado por start.sh, NO se sube)
├── .cache/pip/               # cache de pip interno (NO se sube)
├── input/
│   ├── imagenes/             # carpeta por defecto: imágenes
│   └── musicas/              # carpeta por defecto: músicas
├── output/                   # carpeta de salida por defecto
└── README.md
```

## 1.4 Flujo del programa

```text
./start.sh [--imagenes RUTA] [--musicas RUTA] [--salida RUTA] [--modo imagen|musica|numerado] [--si]
    │
    ├── valida python3                        → exit 1 si falta
    ▼
main.py
    ├── con args completos → procesar directo (--si omite la confirmación)
    ├── con args parciales → pedir lo que falte por menú
    └── sin args → menú interactivo (flechas):
        1 Procesar mezcla | 2 Ver estado | 3 Salir
    ▼
core/scanner → listar imágenes (A) y músicas (B), orden alfabético
    ▼
core/matcher → pares 1:1 hasta min(A, B) + lista de sobrantes
    ▼
core/mover   → crear output/<subcarpeta según modo> y mover imagen+música
    ▼
resumen: pares creados, sobrantes de imágenes, sobrantes de músicas
```

## 1.5 Contrato de módulos

### core (lógica pura, sin imprimir por sí misma)

| Módulo | Responsabilidad | Funciones públicas |
|--------|-----------------|--------------------|
| `config.py` | Constantes y helpers de nombres | `IMAGE_EXTS`, `MUSIC_EXTS`, `NAMING_MODES`, `DEFAULT_NAMING_MODE`, `sanitize_stem(name) -> str` |
| `scanner.py` | Listar archivos válidos de una carpeta (sin recursión) | `list_images(dir) -> list[Path]`, `list_music(dir) -> list[Path]` |
| `matcher.py` | Emparejar 1:1 en orden y separar sobrantes | `match(images, music) -> MatchResult` |
| `mover.py` | Crear subcarpetas y mover cada par | `pair_folder_name(number, image, music, mode) -> str`, `move_pairs(pairs, salida, mode='imagen') -> MoveResult` |

### cli (interfaz de terminal)

| Módulo | Responsabilidad | Funciones públicas |
|--------|-----------------|--------------------|
| `colors.py` | Códigos ANSI | `ok/warn/err/info(text)` |
| `menu.py` | Menú interactivo con flechas y prompts | `select(prompt, options, initial) -> int`, `menu_principal` (en main), `prompt_dir(pregunta, default) -> Path`, `prompt_naming_mode(default) -> str`, `confirmar(msg) -> bool`. Selector de flechas con `simple-term-menu` (si está en el venv); fallback propio con `termios`/`tty` (guardar/restaurar cursor + borrar hasta el final, robusto ante wrap y terminales estrechas) y fallback numérico si no hay TTY (ver A.3). |

### main.py

- `parse_args()` con `argparse`: `--imagenes`, `--musicas`, `--salida`, `--si`, `--version`.
- Orquesta: valida rutas → escanea → empareja → mueve → imprime resumen.
- Exit codes: 0 éxito/cancelación; 1 error de validación o de ejecución.

### start.sh

- Valida `python3`; **primera ejecución** crea `.venv/` (aislado) e instala `requirements.txt` con cache de pip interna (`.cache/pip`); luego ejecuta `python3 main.py "$@"` con el Python del venv.
- Exit codes: 0 éxito; 1 si falta python o falla el programa.

## 1.6 Tipos de datos (Python)

```python
@dataclass
class MatchResult:
    pairs: list[tuple[Path, Path]]   # (imagen, música) en orden
    unused_images: list[Path]
    unused_music: list[Path]

@dataclass
class MoveResult:
    created: int                     # pares movidos
    skipped: list[str]               # subcarpetas que ya existían
```

## 1.7 Extensiones válidas (case-insensitive)

- **Imagen:** `jpg`, `jpeg`, `png`, `gif`, `webp`, `bmp`, `tiff`, `tif`, `svg`, `heic`, `avif`
- **Música:** `mp3`, `wav`, `m4a`, `aac`, `flac`, `ogg`, `opus`, `wma`, `aiff`

## 1.8 Nombre de subcarpetas de salida

El nombrado es configurable mediante `--modo` (o `prompt_naming_mode` en el menú):

| Modo | Formato | Ejemplo (foto.png + cancion.mp3, par 1) |
|------|---------|------------------------------------------|
| `imagen` (default) | `{NN:02d}_{stem_imagen}` | `01_foto` |
| `musica` | `{NN:02d}_{stem_musica}` | `01_cancion` |
| `numerado` | `{NN:02d}` | `01` |

`stem` es el nombre de archivo sin extensión, sanitizado (caracteres `/\:*?"<>|` → `_`, longitud limitada a 60 caracteres, espacios → `_`).

Dentro de cada subcarpeta los archivos conservan su nombre original.

## 1.9 Reglas de movimiento

- Los archivos se **mueven** (`shutil.move`): al terminar, la carpeta de origen de los emparejados queda sin ellos.
- Los **sobrantes** (lado más largo) nunca se mueven.
- Si la subcarpeta destino ya existe, el par **se salta** y se reporta (no se sobreescribe ni se pierden archivos).
- La carpeta de salida se crea si no existe.

---

Fin de 01-design.md → continuar con `02-tasks.md`.
