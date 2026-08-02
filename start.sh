#!/usr/bin/env bash
# Mezclador Media — arranque único, AISLADO del sistema.
# Propaga --imagenes RUTA, --musicas RUTA, --salida RUTA y --si a main.py.
#
# Aislamiento:
#   - Todo lo de terceros vive en .venv/ (interno del proyecto). NADA se instala
#     en el Python del sistema ni requiere permisos de admin.
#   - Primera ejecución: crea el venv e instala requirements.txt (más lento).
#   - Ejecuciones posteriores: reutiliza el venv ya creado (rápido).
#   - Pip usa su cache dentro del proyecto (.cache/) para no ensuciar ~/.cache.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/.venv"
PYTHON="$VENV_DIR/bin/python"

log()  { printf '%b\n' "$*"; }
err()  { log "\033[1;31m✗ $*\033[0m"; }
ok()   { log "\033[1;32m✓ $*\033[0m"; }
info() { log "\033[1;36m→ $*\033[0m"; }

# --- 1. Validar Python del sistema -------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
  err "Python 3 no está instalado o no está en el PATH."
  exit 1
fi

# --- 2. Bootstrap del venv interno (solo la primera vez) ----------------------
if [ ! -x "$PYTHON" ]; then
  info "Primera ejecución: preparando el entorno interno (.venv)…"
  python3 -m venv "$VENV_DIR"
  # Cache de pip DENTRO del proyecto (nada en ~/.cache).
  export PIP_CACHE_DIR="$SCRIPT_DIR/.cache/pip"
  "$PYTHON" -m pip install --upgrade pip >/dev/null
  "$PYTHON" -m pip install --requirement requirements.txt >/dev/null
  ok "Entorno listo. Las próximas ejecuciones serán más rápidas."
fi

# --- 3. Lanzar el programa con el Python del venv ----------------------------
exec "$PYTHON" main.py "$@"
