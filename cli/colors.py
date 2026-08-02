"""Colores ANSI para la terminal (ver 03-aspects.md A.3)."""

import sys

_RESET = "\033[0m"
_GREEN = "\033[1;32m"
_YELLOW = "\033[1;33m"
_RED = "\033[1;31m"
_CYAN = "\033[1;36m"


def _tty() -> bool:
    return sys.stdout.isatty()


def _wrap(code: str, text: str) -> str:
    if not _tty():
        return text
    return f"{code}{text}{_RESET}"


def ok(text: str) -> str:
    return _wrap(_GREEN, text)


def warn(text: str) -> str:
    return _wrap(_YELLOW, text)


def err(text: str) -> str:
    return _wrap(_RED, text)


def info(text: str) -> str:
    return _wrap(_CYAN, text)
