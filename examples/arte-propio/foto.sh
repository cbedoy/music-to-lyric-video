#!/bin/bash
# Toma una imagen fija: foto.sh PAGINA ESCENA SALIDA.png   (escena: 0, 1 o 2)
# Las páginas piden sus fuentes a Google Fonts: hace falta internet.
set -e
aqui="$(cd "$(dirname "$0")" && pwd)"
salida="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
perfil="$(mktemp -d)"; trap 'rm -rf "$perfil"' EXIT
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="$perfil" \
  --use-angle=metal --enable-gpu --ignore-gpu-blocklist --hide-scrollbars --window-size=1920,1080 \
  --timeout=25000 --virtual-time-budget=15000 --screenshot="$salida" "file://$aqui/$1.html?e=$2" 2>/dev/null
