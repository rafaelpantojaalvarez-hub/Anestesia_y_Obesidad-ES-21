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

## Imágenes agregadas por el autor a las ventanas POCUS (23-dic-2026)
- `front/pocus-agregar.js`: dentro de una ventana POCUS abierta aparece «➕ Agregar imagen o video» junto al «✕ Cerrar ventana» (fuera de la ventana no se ve). Pide SIEMPRE la clave de autor en ventana propia (nunca `window.prompt`; no se recuerda; tiempo límite). Muestra las imágenes agregadas junto a las que ya trae la ventana, sin tocar ids ni QR.
- Servidor: `/api/pocus/lista?c=` e `/api/pocus/img?id=` (públicas, solo lectura); `POST /api/pocus/agregar` y `DELETE ?id=` exigen `MEMORIA_ADMIN`. Se guardan en el Durable Object `Memoria` (prefijos `x:` y `xi:`), máx. 80, JPEG ≤ ~350 KB, con casilla de privacidad y filtro de datos de paciente en el título.
- Videos: no caben en el servidor; la página lo explica y el video se agrega por el chat de Claude (ruta ligera 720p < 25 MB).
- Revisión previa: `node test/revision_previa.mjs` (22 pruebas; `SOLO="texto"` corre solo las pruebas cuyo nombre lo contiene).
