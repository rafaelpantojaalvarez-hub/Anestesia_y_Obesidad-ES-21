# AI Anesthesia & Obesity: versión propia en Cloudflare (libro v106)

Un solo Worker sirve la página (`dist/`) y expone `/api/chat` (proxy a la API de Anthropic), `/api/pubmed` (E-utilities del NCBI) y `/api/health`.
La clave `ANTHROPIC_API_KEY` es un secreto del Worker: nunca va en el repo. Sin login ni cobro (fase posterior).

- `src/worker.js`: proxy, límites por IP/día/global (Durable Object `Limiter`), CORS por origen, validación del cuerpo (el cliente no elige el modelo; los modelos salen de `MODEL_CHAT` / `MODEL_COMPLEX`).
- `front/claude-shim.js`: reemplaza `window.claude` (capacidad `sample` con bucle de herramientas en el navegador, `json`, `limits`); `db`, `assets`, `dictation`, `tts` devuelven `null`.
- `armar.py`: genera `dist/` desde `../publicada_v106/index.html` con sustituciones exactas (falla si algo no coincide) y comprueba los sha256 de los datos. **`dist/` se versiona** para que Cloudflare despliegue sin paso de compilación. Si cambia `publicada_v106`, `corpus_v79.js`, `front/` u otros datos: `python3 -I armar.py` y commit.
- `test/`: `npm test` (20 pruebas del Worker con un servidor falso de Anthropic/PubMed; no usa clave real).
- `GUIA_PASO_A_PASO.md`: guía para el autor.

Pruebas locales: `npm install`; en `.dev.vars` poner `ANTHROPIC_API_KEY=sk-ant-FAKE`, `ANTHROPIC_API_URL=http://127.0.0.1:8799/v1/messages`, `EUTILS_URL=http://127.0.0.1:8799`; `node test/mock_upstream.mjs &` y `npx wrangler dev`.

No probado contra la API real de Anthropic ni en Cloudflare (ver informe del hilo).

Nombre del Worker en Cloudflare: ai-anestesia-obesidad (rama de producción: claude/project-thread-v0oucq).

Rama de producción de Cloudflare Workers Builds: claude/project-thread-v0oucq (directorio raíz: tools/agente/web/cloudflare_v106; despliegue: npx wrangler deploy).

## REVISIÓN AUTOMÁTICA PREVIA A PUBLICAR (obligatoria, pedida por el autor el 23-dic-2026)

**Antes de CADA publicación a producción (merge/push a `claude/project-thread-v0oucq`) hay que correr:**

```
cd tools/agente/web/cloudflare_v106
node test/revision_previa.mjs        # o: npm run revision
```

Termina en `RESULTADO: ✔ TODO PASA` (código 0) o en `✘ NO PUBLICAR` (código 1) con la lista de lo que falló. No publicar con fallas; si algo falla por un cambio intencional del autor, actualizar la prueba en el mismo cambio. Sin internet ni clave real (servidor falso de Anthropic/PubMed, memoria simulada, micrófono simulado de Chromium). Tarda ~1 min. Necesita Node ≥ 20 y Playwright (`npm i -g playwright`, ya viene en los entornos de Claude Code); `--sin-navegador` omite la parte 4 (solo para depurar, no vale como revisión final).

Qué cubre (21 pruebas):
1. **Servidor**: `worker.test.mjs` (chat, `/api/health`, límites, PubMed), `memoria.test.mjs` (guardado, rechazo de datos de paciente/imágenes/PMID inventado, clave de autor en confirmar/aportar/caso) y `stt.test.mjs` (dictado).
2. **dist/ al día**: corre `armar.py` y compara con `dist/` (falla si hay que regenerarlo y subirlo; no deja cambios).
3. **Archivos**: logo e iconos; los 43 videos POCUS con carátula y mp4 (incluye `cardio-vti-tsvi`); los ids ya existentes no cambian (`test/ids_videos.json`; videos nuevos: `--actualizar-ids`); la clave de autor nunca se lee de `localStorage` y se pide con `prompt` en cada guardado; sin claves `sk-ant-` incrustadas; el dictado está cargado.
4. **Navegador (Chromium real contra el Worker real)**: la página carga sin errores JS; logo visible; `/api/health`; calculadora (sugammadex con peso corregido PI + 40 % del exceso: ♂ 170 cm 140 kg → ~95,5 kg; peso real si PT ≤ PI; también en pantalla); chat responde; «➕ Agregar a la memoria» pide SIEMPRE la clave (cancelar o clave mala = no guarda); «+» imagen → caso: pide la clave, sin clave no guarda, con clave guarda; `/memoria.html` (aportar y caso con imagen, 401 sin clave); micrófono 🎤 graba, llama a `/api/transcribir` y llena el cuadro.

Límites honestos: el micrófono usa audio simulado (no prueba el reconocimiento real ni el permiso en cada celular); la IA y PubMed son simuladas (no se prueba la API real ni Cloudflare); no corre en Safari/iPhone. Tras publicar, mirar `/api/health` en vivo.
