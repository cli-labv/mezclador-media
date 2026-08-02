"""Menú interactivo con selección por flechas (ver 03-aspects.md A.3).

Usa `simple-term-menu` (paquete de terceros instalado SOLO en el venv interno
del proyecto, ver start.sh) para el renderizado del selector de flechas ↑/↓.
Si el paquete no está disponible (p. ej. ejecutando main.py con el Python del
sistema), se cae a una implementación propia con `termios`/`tty`. En terminal
no interactiva (p. ej. tests), fallback a entrada por número.
"""

import os
import sys
from pathlib import Path

try:
    import termios
    import tty

    _HAS_RAW = True
except ImportError:  # pragma: no cover — plataformas sin termios
    _HAS_RAW = False

try:
    from simple_term_menu import TerminalMenu

    _HAS_TERM_MENU = True
except ImportError:  # pragma: no cover — sin el paquete, se usa la impl. propia
    _HAS_TERM_MENU = False

from .colors import info, warn

DEFAULT_IMAGES = Path("input/imagenes")
DEFAULT_MUSIC = Path("input/musicas")
DEFAULT_OUTPUT = Path("output")

# Posicionamiento ANSI (solo para el fallback sin `simple-term-menu`).
# Guardar/restaurar cursor + borrar hasta el final de pantalla: no depende del
# ancho de la terminal ni del nº de filas, así que es robusto ante el wrap en
# terminales estrechas (WSL/Windows).
_CURSOR_SAVE = "\033[s"
_CURSOR_RESTORE = "\033[u"
_CLEAR_TO_END = "\033[0J"
_HIGHLIGHT = "\033[1;36m"
_RESET = "\033[0m"


def _tty() -> bool:
    return _HAS_RAW and sys.stdin.isatty() and sys.stdout.isatty()


def select(prompt: str, options: list[str], initial: int = 0) -> int:
    """Muestra una lista y devuelve el índice elegido.

    Interactivo: ↑/↓ para moverse, Enter para confirmar. Si `simple-term-menu`
    está disponible se usa su renderizado; si no, la implementación propia con
    `termios`/`tty`. Si la terminal no es interactiva, se pide un número
    (1..len(options)).
    """
    if not options:
        raise ValueError("select() requiere al menos una opción")
    if not _tty():
        return _select_num(prompt, options)
    if _HAS_TERM_MENU:
        return _select_term_menu(prompt, options, initial)
    return _select_arrows(prompt, options, initial)


def _select_term_menu(prompt: str, options: list[str], initial: int) -> int:
    """Selector de flechas con el paquete `simple-term-menu` (estable)."""
    menu = TerminalMenu(
        options,
        title=prompt,
        menu_cursor="▸ ",
        menu_cursor_style=("fg_cyan", "bold"),
        menu_highlight_style=("fg_cyan", "bold"),
        cursor_index=initial,
        cycle_cursor=True,
        clear_menu_on_exit=True,
        show_shortcut_hints=False,
        show_search_hint=False,
    )
    idx = menu.show()
    if idx is None:  # cancelación (ESC/q) → se conserva la preselección
        return initial % len(options)
    return idx


def _select_num(prompt: str, options: list[str]) -> int:
    print(info(prompt))
    for i, opt in enumerate(options, start=1):
        print(f"  {i}. {opt}")
    while True:
        raw = input("Selecciona un número [Enter=1]: ").strip()
        choice = int(raw) if raw.isdigit() else 1
        if 1 <= choice <= len(options):
            return choice - 1
        print(warn(f"Opción no válida. Escribe 1..{len(options)}."))


def _select_arrows(prompt: str, options: list[str], initial: int) -> int:
    idx = initial % len(options)
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        sys.stdout.write(info(prompt) + "\n")
        sys.stdout.write(_CURSOR_SAVE)
        _draw_block(options, idx)
        while True:
            key = _read_key()
            if key == "up":
                idx = (idx - 1) % len(options)
            elif key == "down":
                idx = (idx + 1) % len(options)
            elif key == "enter":
                sys.stdout.write("\r\033[K\n")
                sys.stdout.flush()
                return idx
            if key in ("up", "down"):
                _redraw(options, idx)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _redraw(options: list[str], idx: int) -> None:
    # Restaura el cursor a donde se guardó (justo debajo del prompt), borra hasta
    # el final de pantalla y vuelve a dibujar el bloque. Al borrar "hasta el final"
    # no importa cuántas filas ocupe la opción (wrap): nunca se acumula espaciado.
    sys.stdout.write(_CURSOR_RESTORE + _CLEAR_TO_END)
    _draw_block(options, idx)
    sys.stdout.flush()


def _draw_block(options: list[str], idx: int) -> None:
    lines = []
    for i, opt in enumerate(options):
        marker = "▸" if i == idx else " "
        if i == idx:
            lines.append(f"  {_HIGHLIGHT}{marker} {opt}{_RESET}")
        else:
            lines.append(f"  {marker} {opt}")
    sys.stdout.write("\n".join(lines) + "\n")
    sys.stdout.flush()


def _read_key() -> str:
    ch = _read_char()
    if ch == "\x1b":  # secuencia de escape (flechas)
        seq = _read_char() + _read_char()
        if seq == "[A":
            return "up"
        if seq == "[B":
            return "down"
        return ""
    if ch in ("\r", "\n"):
        return "enter"
    return ""


def _read_char() -> str:
    """Lee un carácter en modo raw desde el fd 0, bloqueando hasta tenerlo."""
    data = os.read(0, 1)
    if not data:
        return ""
    return data.decode("utf-8", errors="replace")


def prompt_dir(pregunta: str, default: Path) -> Path:
    """Pide una ruta; Enter acepta el valor por defecto."""
    raw = input(f"{pregunta} [{default}] ").strip()
    return Path(raw) if raw else default


def prompt_naming_mode(default: str = "imagen") -> str:
    """Pide el modo de nombrado de las subcarpetas de salida."""
    options = [
        "Nombre de la imagen",
        "Nombre de la música",
        "Solo numeración (01, 02, ...)",
    ]
    initial = {"imagen": 0, "musica": 1, "numerado": 2}.get(default, 0)
    idx = select("¿Cómo nombres las subcarpetas de salida?", options, initial=initial)
    return ("imagen", "musica", "numerado")[idx]


def confirmar(mensaje: str) -> bool:
    """Pide confirmación sí/no; Enter = sí (opción preseleccionada)."""
    respuesta = input(f"{mensaje} [Enter=sí] ").strip().lower()
    if respuesta == "":
        return True
    return respuesta in ("s", "si", "sí", "y", "yes")
