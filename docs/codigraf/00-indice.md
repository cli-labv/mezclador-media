# Code Graph — Mezclador Media

## Estructura del code graph

Code graph NO es un único archivo: es un conjunto ordenado de especificaciones que se consumen secuencialmente. Cada archivo cubre una parte concreta.

```text
docs/codigraf/
├── 00-indice.md          # este archivo: mapa + reglas de ejecución
├── 01-design.md          # QUÉ construir (arquitectura, módulos, contratos)
├── 02-tasks.md           # EN QUÉ ORDEN (tareas con criterios de "hecho")
├── 03-aspects.md         # CON QUÉ RESTRICCIONES (transversales, riesgos)
├── 04-estado.md          # PROGRESO (tabla de tareas y checklist)
└── 05-pruebas-uso.md     # EVIDENCIA (prueba end-to-end con archivos reales)
```

## Reglas de ejecución (obligatorias)

1. **Leer en orden**: 01 → 02 → 03 → 04. Nunca empezar código sin haber leído los 3 primeros.
2. **Una tarea a la vez**: de `02-tasks.md`, ejecutar la primera tarea `pendiente`; no avanzar hasta que cumpla su criterio de "hecho".
3. **Verificar cada tarea**: toda tarea termina con su verificación (tests, ejecución manual o ambos).
4. **Actualizar `04-estado.md`**: al cerrar una tarea, marcar su estado y re-ejecutar el checklist.
5. **No inventar**: si una decisión no está en el design, resolver priorizando **seguridad > claridad > simplicidad > funcionalidad extra**.
6. **Duda de interpretación**: consultar a `03-aspects.md` antes de improvisar.

## Resumen de una línea

Dado un carpeta con puras imágenes y otra con puras músicas, empareja cada imagen con una música (1:1, en orden alfabético) y **mueve** cada par a una subcarpeta numerada de una tercera carpeta de salida, con **nombrado configurable** (imagen | música | numerado) y **menú interactivo por flechas**. Si las cantidades difieren, los sobrantes NO se mueven y el resumen lo hace evidente.

- **Stack**: Python 3 (solo stdlib, sin dependencias externas).
- **Interfaz**: menú interactivo corto + args por consola.
- **Entrada**: `./start.sh`.

## Punto de partida

Leer `01-design.md`.
