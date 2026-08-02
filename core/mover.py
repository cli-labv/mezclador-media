"""Movimiento de pares a subcarpetas numeradas de la salida.

Reglas (ver 03-aspects.md A.1): nunca sobreescribir; si la subcarpeta
destino ya existe, el par se salta y se reporta. Los archivos se mueven
con shutil.move (el origen queda sin ellos).
"""

from dataclasses import dataclass, field
from pathlib import Path

from .config import sanitize_stem


@dataclass
class MoveResult:
    created: int = 0
    skipped: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def pair_folder_name(number: int, image: Path, music: Path, mode: str = "imagen") -> str:
    """Nombre de la subcarpeta según el modo de nombrado.

    - ``imagen``   -> ``{NN:02d}_{stem_imagen}``
    - ``musica``   -> ``{NN:02d}_{stem_musica}``
    - ``numerado`` -> ``{NN:02d}`` (solo número, sin nombres)
    """
    prefix = f"{number:02d}"
    if mode == "numerado":
        return prefix
    if mode == "musica":
        stem = sanitize_stem(music.stem)
    else:  # imagen
        stem = sanitize_stem(image.stem)
    return f"{prefix}_{stem}"


def move_pairs(pairs: list[tuple[Path, Path]], salida: Path, mode: str = "imagen") -> MoveResult:
    """Crea cada subcarpeta en `salida` y mueve la imagen + la música."""
    result = MoveResult()
    salida.mkdir(parents=True, exist_ok=True)

    for number, (image, music) in enumerate(pairs, start=1):
        folder = salida / pair_folder_name(number, image, music, mode)
        if folder.exists():
            result.skipped.append(folder.name)
            continue
        try:
            folder.mkdir(parents=True, exist_ok=False)
            _move(image, folder)
            _move(music, folder)
            result.created += 1
        except Exception as exc:  # noqa: BLE001 — reportamos y seguimos
            result.errors.append(f"{folder.name}: {exc}")
    return result


def _move(source: Path, folder: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"no existe el archivo {source}")
    dest = folder / source.name
    if dest.exists():
        raise FileExistsError(f"ya existe {dest.name} en {folder.name}")
    source.rename(dest)
