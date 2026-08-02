# 04 — ESTADO (Progreso)

> Cuarta parte del code graph. Tabla de tareas y checklist de aceptación. **Este archivo es el único que cambia durante la ejecución.**

---

## Progreso de tareas

| Tarea | Descripción corta | Estado |
|-------|-------------------|--------|
| T1 | Code graph + estructura del proyecto | ✅ completado |
| T2 | Núcleo Python (scanner, matcher, mover) | ✅ completado |
| T3 | CLI (colores, menú, main.py, start.sh) | ✅ completado |
| T4 | README + pruebas end-to-end | ✅ completado |
| T5 | Modo de nombrado configurable + menú con flechas | ✅ completado |
| T6 | Menú con `simple-term-menu` + entorno aislado (.venv interno) | ✅ completado |

Leyenda: ⏳ pendiente · 🔄 en progreso · ✅ completado

---

## Checklist de aceptación (Definition of Done)

- [x] `./start.sh` valida Python y muestra el menú interactivo (flechas).
- [x] Empareja y mueve imagen+música en subcarpetas numeradas de la salida.
- [x] El nombrado de las subcarpetas es configurable: imagen | música | numerado.
- [x] Con cantidades iguales no deja sobrantes; con distintas, los sobrantes quedan en origen y se reportan.
- [x] No sobreescribe subcarpetas existentes.
- [x] Resumen final coloreado con pares creados y desbalance evidente.
- [x] Prueba end-to-end documentada.

---

## Historial de cambios

| Fecha | Cambio |
|-------|--------|
| 2026-08-01 | Creación del proyecto y del code graph multi-archivo (00-04). |
| 2026-08-01 | T2 completado (core: config/scanner/matcher/mover) y T3 completado (cli: colors/menu + main.py con argparse + start.sh). |
| 2026-08-01 | T4 completado: casos C1-C5 verificados en `/tmp`, menú interactivo bajo `script` (opciones 1 y 2) y rutas relativas por defecto. Evidencia en `05-pruebas-uso.md`. |
| 2026-08-01 | UX: opciones **preseleccionadas** para avanzar con puros Enter — menú `[Enter=1]` (Procesar), rutas con default aceptado con Enter y confirmación `[Enter=sí]`. Verificado: 5 pares con solo Enter (`cli/menu.py`). |
| 2026-08-01 | T5 completado: nombrado configurable de subcarpetas (`--modo imagen|musica|numerado`) y menú interactivo con **flechas ↑/↓ + Enter** (solo stdlib `termios`/`tty` en `cli/menu.py`). Verificados los 3 modos en `/tmp`, navegación por flechas en un pty y fallback numérico en no-TTY. Evidencia en `05-pruebas-uso.md`. |
| 2026-08-01 | Fix render del menú: el bloque de opciones ahora se dibuja en **vertical** (una por línea) y se reescribe en el mismo sitio (estilo enquirer), corrigiendo la salida descolocada que se veía en horizontal (`_draw_block`/`_redraw`). Verificado en pty. |
| 2026-08-01 | Fix espaciado acumulado en terminales estrechas: `_redraw` usaba `len(options)` filas hacia arriba, pero la opción 1 es larga y hace *wrap* a 2 filas, provocando que el bloque "bajara" una fila por cada tecla. Ahora cuenta las filas reales con `_block_rows` (ancho visible + `shutil.get_terminal_size`), eliminando el espaciado. Verificado en pty con `COLUMNS=40`: cada redibujado vuelve exacto a la primera fila. |
| 2026-08-01 | **Rework del menú (abandono del patrón Node/enquirer)**: la implementación previa imitaba el menú de Node (enquirer) y calculaba el nº de filas con `_block_rows` (ancho visible + `shutil.get_terminal_size`) para mover el cursor, un enfoque frágil y ajeno al mundo Python que producía un render "muy espaciado/descentrado" según terminal. Se reemplaza por **guardar/restaurar cursor + borrar hasta el final de pantalla** (`\x1b[s`, `\x1b[u` + `\x1b[0J`) en `cli/menu.py`: `_redraw` restaura la posición guardada (encima del bloque) y borra hasta el final, sin importar el ancho ni el wrap. Verificado en pty a `COLUMNS=60/40/30`: el bloque se reescribe SIEMPRE en el mismo sitio y sin espaciado. Este error y su mitigación quedan documentados en `03-aspects.md` A.3 para no repetirlos. |
| 2026-08-01 | **T6 completado — menú con `simple-term-menu` + entorno aislado**: el selector de flechas ahora lo renderiza el paquete de terceros `simple-term-menu` (resaltado cian + `▸`, soporta flechas/`j`/`k`, detección por terminfo) en `cli/menu.py`, con fallback a la implementación `termios` propia si el paquete falta. El entorno es **100% aislado**: `start.sh` crea un venv interno `.venv/` (primera ejecución, instala `requirements.txt` con cache pip interna `.cache/pip`) y las siguientes ejecuciones reutilizan el venv (~0.1 s). Nada se instala en el Python del sistema. Verificado en pty: navegación con flechas y selección de "Salir" funcionan. Evidencia en `05-pruebas-uso.md`. |

---

Fin de 04-estado.md → continuar con `05-pruebas-uso.md` (se llena al verificar).
