# Agente de IA para cirugía plástica (versión 0.2.0, borrador)

Autores: Dr. Rafael Pantoja Álvarez y Dr. Sergio Arbelaez. Para cirujanos plásticos y anestesiólogos de cirugía plástica.

Es una app aparte: parte del esqueleto de `tools/agente/web/cloudflare_v106` (rama `claude/project-thread-v0oucq`) y no modifica nada de la IA de anestesia y obesidad. **No está publicada y su contenido no tiene todavía aprobación médica.**

## Cómo responde
1. El servidor pone en cada consulta las reglas (`src/manual.js`) y el archivo de conocimiento completo. La página no puede cambiarlos.
2. La IA cita códigos como `[SAN-01]`; la página los convierte en la referencia real. Un código o un PMID que no exista en el archivo ni venga de PubMed sale marcado «cita no reconocida».
3. Lo que el archivo no cubre se busca en PubMed y va en un bloque aparte, «no verificado por los autores».
4. Toda respuesta termina con «Diagnóstico sugerido definitivo», «Conductas / acciones sugeridas» y la frase de que no reemplaza el criterio del especialista.

## Qué trae de la IA de anestesia y obesidad
| Función | Estado aquí |
|---|---|
| Chat con fuentes, cierre obligatorio y frase final | Igual |
| Conector Claude (Anthropic) | Igual |
| Conector PubMed, desde 2022 | Igual |
| Conector ClinicalTrials.gov | Igual, solo lectura. Un número NCT que no venga de la búsqueda sale como «cita no reconocida» |
| JAMA y Cochrane | Igual: solo títulos y resúmenes, filtrados dentro de PubMed |
| Fotos de Wikimedia Commons | Igual, con autor y licencia, cuando el usuario pide ver una |
| Botón «+» y pegar: imagen, video corto o texto | Igual: una elección es un adjunto; el video se lee en 3 fotogramas |
| Interpretación de imágenes | Igual en método (3 lecturas y consenso por código); los tipos son de cirugía plástica |
| Calculadoras usadas desde el chat | Igual: la herramienta `calcular` usa el módulo de `calculadoras/`; el modelo no hace la cuenta |
| Memoria con clave de los autores | Notas y correcciones de imágenes. No guarda nada en automático ni imágenes |
| Dictado y lectura en voz alta | Igual: el dictado solo llena el cuadro |
| Modo nocturno, caso nuevo, app instalable | Igual |

Sin traer:
- **Propio de obesidad o del libro:** algoritmo de cirugía bariátrica, ventanas de ecografía con videos, medicación habitual y parámetros de ventilación.
- **Pendiente:** francés, guardar imágenes de pacientes como casos (requiere decisión de los autores sobre consentimiento) y reglas numéricas propias para el monitor y el ECG.

### Interpretación de imágenes
`src/imagenes.js` tiene los tipos: herida, colgajo o complejo areola-pezón, mama operada, frasco de aspirado, monitor, ECG, radiografía de tórax, ecografía y laboratorio. Dice qué mirar, sin umbrales ni dosis. **Esos enfoques no los han revisado los autores** y el informe lo aclara. La confianza es el acuerdo entre lecturas, no una exactitud validada. Una dosis sin código del archivo se borra del informe. Cada imagen gasta 3 consultas del límite.

## Archivos
| Ruta | Contenido |
|---|---|
| `conocimiento/conocimiento.json` | **El archivo que se edita**: datos, fuentes, nivel de lectura y pendientes |
| `conocimiento/CONOCIMIENTO.md` | El mismo contenido para leer y revisar (se genera solo) |
| `src/worker.js`, `src/manual.js` | Servidor (rutas y límites de uso) y reglas permanentes |
| `src/imagenes.js`, `src/memoria.js` | Lectura de imágenes y memoria de los autores |
| `front/` | Página: chat, calculadoras y consulta del archivo, en español e inglés |
| `calculadoras/` | Módulo de cálculo y sus pruebas. La app lo incluye al armarse; sin él, la pestaña avisa que falta |
| `armar.mjs` | Valida el archivo de conocimiento y arma `dist/` |

## Armar y probar
Requiere Node 22 o superior, sin instalar dependencias.

```
npm run armar
npm test
```

Las pruebas usan servicios simulados (Anthropic, PubMed, ClinicalTrials.gov, Wikimedia y Whisper): comprueban el funcionamiento, no la calidad clínica de las respuestas. La de pantalla se omite si Playwright no está instalado.

## Agregar o corregir un dato
1. Añada la fuente en `fuentes` (autores, título, año y PMID, DOI o enlace).
2. Añada el dato en su tema con un código nuevo, las fuentes, el `nivel` y la `limitacion`.
3. Suba `version` y ejecute `npm test`. Un dato sin fuente que no esté marcado como por verificar detiene el armado.

El aviso «Versión de prueba» desaparece cuando `estado` deja de contener la palabra «borrador». Ese cambio lo deciden los autores.

## Publicación (pendiente, solo con el visto bueno de los autores)
`wrangler.toml` usa un Worker nuevo, `ia-surgery-plastic-anesthesia`. Para publicar hay que crear ese proyecto en Cloudflare con la carpeta raíz `tools/agente_plastica` y poner dos secretos: `ANTHROPIC_API_KEY` y `MEMORIA_ADMIN` (la clave de los autores, 16 letras o más sin tildes; sin ella la memoria queda apagada). El dictado usa Workers AI de Cloudflare, que se cobra aparte de Anthropic.

## Idioma
El archivo de conocimiento está solo en español; en inglés, la IA traduce al responder.
