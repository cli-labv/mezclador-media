"""Escaneo de carpetas: listar archivos de imagen y de música.

Solo se consideran archivos directos de cada carpeta (sin recursión).
Se excluyen archivos ocultos (punto inicial). El orden es alfabético.
"""

from pathlib import Path

from .config import IMAGE_EXTS, MUSIC_EXTS


def _list_by_ext(directory: Path, exts: set[str]) -> list[Path]:
    files = []
    for entry in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_file():
            continue
        if entry.name.startswith("."):
            continue
        ext = entry.suffix.lstrip(".").lower()
        if ext in exts:
            files.append(entry)
    return files


def list_images(directory: Path) -> list[Path]:
    """Lista los archivos de imagen de la carpeta (orden alfabético)."""
    return _list_by_ext(directory, IMAGE_EXTS)


def list_music(directory: Path) -> list[Path]:
    """Lista los archivos de música de la carpeta (orden alfabético)."""
    return _list_by_ext(directory, MUSIC_EXTS)
