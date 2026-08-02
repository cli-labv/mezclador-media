"""Constantes y helpers de nombres."""

# Extensiones de imagen válidas (minúsculas).
IMAGE_EXTS = {
    "jpg", "jpeg", "png", "gif", "webp", "bmp", "tiff", "tif", "svg", "heic", "avif",
}

# Extensiones de música válidas (minúsculas).
MUSIC_EXTS = {
    "mp3", "wav", "m4a", "aac", "flac", "ogg", "opus", "wma", "aiff",
}

# Longitud máxima del nombre base en la subcarpeta de salida.
MAX_STEM_LEN = 60

# Caracteres que se reemplazan por "_" en los nombres de subcarpeta.
UNSAFE_CHARS = '/\\:*?"<>|'

# Modos de nombrado de las subcarpetas de salida.
#   imagen   -> {NN:02d}_{stem_imagen}
#   musica   -> {NN:02d}_{stem_musica}
#   numerado -> {NN:02d}
NAMING_MODES = ("imagen", "musica", "numerado")

# Modo por defecto si no se especifica (usa el nombre de la imagen).
DEFAULT_NAMING_MODE = "imagen"


def sanitize_stem(name: str) -> str:
    """Limpia el nombre base de archivo para usarlo en una subcarpeta.

    Reemplaza caracteres peligrosos y espacios por "_", recorta a
    MAX_STEM_LEN y quita puntos/tildes problemáticos al inicio/final.
    """
    out = []
    for ch in name:
        if ch in UNSAFE_CHARS or ch.isspace() or ord(ch) < 32:
            out.append("_")
        else:
            out.append(ch)
    stem = "".join(out).strip(" ._").lower()
    return stem[:MAX_STEM_LEN] or "par"
