# 03 — ASPECTS (Restricciones transversales)

> Tercera parte del code graph. Restricciones que aplican a TODAS las tareas. Prioridad ante dudas: **seguridad > claridad > simplicidad > funcionalidad extra**.

---

## A.1 Seguridad

- **Mover** archivos solo dentro de la carpeta de salida elegida; nunca escribir fuera de ella.
- **No sobreescribir**: si una subcarpeta destino ya existe, saltar el par y avisar (nunca borrar ni machacar archivos).
- No ejecutar comandos de shell con input del usuario (`shutil.move`, nunca `os.system`).
- Sanitizar el nombre de las subcarpetas para evitar rutas malformadas o caracteres de control.
- Validar antes de mover que la fuente existe y es un archivo.

## A.2 Compatibilidad / portabilidad

- Python 3.8+ (tipado con `list[Path]` y `tuple`), solo stdlib: `argparse`, `pathlib`, `shutil`, `dataclasses`, `sys`, `os`.
- **Una única dependencia de terceros**: `simple-term-menu` (menú interactivo), y SOLO vive en el venv interno `.venv/` (creado por `start.sh` en la primera ejecución). El Python del sistema queda intacto (nada de `pip install` global).
- Si `simple-term-menu` no está disponible (p. ej. `python3 main.py` directo), el menú cae a una implementación propia con `termios`/`tty` — **nunca rompe** por falta del paquete.
- `start.sh`: bash 3.2+ (macOS). Evitar `mapfile -d`, `readarray`, `[[ ]]`.
- Rutas con espacios, acentos y Unicode: siempre por `Path` (nunca concatenar strings para comandos).
- Case-insensitive en extensiones (`.JPG` cuenta como imagen).

## A.3 UX

- Todo texto visible en **español**; identificadores/código en inglés.
- Símbolos: ✓ ✗ ⚠ 📁; colores: verde=éxito, rojo=error, amarillo=advertencia, cian=info.
- Menú interactivo **corto** (máx. 4 opciones) navegable con **flechas ↑/↓ + Enter** renderizado por `simple-term-menu` (soporta flechas, `j/k`, `C-n/C-p`; detecta terminal por terminfo y desactiva estilos no soportados). La opción 1 (Procesar) está preseleccionada, de modo que Enter la elige.
- **No depender de códigos ANSI propios para el selector activo**: el renderizado de selección (`▸` + resaltado cian) lo aporta el paquete, probado y estable. La implementación ANSI propia (`\x1b[s`/`\x1b[u` + `\x1b[0J`) queda SOLO como fallback cuando el paquete no está.
- **Fallback por número** cuando la terminal no es interactiva (tests, redirección): se listan las opciones y se pide un 1..N.
- Prompts con valor por defecto (Enter = default) para las rutas; confirmación `[Enter=sí]`.
- El **modo de nombrado** de las subcarpetas es elegible por el usuario (imagen | música | numerado) y se refleja en el resumen final.
- **Resumen final siempre visible y claro**, en especial el desbalance: "⚠️ 2 músicas más que imágenes (sobraron, no se movieron)".
- Mensajes de error accionables (qué falló y qué hacer).

## A.4 Rendimiento

- `shutil.move` mueve el archivo sin copiar si la fuente y el destino están en el mismo volumen (solo cambia el puntero del FS). Para este caso es inmediato.
- Escaneo sin recursión (solo archivos directos de cada carpeta), ordenado alfabéticamente para determinismo.

## A.5 Determinismo / parseabilidad

- Orden de emparejamiento: **alfabético** por nombre de archivo en ambas carpetas; imagen[i] ↔ música[i].
- Emparejamiento **1:1 único**: ninguna imagen ni música se usa más de una vez.
- Exit codes: 0 éxito o cancelación; 1 error.
- Si la salida no se pudo crear o un par no se pudo mover, el error se reporta y el proceso continúa (si es posible) o aborta con mensaje claro.

## A.6 Errores y casos borde

| Caso | Comportamiento |
|------|----------------|
| Carpeta de imágenes vacía | Aviso y exit 1 (no hay nada que mezclar) |
| Carpeta de músicas vacía | Aviso y exit 1 |
| Cantidades distintas | Pares hasta el mínimo; sobrantes quedan en origen y se reportan |
| Ruta inexistente | Error claro y exit 1 antes de mover nada |
| Subcarpeta destino ya existe | Ese par se salta y se reporta; el resto continúa |
| Extensión no válida / archivo oculto | Se ignora al escanear |
| Nombre de archivo con espacios/acentos | Sanitizado en la subcarpeta; el archivo conserva su nombre |
| Mismo nombre en ambos archivos | Sin problema (viven en subcarpeta propia) |

## A.7 Riesgos y mitigaciones

| Riesgo | Mitigación |
|--------|-----------|
| Mover por error archivos equivocados | Confirmación antes de mover (salvo `--si`); resumen claro de lo movido |
| Quedarse sin los originales | Los originales SIEMPRE se mueven (decisión del usuario); el resumen muestra todo lo movido y lo sobrante |
| Subcarpetas con nombres largos/raros | `sanitize_stem` limita y limpia el nombre |
| El venv interno falla/está corrupto | `start.sh` recrea `.venv/` si el Python del venv no existe; borrar `.venv/` y `.cache/` y volver a ejecutar |
| Falta la dependencia del menú (venv no creado) | Fallback automático a la implementación `termios` propia; el proyecto nunca se rompe por ello |

## A.8 Anti-requisitos (NO hacer)

- No copiar (el objetivo es mover).
- No reutilizar imágenes/músicas (1:1 único).
- No procesar subcarpetas recursivamente en las entradas.
- No borrar la carpeta de salida ni vaciarla automáticamente.
- No instalar dependencias en el Python del sistema: toda dependencia de terceros vive en el venv interno `.venv/` (nada de `pip install` global, nada de `sudo`).
- No añadir más dependencias de las necesarias: la lógica sigue siendo solo stdlib; `simple-term-menu` es la única dependencia, usada únicamente para el selector del menú.
- No generar vídeos/audio (este proyecto solo organiza archivos).

## A.9 Definición de hecho global (Definition of Done)

- [ ] `./start.sh` valida Python y muestra el menú interactivo (flechas).
- [ ] Empareja y mueve imagen+música en subcarpetas numeradas de la salida.
- [ ] El nombrado de las subcarpetas es configurable: imagen | música | numerado.
- [ ] Con cantidades iguales no deja sobrantes; con cantidades distintas los sobrantes quedan en origen y se reportan.
- [ ] No sobreescribe subcarpetas existentes.
- [ ] Resumen final coloreado con pares creados y desbalance evidente.
- [ ] Prueba end-to-end documentada.

---

Fin de 03-aspects.md → continuar con `04-estado.md`.
