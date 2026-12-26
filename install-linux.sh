#!/usr/bin/env bash
# Install Virtual Mouse on Linux (X11). Run from the app folder.
# Optional: --stt  install speech-to-text extras (faster-whisper, sounddevice)
set -euo pipefail

STT=0
for arg in "$@"; do
    case "$arg" in
        --stt) STT=1 ;;
    esac
done

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$HERE/.venv"
MODEL="$HERE/hand_landmarker.task"
MODEL_URL="https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_SHA256="fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"

echo "Virtual Mouse - Linux (X11) installer"
echo "Folder: $HERE"

# System packages hint (not auto-installed; user may need sudo).
cat <<'EOF'
Required system packages (install with your distro's package manager if missing):
  python3, python3-venv, python3-pip
  X11 development/runtime: libx11-6, libxext6, libxtest (python-xlib uses them)
  Optional webcam support is handled by OpenCV wheels.
EOF

if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 not found. Install it first." >&2
    exit 1
fi

if [ ! -d "$VENV" ]; then
    python3 -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"
python -m pip install --upgrade pip
pip install -r "$HERE/requirements.txt"

# Download the MediaPipe hand model if missing or corrupt.
need_download=0
if [ ! -f "$MODEL" ]; then
    need_download=1
else
    actual="$(sha256sum "$MODEL" | awk '{print $1}')"
    if [ "$actual" != "$MODEL_SHA256" ]; then
        echo "Model hash mismatch; re-downloading."
        need_download=1
    fi
fi

if [ "$need_download" = "1" ]; then
    echo "Downloading hand_landmarker.task ..."
    tmp="$MODEL.tmp"
    curl -fL -o "$tmp" "$MODEL_URL"
    actual="$(sha256sum "$tmp" | awk '{print $1}')"
    if [ "$actual" != "$MODEL_SHA256" ]; then
        rm -f "$tmp"
        echo "Downloaded model hash mismatch; aborting." >&2
        exit 1
    fi
    mv "$tmp" "$MODEL"
fi

if [ "$STT" = "1" ]; then
    echo "Installing STT extras (faster-whisper, sounddevice)..."
    pip install faster-whisper sounddevice
    echo "STT model will be downloaded on first use (default: base, ~150 MB)."
fi

echo
echo "Installed. Run with:"
echo "  source $VENV/bin/activate && python $HERE/virtual_mouse.py"
echo "Note: X11 session required. Pure Wayland is not supported."
