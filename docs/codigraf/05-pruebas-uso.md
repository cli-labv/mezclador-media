# 05 — PRUEBAS DE USO (Evidencia)

> Quinta parte del code graph. Evidencia de prueba end-to-end con archivos reales. Fecha: 2026-08-01.

---

## C1 — Mismas cantidades (5 imágenes + 5 músicas)

Entrada: `/tmp/mz_test/img` (5 imágenes, incluye nombres con espacios/acentos y un `nota.txt` inválido) + `/tmp/mz_test/mus` (5 músicas). Salida: `/tmp/mz_test/out`.

Resultado: `exit=0`, 5 pares creados. Salida:

```
01_foto_dos_cancion_dos
02_foto_extra_cancion_extra
03_foto_extra2_cancion_extra2
04_foto_tres_cancion_tres
05_foto_uno_cancion_uno
```

- `nota.txt` fue ignorado (extensión no válida).
- Cada subcarpeta contiene la imagen + la música originales (con su nombre real, p. ej. `foto dos.png` y `cancion dos.flac`).
- Orígenes vacíos tras mover.

## C2 — Más imágenes que músicas (4 + 2)

Resultado: `exit=0`, 2 pares creados. Resumen:

```
⚠️  2 imagen(es) más que músicas → quedaron en /tmp/mz_c2/img
```

Sobrantes (`c.jpg`, `d.jpg`) permanecieron en origen.

## C3 — Más músicas que imágenes (2 + 4)

Resultado: `exit=0`, 2 pares creados. Resumen:

```
⚠️  2 música(s) más que imágenes → quedaron en /tmp/mz_c3/mus
```

Sobrantes (`c.mp3`, `d.mp3`) permanecieron en origen.

## C4 — Subcarpeta destino ya existe

Pre-creada `out/01_a_a`. Resultado: `exit=0`, 1 par creado (`02_b_b`), 1 saltado:

```
⚠️  Saltados (ya existían): 1
    - 01_a_a
```

Los archivos del par saltado (`a.jpg`, `a.mp3`) quedaron en origen (no se sobreescribió nada).

## C5 — Carpetas vacías / rutas inexistentes

- Carpeta de imágenes vacía → `❌ No hay imágenes válidas...`, `exit=1`.
- Ruta inexistente → `❌ La carpeta de imágenes no existe: ...`, `exit=1`.

## C6 — Modos de nombrado de subcarpetas

Entrada: `/tmp/mz_n/img` (3 imágenes) + `/tmp/mz_n/mus` (3 músicas). Se corre 3 veces
recreando las fuentes, una por modo:

| `--modo` | Subcarpetas generadas |
|----------|-----------------------|
| `imagen` | `01_foto_uno`, `02_foto`, `03_zurdo` |
| `musica` | `01_a`, `02_cancion_dos`, `03_cancion` |
| `numerado` | `01`, `02`, `03` |

Cada subcarpeta contiene la imagen + la música originales (nombres conservados).

## C7 — Menú interactivo con flechas

Bajo un pty (TTY), se verificó `select()` en `cli/menu.py` con opciones
`["A","B","C"]`:

- `\r` (Enter) → índice 0.
- `\x1b[B\r` (↓ + Enter) → índice 1.
- `\x1b[B\x1b[B\r` (↓ ↓ + Enter) → índice 2.
- `\x1b[A\r` (↑ con envoltura) → índice 2 (envuelve a la última).

El menú se renderiza en **vertical** (una opción por línea, con `▸` resaltado) y se
reescribe en el mismo sitio al pulsar flechas, sin apilar el texto ni mostrarlo en
horizontal.

Flujo completo del menú (Procesar → rutas → modo "música" → confirmar) realizado en un
pty: creó `out_sel/01_a/` y `out_sel/02_b/` (nombres por la música `a.mp3`/`b.mp3`),
cada una con su `a.png`/`a.mp3` y `b.png`/`b.mp3`.

## C7b — Menú con `simple-term-menu` + navegación por flechas (T6)

Desde la T6 el selector de flechas lo renderiza el paquete `simple-term-menu` (v1.6.6,
instalado en el venv interno `.venv/`). Verificado bajo pty con `TERM=xterm-256color`
sobre `["Opcion A","Opcion B","Opcion C"]`:

- `\r` (Enter) → índice 0.
- Flecha-abajo (secuencia del terminfo `\x1bOB`) + Enter → índice 1.
- `\x1bOB\x1bOB\r` → índice 2.
- Teclas vim `j j \r` → índice 2 (el paquete soporta `j`/`k` y `C-n`/`C-p`).

Nota: las secuencias de flecha las resuelve el paquete vía **terminfo** (`tput`). En este
entorno `down` es `\x1bOB`/`\x1b[B` según el term; en una terminal real las flechas
físicas del teclado se mapean automáticamente, por eso se probó con las secuencias que
emite este pty. El render muestra título, opción seleccionada con `▸` en cian y el bloque
se reescribe en el mismo sitio sin espaciado.

Flujo completo con `./start.sh` bajo pty: seleccionar "Salir" con ↓ ↓ + Enter termina
con `Hasta luego.` y `exit=0`.

## C7c — Entorno aislado: primera ejecución crea `.venv/`, luego es rápido (T6)

- Primera ejecución de `./start.sh --version`: crea `.venv/`, instala `simple-term-menu`
  (cache pip en `.cache/pip`), imprime la versión, `exit=0`. El Python del sistema
  queda intacto: `python3 -c "import simple_term_menu"` → `ModuleNotFoundError`.
- Segunda ejecución: reutiliza el venv ya creado → arranque inmediato (~0.1 s real),
  sin instalar nada.
- `python3 main.py --version` directo (sin venv) sigue funcionando: el menú usa el
  fallback `termios` propio cuando falta el paquete; no-TTY usa el fallback numérico.

## C8 — Fallback numérico en terminal no interactiva

`select()` sin TTY (stdin redirigido) lista las opciones y acepta un número
(`"3"` → índice 2), permitiendo el uso headless / en scripts con tuberías.

## C9 — Menú sin espaciado acumulado en terminal estrecha (rework)

**Problema original (patrón Node/enquirer):** en terminales < ~55 columnas (WSL/Windows) la
opción 1 ("Procesar mezcla...") hace *wrap* a 2 filas. `_redraw` subía solo `len(options)`=3
filas, cuando el bloque ocupa 4, de modo que cada flecha ↓/↑ añadía una fila de espaciado
(mucho espaciado vertical, render descolocado).

**Primer intento (descartado):** `_block_rows(options)` calculaba las filas reales con el
ancho visible (sin ANSI) y `shutil.get_terminal_size`. Funcionaba pero seguía copiando la
mentalidad de Node/enquirer (contar filas/wrap), era frágil ante diferencias de render y se
rechazó por no ser el enfoque propio de una CLI de Python.

**Fix definitivo:** `_redraw` usa **guardar/restaurar cursor + borrar hasta el final de
pantalla** (`\x1b[s`, `\x1b[u` + `\x1b[0J`) en `cli/menu.py`. Tras dibujar el bloque se guarda
la posición (justo debajo del prompt); al pulsar una flecha se restaura esa posición y se
borra hasta el final, redibujando el bloque completo. Como se borra "hasta el final de
pantalla", da igual cuántas filas ocupe cada opción (wrap o no): **nunca se acumula
espaciado**.

Verificado en pty a `COLUMNS=60`, `COLUMNS=40` y `COLUMNS=30` con la opción larga y 3
pulsaciones (↓ ↓ + Enter): en los tres anchos la secuencia de redibujado emitida es idéntica
(`\x1b[u\x1b[0J` + bloque), el bloque se reescribe siempre en el mismo sitio y al final entra
limpiamente.

<table>
<caption>Antes (patrón Node) vs. después (enfoque Python)</caption>
<tr><th>Ancho terminal</th><th>Filas del bloque</th><th>Antes (bug, `_block_rows`)</th><th>Ahora (`\x1b[s`/`\x1b[u`+`\x1b[0J`)</th></tr>
<tr><td>≥ 60</td><td>3</td><td>3 ✓</td><td>borra hasta el final ✓</td></tr>
<tr><td>40–50</td><td>4</td><td>3 ❌ drift +1</td><td>borra hasta el final ✓</td></tr>
<tr><td>25–30</td><td>6</td><td>3 ❌ drift +3</td><td>borra hasta el final ✓</td></tr>
</table>

## Menú interactivo

Bajo `script` (TTY):

- **Opción 1** (Procesar): pide las 3 rutas con defaults, muestra conteos, pide el modo de nombrado, pide confirmación, mueve los pares, muestra resumen coloreado con desbalance y el modo elegido, vuelve al menú.
- **Opción 2** (Ver estado): muestra `N imagen(es)`, `N música(s)` y subcarpetas de la salida.
- **Opción 3**: `Hasta luego.` y `exit=0`.

## Rutas relativas por defecto

`python3 main.py --imagenes input/imagenes --musicas input/musicas --salida output --si` resolvió a las rutas del proyecto y creó las subcarpetas correctamente.
