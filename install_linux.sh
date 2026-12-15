#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "Python not found. Install Python 3 or set PYTHON to its executable." >&2
    exit 1
fi

"$PYTHON" -c 'import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] < (3, 14) else 1)' || {
    echo "The pinned dependencies require Python 3.10 to 3.13. Set PYTHON to a compatible interpreter." >&2
    exit 1
}
echo "Using $("$PYTHON" --version)"
if ! "$PYTHON" -m venv .venv-linux; then
    echo "Could not create the virtual environment. Check Python venv support." >&2
    exit 1
fi
.venv-linux/bin/python -m pip install --upgrade pip

# Install matching CPU-only PyTorch packages before the remaining dependencies.
.venv-linux/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu \
    torch==2.11.0 torchaudio==2.11.0
.venv-linux/bin/python -m pip install -r requirements.txt

echo "Installation complete. Start the demo with: .venv-linux/bin/python app.py"

