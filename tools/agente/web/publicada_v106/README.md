# Copia fiel de la IA publicada (libro v106)

Instantánea de la app pública «Chat y Calculadora Médica» (IA de Anestesia y Obesidad):
https://claude.ai/artifact/1K4hC3VB7HMHEMDkBQTiZT · slug `0285a9e9-25ba-45a0-b3d7-b58c3b3aff9e` · versión publicada **1797857152-ca79** (21-dic-2026). Verificada por sha256 (`SHA256SUMS.txt`).

## Qué contiene
- `index.html` (610 945 bytes): la página completa tal como está publicada (chat con herramientas, calculadora, analizador de imágenes con ECG/eco abdominal/monitor, voz, biblioteca de casos, videos POCUS, modo nocturno). Lleva el logo incrustado.
- `manifest.json`, `img/` (10 casos de referencia).
- Datos (no se duplican): `../corpus_v79.js`, `../anexo_a1.js`, `../criterios_imagen.js`, `../criterios_ampliados.js` y `../ref/` ya coincidían con lo publicado.
- `armar.sh DESTINO`: junta todo en una carpeta con la estructura publicada y comprueba los sha256.

## Qué NO está en el repo (peso o derivados)
- `icon-*.png`, `maskable-*.png` (iconos; el original está en los archivos del proyecto `app_iconos/`).
- `p/*.jpg` (carátulas) y `v/*.mp4` (48 videos POCUS, ~150 MB), de la videoteca; sus nombres están referenciados en `index.html`.
Para reproducir la publicación completa hay que bajarlos del artifact vivo (`list_files` / `read_file`).

## Cómo se publica
No se publica desde el repo con un build automático: la IA es un artifact de Claude. Flujo vigente: leer el `index.html` vivo, aplicar el cambio (ver `../parches_publicacion/`), publicar con `edit_version`/`publish_files` usando como `base_version` la versión viva y `shared_live: public` con el título «Chat y Calculadora Médica». Tras cada publicación, actualizar esta carpeta con una nueva copia y los sha256.

## Diferencias frente a lo que había en el repo
`../chat_artifact.html` y `../generar_*.py` son un prototipo v78: sin analizador de imágenes (ECG, eco, monitor), voz, biblioteca de casos, videos POCUS, calculadora enlazada al chat ni regla 8b de análisis clínico. No usarlos para republicar.

## 21-dic-2026: logo universal
Logo completo (`logo.png`, cabecera y aviso inicial) e iconos (`img/icons/`, subidos como icon-*.png/maskable-*.png). Versión publicada 1797857999-d36f. SHA256 nuevos de index.html y logo.png:
```
cef409bfc88857280ddf6ecd13f6ef35ff6e3e8a6bd3c0a79d46293beb2cd2d6  index.html
d0671fae518263752abb1452b357e7f41dd5e124806753d8a07f0c56e1e64a0a  logo.png
```
