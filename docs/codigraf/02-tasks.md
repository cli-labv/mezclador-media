# 02 — TASKS (En qué orden)

> Segunda parte del code graph. Tareas ordenadas de ejecución. **Cada tarea se cierra antes de empezar la siguiente.**

---

## Reglas de esta sección

1. Ejecutar las tareas en orden estricto (T1 → T4).
2. Solo una tarea `en_progreso` a la vez (se refleja en `04-estado.md`).
3. Al terminar cada tarea: correr su verificación y marcar en `04-estado.md`.

---

## T1 — Code graph + estructura del proyecto

**Objetivo:** Base navegable y especificada antes de tocar código.

**Contenido:**
- `docs/codigraf/` con 00-05.
- Carpetas: `core/`, `cli/`, `input/imagenes/`, `input/musicas/`, `output/`.

**Hecho cuando:**
- Los 5 documentos del code graph existen y son coherentes entre sí.
- Estructura visible en disco.

**Verificación:** `ls -R` muestra la estructura completa.

---

## T2 — Núcleo Python (scanner, matcher, mover)

**Objetivo:** Lógica pura: listar, emparejar 1:1 y mover sin imprimir.

**Contenido:**
- `core/config.py`: extensiones + sanitización de nombres.
- `core/scanner.py`: listar imágenes/músicas (orden alfabético, sin recursión).
- `core/matcher.py`: pares 1:1 hasta el mínimo + sobrantes.
- `core/mover.py`: crear subcarpetas `NN_stem_stem` y mover; no sobreescribir.

**Hecho cuando:**
- Fixtures temporales en `/tmp`: con cantidades iguales mueve todos; con distintas deja sobrantes en origen.
- Sanitización: nombres con espacios/acentos generan subcarpetas seguras.
- Destino ya existente → se salta y se reporta.

**Verificación:** ejecución del módulo sobre `/tmp/mezcla_test/` con conteos por consola.

---

## T3 — CLI (colores, menú, main.py, start.sh)

**Objetivo:** Interfaz de terminal: menú interactivo corto + args directos.

**Contenido:**
- `cli/colors.py`: ANSI ok/warn/err/info.
- `cli/menu.py`: menú 1 Procesar | 2 Estado | 3 Salir + prompts de rutas y confirmación.
- `main.py`: argparse (`--imagenes/--musicas/--salida/--si/--version`), orquesta y resumen.
- `start.sh`: valida python3 y lanza `main.py "$@"`.

**Hecho cuando:**
- `python3 main.py --imagenes A --musicas B --salida C --si` procesa sin confirmar.
- `./start.sh` sin args muestra el menú; la opción 1 pide rutas con defaults y procesa.
- La opción 2 muestra los conteos de cada carpeta.
- El resumen reporta pares creados y sobrantes ("más músicas que imágenes" si aplica).

**Verificación:** ejecución manual con menú (bajo `script`) y con args headless.

---

## T4 — README + pruebas end-to-end

**Objetivo:** Documentación y evidencia de uso real.

**Contenido:**
- `README.md` (qué es, uso, estructura).
- Prueba real en `05-pruebas-uso.md` con archivos dummy en `/tmp`.

**Hecho cuando:**
- README completo.
- Casos verificados: cantidades iguales, más imágenes que músicas, más músicas que imágenes, destino existente.

**Verificación:** evidencia documentada en `05-pruebas-uso.md`.

---

## T5 — Modo de nombrado configurable + menú interactivo con flechas

**Objetivo:** Que el usuario elija cómo se nombran las subcarpetas y que el menú se controle con flechas.

**Contenido:**
- `core/config.py`: constantes `NAMING_MODES` y `DEFAULT_NAMING_MODE`.
- `core/mover.py`: `pair_folder_name(number, image, music, mode)` y `move_pairs(..., mode)` soportan `imagen | musica | numerado`.
- `cli/menu.py`: `select()` interactivo con ↑/↓ + Enter (solo stdlib `termios`/`tty`), `prompt_naming_mode()`; fallback numérico si no hay TTY.
- `main.py`: `--modo` con `choices`, menú usa `select()`, resumen muestra el modo.

**Hecho cuando:**
- Con `--modo imagen/musica/numerado` las subcarpetas usan el formato correcto.
- El menú se navega con flechas y Enter; con Enter directo elige la opción 1 (preseleccionada).
- En no-TTY el fallback por número funciona.

**Verificación:** ejecución de los 3 modos sobre `/tmp` y selección por flechas en un pty.

---

## T6 — Menú con `simple-term-menu` + entorno aislado

**Objetivo:** mejorar el render del selector de flechas con un paquete de terceros probado, y aislar TODA dependencia del sistema.

**Contenido:**
- `requirements.txt`: `simple-term-menu==1.6.6` (única dependencia, 100% Python, cero deps transitivas).
- `start.sh`: crea venv interno `.venv/` en la primera ejecución e instala las deps con cache pip interna (`.cache/pip`); reutiliza el venv en las siguientes (arranque rápido).
- `cli/menu.py`: `select()` usa `simple-term-menu` (resaltado cian + `▸`) si está disponible; fallback a la impl `termios` propia y fallback numérico en no-TTY.
- `.gitignore`: ignorar `.venv/` y `.cache/`.

**Hecho cuando:**
- La primera ejecución de `./start.sh` crea el venv e instala; la segunda arranca en <0.5 s sin instalar nada.
- El Python del sistema NO tiene `simple-term-menu` (aislamiento real).
- El menú navega con flechas y Enter bajo pty, y `main.py` directo sigue funcionando con fallback.

**Verificación:** pty con `./start.sh` (navegación + selección "Salir") y timing de segunda ejecución.

---

Fin de 02-tasks.md → continuar con `03-aspects.md`.
