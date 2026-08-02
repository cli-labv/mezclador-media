#!/usr/bin/env python3
"""Mezclador Media — empareja imagen + música y los mueve a subcarpetas.

Uso:
  ./start.sh
  python3 main.py --imagenes RUTA --musicas RUTA --salida RUTA [--si]

Con args completos procesa directo; sin args abre el menú interactivo.
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from cli.colors import err, info, ok, warn
from cli.menu import (
    DEFAULT_IMAGES,
    DEFAULT_MUSIC,
    DEFAULT_OUTPUT,
    confirmar,
    prompt_dir,
    prompt_naming_mode,
    select,
)
from core import matcher, mover, scanner
from core.config import DEFAULT_NAMING_MODE, NAMING_MODES

PROJECT_ROOT = Path(__file__).resolve().parent


@dataclass
class Rutas:
    imagenes: Path
    musicas: Path
    salida: Path


MENU_OPTIONS = [
    "Procesar mezcla (mover imagen + música a subcarpetas)",
    "Ver estado de carpetas",
    "Salir",
]


def menu_principal() -> str:
    """Muestra el menú interactivo (flechas ↑/↓ + Enter) y devuelve 1|2|3."""
    idx = select("=== MEZCLADOR MEDIA — Imagen + Música ===", MENU_OPTIONS, initial=0)
    return str(idx + 1)


def _resolve(ruta: Path) -> Path:
    if ruta.is_absolute():
        return ruta
    return (PROJECT_ROOT / ruta).resolve()


def _validar_carpetas(rutas: Rutas) -> None:
    for label, carpeta in (("imágenes", rutas.imagenes), ("músicas", rutas.musicas)):
        if not carpeta.is_dir():
            raise SystemExit(err(f"❌ La carpeta de {label} no existe: {carpeta}"))
    if not rutas.salida.exists():
        rutas.salida.mkdir(parents=True, exist_ok=True)


def _resumen(match, move_result, rutas: Rutas) -> None:
    n_img = len(match.pairs) + len(match.unused_images)
    n_mus = len(match.pairs) + len(match.unused_music)

    print()
    print(info("=== Resumen ==="))
    print(f"  Imágenes encontradas : {n_img}")
    print(f"  Músicas encontradas  : {n_mus}")
    print(f"  Pares creados        : {ok(str(move_result.created))} → {rutas.salida}")

    if move_result.skipped:
        print(f"  {warn(f'⚠️  Saltados (ya existían): {len(move_result.skipped)}')}")
        for nombre in move_result.skipped:
            print(f"    - {nombre}")

    if move_result.errors:
        print(f"  {err(f'❌ Errores: {len(move_result.errors)}')}")
        for mensaje in move_result.errors:
            print(f"    - {mensaje}")

    # Desbalance evidente (regla A.3): sobrantes nunca se mueven.
    if match.unused_images:
        print(
            f"  {warn(f'⚠️  {len(match.unused_images)} imagen(es) más que músicas')} "
            f"→ quedaron en {rutas.imagenes}"
        )
    if match.unused_music:
        print(
            f"  {warn(f'⚠️  {len(match.unused_music)} música(s) más que imágenes')} "
            f"→ quedaron en {rutas.musicas}"
        )

    if not move_result.errors and not move_result.skipped:
        print(ok("  ✓ Mezcla completada sin problemas."))


def procesar(rutas: Rutas, nombre_modo: str, si: bool) -> int:
    _validar_carpetas(rutas)

    imagenes = scanner.list_images(rutas.imagenes)
    musicas = scanner.list_music(rutas.musicas)

    if not imagenes:
        print(err(f"❌ No hay imágenes válidas en {rutas.imagenes}"))
        return 1
    if not musicas:
        print(err(f"❌ No hay músicas válidas en {rutas.musicas}"))
        return 1

    match = matcher.match(imagenes, musicas)
    print(info(f"📁 Imágenes: {len(imagenes)}  |  Músicas: {len(musicas)}  →  {len(match.pairs)} pares"))
    print(info(f"🏷  Nombrado de subcarpetas: {nombre_modo}"))

    if not si:
        print(warn(f"Esto MOVERÁ {len(match.pairs)} imagen(es) y {len(match.pairs)} música(s) a {rutas.salida}"))
        print(warn("Los originales saldrán de sus carpetas."))
        if not confirmar("¿Continuar?"):
            print(warn("Procesamiento cancelado."))
            return 0

    move_result = mover.move_pairs(match.pairs, rutas.salida, nombre_modo)
    _resumen(match, move_result, rutas)
    return 0 if not move_result.errors else 1


def ver_estado(rutas: Rutas) -> int:
    _validar_carpetas(rutas)
    imagenes = scanner.list_images(rutas.imagenes)
    musicas = scanner.list_music(rutas.musicas)
    print(info(f"📁 {rutas.imagenes}  →  {len(imagenes)} imagen(es)"))
    print(info(f"📁 {rutas.musicas}  →  {len(musicas)} música(s)"))
    print(f"📁 {rutas.salida}  →  subcarpetas: {len(list(rutas.salida.iterdir())) if rutas.salida.is_dir() else 0}")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="mezclador-media",
        description="Empareja 1:1 imagen + música y los mueve a subcarpetas de la salida.",
    )
    parser.add_argument("--imagenes", type=Path, default=None, help="Carpeta con las imágenes")
    parser.add_argument("--musicas", type=Path, default=None, help="Carpeta con las músicas")
    parser.add_argument("--salida", type=Path, default=None, help="Carpeta de salida (subcarpetas)")
    parser.add_argument(
        "--modo",
        choices=NAMING_MODES,
        default=DEFAULT_NAMING_MODE,
        help="Nombrado de subcarpetas: imagen | musica | numerado (default: imagen)",
    )
    parser.add_argument("--si", action="store_true", help="No pedir confirmación")
    parser.add_argument("--version", action="version", version="mezclador-media 2.0.0")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])

    # Modo directo: se necesita al menos --imagenes y --musicas.
    if args.imagenes is not None and args.musicas is not None:
        rutas = Rutas(
            imagenes=_resolve(args.imagenes),
            musicas=_resolve(args.musicas),
            salida=_resolve(args.salida if args.salida else DEFAULT_OUTPUT),
        )
        return procesar(rutas, args.modo, si=args.si)

    # Sin args completos: menú interactivo.
    while True:
        opcion = menu_principal()
        if opcion == "3":
            print(info("Hasta luego."))
            return 0

        rutas = Rutas(
            imagenes=_resolve(prompt_dir("Carpeta de imágenes:", DEFAULT_IMAGES)),
            musicas=_resolve(prompt_dir("Carpeta de músicas:", DEFAULT_MUSIC)),
            salida=_resolve(prompt_dir("Carpeta de salida:", DEFAULT_OUTPUT)),
        )
        if opcion == "1":
            nombre_modo = args.modo if "--modo" in sys.argv[1:] else prompt_naming_mode()
            code = procesar(rutas, nombre_modo, si=False)
            if code != 0:
                return code
        elif opcion == "2":
            ver_estado(rutas)


if __name__ == "__main__":
    sys.exit(main())
