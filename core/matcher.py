"""Emparejamiento 1:1 en orden alfabético con separación de sobrantes.

Regla de negocio (ver 03-aspects.md A.5): imagen[i] se empareja con
música[i]. Ninguna imagen ni música se usa más de una vez. Si las
cantidades difieren, el lado más largo queda sin usar (sobrante).
"""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class MatchResult:
    pairs: list[tuple[Path, Path]] = field(default_factory=list)
    unused_images: list[Path] = field(default_factory=list)
    unused_music: list[Path] = field(default_factory=list)


def match(images: list[Path], music: list[Path]) -> MatchResult:
    """Empareja 1:1 en orden hasta el mínimo de ambas listas."""
    result = MatchResult()
    n = min(len(images), len(music))
    for i in range(n):
        result.pairs.append((images[i], music[i]))
    result.unused_images = images[n:]
    result.unused_music = music[n:]
    return result
