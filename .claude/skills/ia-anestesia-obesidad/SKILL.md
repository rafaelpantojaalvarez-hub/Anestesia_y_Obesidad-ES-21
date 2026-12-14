---
name: ia-anestesia-obesidad
description: Guía para construir el agente "IA de Anestesia y Obesidad" a partir del libro v87 (ES/EN, con Anexo IA A1–A5 y videos POCUS). Úsala cuando se trabaje en el agente de IA del libro: arquitectura (RAG con citas), calculadoras de dosis, chatbot, apps (web/PWA, móvil, PC), idiomas ES/EN, seguridad clínica, evaluación, plan y presupuesto, o la propuesta a la Universidad Simón Bolívar y el lanzamiento en CLASA Lima 2027.
---

# Skill de IA de Anestesia y Obesidad

Proyecto: convertir el libro **Anestesia y obesidad / Anesthesia and Obesity (v87, con Anexo IA)** del Dr. Rafael Pantoja en un agente de IA de consulta rápida para anestesiólogos que atienden pacientes con obesidad. Nombre de trabajo: **«IA de Anestesia y Obesidad»**. Idiomas: español e inglés (el portugués queda para después; el libro no existe aún en portugués).

## Versión vigente (14-dic-2026): libro v87 + herramienta publicada
- **Libro:** `Anestesia_y_Obesidad_ES_v87.pdf` (356 págs.) y `Anesthesia_and_Obesity_EN_v87.pdf` (357 págs.). Trabajar siempre con la última versión que indique `README.md`.
- **Corpus de búsqueda:** `corpus/v87/` (`tools/anexo_ia/build_corpus_v87.py`; mismo texto que v80, cotejado con los PDF v87; páginas impresas iguales; PDF +1 desde la pág. 6 por «Colaboradores»). Buscador: `tools/agente/buscador.py` (cita «Libro v87 …»).
- **App publicada** «Chat y Calculadora Médica» (pública): https://claude.ai/artifact/1K4hC3VB7HMHEMDkBQTiZT — slug `0285a9e9-25ba-45a0-b3d7-b58c3b3aff9e`, versión 1797218180-cc37. Chat con citas del libro v87, calculadora, análisis de imágenes (criterios del atlas A2), videos POCUS, modo nocturno automático 20:00–06:00, exportar CSV con la capacidad `downloads`. Archivos de la app en `tools/agente/web/` (corpus_v79.js = nombre histórico, contenido v87; criterios_imagen.js; anexo_a1.js); cambios de la página en `tools/agente/web/parches_publicacion/` (leer su README antes de republicar).
- **Videoteca POCUS** (pública): https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed — los `#id` están impresos en los QR del libro: no cambiarlos.
- **Design system** (privado): https://claude.ai/artifact/MXJ7uqFZUoXRPdS8paWKnR (colores, tipografía y componentes del libro, la app y la videoteca).

## Hito fijo
Lanzamiento en el **XXXIX Congreso Latinoamericano de Anestesiología (F.CLASA), Lima, 5–8 mayo 2027** (fecha verificada en el sitio del congreso, dic 2026). Desde el 4 dic 2026 quedan unas 22 semanas, no 8.

## Reglas que no se negocian
1. **El libro es la fuente de verdad.** Toda respuesta clínica debe citar capítulo/sección/tabla de la v87 (incluido el Anexo IA) o una referencia del propio libro. Si el libro no lo cubre, el agente lo dice y no inventa.
2. **Las dosis nunca las genera el modelo de lenguaje.** Las calcula código determinístico (`scripts/pesos.py` y las tablas de los capítulos 4, 7, 8, 14, 15, 16 y 17), con pruebas unitarias contra ejemplos del libro y revisión de dos anestesiólogos.
3. **Sin diagnóstico por imagen en la versión 1.** ECG, radiografía de tórax y fotos de cuello/ecografías de vía aérea son fase 2 (ver `references/seguridad_regulacion.md`). En v1 la valoración de vía aérea se hace con **predictores ingresados a mano** (capítulos 3, 6 y 9), no con fotos.
4. **Es apoyo a la decisión, no sustituye el juicio clínico.** Aviso visible, sin datos identificables del paciente.
5. **Lo no verificado se marca.** El agente y la documentación distinguen «dato del libro», «dato de una fuente externa verificada» y «sin verificar».
6. **Dos idiomas desde el primer día** (ES/EN), con terminología del libro (peso total/ideal/magro/ajustado; AR-GLP-1; SAOS/OSA).

## Qué incluye la versión 1 (apta para mayo 2027)
- Chatbot con búsqueda sobre el libro (RAG) y citas trazables a capítulo y página.
- Calculadoras: descriptores de peso (hecha como referencia), dosis de fármacos IV por descriptor, tromboprofilaxis y antibióticos según el libro.
- Listas guiadas: preoperatorio inmediato (cap. 7), vía aérea (caps. 3 y 9), seguridad (cap. 18).
- Conectores externos opcionales (PubMed) solo para ampliar, siempre etiquetados como fuente externa.
- App web instalable (PWA) en iPhone, Android y PC; calculadoras que funcionan sin conexión.

## Flujo de trabajo para quien construya
1. Leer `references/libro_v87_mapa.md` (mapa de capítulos, Anexo IA y tablas fuente).
2. Usar el **texto limpio** de `corpus/v87/` (no extraer de nuevo del PDF). Ojo: los PDF v78–v87 contienen capas de texto ocultas en algunas páginas (índices, listas de tablas y páginas editadas por superposición); extraer el texto desde el PDF produce duplicados.
3. Implementar y probar calculadoras según `references/calculadoras.md`.
4. Montar RAG + citas según `references/arquitectura.md`.
5. Evaluar con `references/evaluacion.md` antes de cualquier piloto.
6. Planificar según `references/plan_presupuesto.md`.

## Archivos
- `references/libro_v87_mapa.md` · `references/calculadoras.md` · `references/arquitectura.md`
- `references/seguridad_regulacion.md` · `references/evaluacion.md` · `references/plan_presupuesto.md`
- `scripts/pesos.py` (descriptores de peso con prueba contra la figura 7.2 del libro)
