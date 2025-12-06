#!/usr/bin/env bash
set -euo pipefail

# Simple cross-platform-ish env rebuild for macOS/Linux and Git Bash/WSL on Windows.
# - Removes existing .venv (if present)
# - Creates a fresh venv
# - Installs requirements

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${PROJECT_ROOT}/.venv"

echo "Project root: ${PROJECT_ROOT}"

if [ -d "${VENV_DIR}" ]; then
  echo "Removing existing virtual environment at ${VENV_DIR}"
  rm -rf "${VENV_DIR}"
fi

echo "Creating virtual environment..."
python -m venv "${VENV_DIR}"

if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
  ACTIVATE="${VENV_DIR}/Scripts/activate"
else
  ACTIVATE="${VENV_DIR}/bin/activate"
fi

if [ ! -f "${ACTIVATE}" ]; then
  echo "Activation script not found at ${ACTIVATE}"
  exit 1
fi

echo "Activating virtual environment..."
# shellcheck disable=SC1090
source "${ACTIVATE}"

echo "Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r "${PROJECT_ROOT}/requirements.txt"

echo "Done. To activate later, run:"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
  echo "  # Bash on Windows (Git Bash/WSL):"
  echo "  source ${VENV_DIR}/Scripts/activate"
else
  echo "  source ${VENV_DIR}/bin/activate"
fi

