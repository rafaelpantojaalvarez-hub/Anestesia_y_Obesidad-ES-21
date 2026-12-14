# Mapa del libro v87 (páginas del PDF; 1.ª página de cada capítulo)

Archivos vigentes: `Anestesia_y_Obesidad_ES_v87.pdf` (356 págs.) y `Anesthesia_and_Obesity_EN_v87.pdf` (357 págs.). Las páginas de esta tabla son del PDF (no las impresas). Comprobado el 14-dic-2026 en los PDF v87: cada capítulo empieza 1 página PDF después que en la v78 por la página «Colaboradores» (pdf 6, sin número impreso, v86); las páginas IMPRESAS del cuerpo no cambiaron desde la v78, así que las citas «cap., tabla, pág.» de la v78 siguen valiendo.

| Cap. | Tema | ES pág. | EN pág. | Autores |
|---|---|---|---|---|
| 1 | Indicaciones y tipos de cirugía bariátrica | 27 | 27 | Hassen |
| 2 | Definición, epidemiología y fisiopatología | 49 | 49 | Burgos, Pantoja |
| 3 | Consulta preanestésica y evaluación de la vía aérea | 60 | 60 | Sinha |
| 4 | Manejo perioperatorio de comorbilidades | 79 | 80 | Insignares, Pantoja |
| 5 | Agonistas GLP-1 y duales GIP/GLP-1 | 92 | 93 | Ruiz, Lopier |
| 6 | POCUS en el paciente con obesidad | 112 | 112 | Alejandrino, Pantoja |
| 7 | Protocolo ERAS y guía rápida | 141 | 141 | Gómez, Pantoja |
| 8 | Posicionamiento, preoxigenación, inducción y farmacología | 153 | 152 | Insignares, Sinha |
| 9 | Vía aérea difícil y ventilación protectora | 164 | 163 | Sinha, Burgos |
| 10 | Fluidoterapia y manejo hemodinámico | 172 | 171 | Pantoja |
| 11 | Analgesia multimodal | 181 | 180 | Pantoja, Hassen |
| 12 | Reversión, extubación segura y complicaciones | 193 | 192 | Insignares, Lopier |
| 13 | Inteligencia artificial perioperatoria | 201 | 200 | Pantoja |
| 14 | TIVA en el paciente con obesidad | 211 | 210 | Ramírez, Pantoja |
| 15 | Anestesia en niños y adolescentes con obesidad | 233 | 233 | Ramírez, Pantoja |
| 16 | La paciente obstétrica con obesidad | 254 | 255 | Pantoja, León |
| 17 | Cuidados posanestésicos, alta y tromboprofilaxis | 274 | 275 | Pantoja |
| 18 | Seguridad en anestesia | 288 | 289 | Barach |
| — | Siglas / Abbreviations | 314 | 315 | |

## Tablas que alimentan las calculadoras (extraer del libro, no de memoria)
- Descriptores de peso y fórmulas: cap. 7, tabla 7.2 (hecho en `scripts/pesos.py`).
- Dosis orientativas de fármacos anestésicos por descriptor: cap. 8 (tabla 8.2).
- Dosis y velocidades de infusión TIVA/TCI: cap. 14 (tablas 14.1–14.7).
- Descriptores y dosis en niños: cap. 15 (tablas 15.3, 15.5).
- Profilaxis tromboembólica: cap. 4 (tabla 4.2) y cap. 17.
- Profilaxis antibiótica: cap. 7, sección 7.2.7 (cefazolina 2 g; 3 g si ≥ 120 kg; repetir cada 4 h).
- Enoxaparina profiláctica por peso en la gestante: cap. 16 (tabla 16.6).
- Predictores de vía aérea difícil: caps. 3 y 9; ecográficos: cap. 6 (tabla 6.2).
- Seguridad y listas de verificación: cap. 18 (tablas 18.1–18.4).

## Advertencias sobre las fuentes
- Hay capas de texto ocultas en PDF (índices, listas de tablas, páginas editadas por superposición): no indexar el PDF sin limpiar.
- Capítulos 16, 17 y 18 y la parte española del capítulo 7 se recompusieron con reportlab; el resto viene del LaTeX original (el autor conserva esos archivos).
- Las referencias nuevas de los capítulos 7, 16 y 18 tienen puntos sin verificar (ver `tools/v78/notas_cap7.md`, `tools/v76/notas_barach.md`).

## Anexo IA en la v87 (tras Siglas)
| Sección | ES pág. impresa | ES PDF | EN pág. impresa | EN PDF |
|---|---|---|---|---|
| Presentación | 277 | 316 | 275 | 317 |
| A1 Vademécum | 278 | 317 | 276 | 318 |
| A2 Atlas de imágenes (A2.1–A2.12) | 285 | 324 | 283 | 325 |
| A3 Escalas y fórmulas | 307 | 346 | 305 | 347 |
| A4 Mapa de actualizaciones | 310 | 349 | 308 | 350 |
| A5 Glosario y preguntas | 312 | 351 | 310 | 352 |
| Referencias del anexo | 313 | 352 | 311 | 353 |

Fuente: `corpus/v87/` (generado con `tools/anexo_ia/build_corpus_v87.py`). El atlas A2 va de la pág. 285 a la 306 en ES y de la 283 a la 304 en EN (A2.8–A2.12 se añadieron en la v86).
