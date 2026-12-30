# Agente de IA para cirugía plástica (versión 0.1.0, borrador)

Autores: Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez. Para cirujanos plásticos y anestesiólogos de cirugía plástica.

Es una app aparte: parte del esqueleto de `tools/agente/web/cloudflare_v106` (rama `claude/project-thread-v0oucq`) y no modifica nada de la IA de anestesia y obesidad. **No está publicada y su contenido no tiene todavía aprobación médica.**

## Cómo responde
1. El servidor pone en cada consulta las reglas (`src/manual.js`) y el archivo de conocimiento completo. La página no puede cambiarlos.
2. La IA cita códigos como `[SAN-01]`; la página los convierte en la referencia real. Un código o un PMID que no exista en el archivo ni venga de PubMed sale marcado «cita no reconocida».
3. Lo que el archivo no cubre se busca en PubMed y va en un bloque aparte, «no verificado por los autores».
4. Toda respuesta termina con «Diagnóstico sugerido definitivo», «Conductas / acciones sugeridas» y la frase de que no reemplaza el criterio del especialista.

## Archivos
| Ruta | Contenido |
|---|---|
| `conocimiento/conocimiento.json` | **El archivo que se edita**: datos, fuentes, nivel de lectura y pendientes |
| `conocimiento/CONOCIMIENTO.md` | El mismo contenido para leer y revisar (se genera solo) |
| `src/worker.js`, `src/manual.js` | Servidor (chat, PubMed, límites de uso) y reglas permanentes |
| `front/` | Página: chat, calculadoras y consulta del archivo, en español e inglés |
| `calculadoras/` | Módulo de cálculo, en otro pull request. La app lo incluye solo si está; sin él, la pestaña avisa que falta |
| `armar.mjs` | Valida el archivo de conocimiento y arma `dist/` |

## Armar y probar
Requiere Node 22 o superior, sin instalar dependencias.

```
npm run armar
npm test
```

Las pruebas usan un Anthropic y un PubMed simulados. La de pantalla se omite si Playwright no está instalado.

## Agregar o corregir un dato
1. Añada la fuente en `fuentes` (autores, título, año y PMID, DOI o enlace).
2. Añada el dato en su tema con un código nuevo, las fuentes, el `nivel` y la `limitacion`.
3. Suba `version` y ejecute `npm test`. Un dato sin fuente que no esté marcado como por verificar detiene el armado.

El aviso «Versión de prueba» desaparece cuando `estado` deja de contener la palabra «borrador». Ese cambio lo deciden los autores.

## Publicación (pendiente, solo con el visto bueno de los autores)
`wrangler.toml` usa un Worker nuevo, `ai-cirugia-plastica`. Para publicar hay que crear ese proyecto en Cloudflare con la carpeta raíz `tools/agente_plastica` y poner `ANTHROPIC_API_KEY` como secreto.

## No incluido en esta versión
Memoria con clave, dictado, análisis de imágenes, videos y casos guardados. El archivo de conocimiento está solo en español; en inglés, la IA traduce al responder.
