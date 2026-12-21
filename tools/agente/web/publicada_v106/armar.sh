#!/usr/bin/env bash
# Arma una carpeta lista para publicar como artifact (misma estructura que la IA publicada).
# Uso: bash armar.sh /ruta/destino
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; WEB="$AQUI/.."; OUT="${1:?destino}"
mkdir -p "$OUT/img" "$OUT/ref"
cp "$AQUI/index.html" "$AQUI/manifest.json" "$OUT/"
cp "$AQUI"/img/*.jpg "$OUT/img/"
cp "$WEB"/{corpus_v79,anexo_a1,criterios_imagen,criterios_ampliados}.js "$OUT/"
cp "$WEB"/ref/* "$OUT/ref/"
(cd "$OUT" && sha256sum -c "$AQUI/SHA256SUMS.txt" --ignore-missing)
echo "Faltan (ver README): icon-*.png, maskable-*.png, p/*.jpg, v/*.mp4"
