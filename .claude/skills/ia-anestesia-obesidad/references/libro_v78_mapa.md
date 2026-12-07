# Mapa del libro v78 (páginas del PDF; 1.ª página de cada capítulo)

Archivos: `Anestesia_y_Obesidad_ES_v78.pdf` (314 págs.) y `Anesthesia_and_Obesity_EN_v78.pdf` (315 págs.). Las páginas son del PDF (no las impresas).

| Cap. | Tema | ES pág. | EN pág. | Autores |
|---|---|---|---|---|
| 1 | Indicaciones y tipos de cirugía bariátrica | 26 | 26 | Hassen |
| 2 | Definición, epidemiología y fisiopatología | 48 | 48 | Burgos, Pantoja |
| 3 | Consulta preanestésica y evaluación de la vía aérea | 59 | 59 | Sinha |
| 4 | Manejo perioperatorio de comorbilidades | 78 | 79 | Insignares, Pantoja |
| 5 | Agonistas GLP-1 y duales GIP/GLP-1 | 91 | 92 | Ruiz, Lopier |
| 6 | POCUS en el paciente con obesidad | 111 | 111 | Alejandrino, Pantoja |
| 7 | Protocolo ERAS y guía rápida | 140 | 140 | Gómez, Pantoja |
| 8 | Posicionamiento, preoxigenación, inducción y farmacología | 152 | 151 | Insignares, Sinha |
| 9 | Vía aérea difícil y ventilación protectora | 163 | 162 | Sinha, Burgos |
| 10 | Fluidoterapia y manejo hemodinámico | 171 | 170 | Pantoja |
| 11 | Analgesia multimodal | 180 | 179 | Pantoja, Hassen |
| 12 | Reversión, extubación segura y complicaciones | 192 | 191 | Insignares, Lopier |
| 13 | Inteligencia artificial perioperatoria | 200 | 199 | Pantoja |
| 14 | TIVA en el paciente con obesidad | 210 | 209 | Ramírez, Pantoja |
| 15 | Anestesia en niños y adolescentes con obesidad | 232 | 232 | Ramírez, Pantoja |
| 16 | La paciente obstétrica con obesidad | 253 | 254 | Pantoja, León |
| 17 | Cuidados posanestésicos, alta y tromboprofilaxis | 273 | 274 | Pantoja |
| 18 | Seguridad en anestesia | 287 | 288 | Barach |
| — | Siglas | 313 | 314 | |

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

## v79: Anexo IA (tras Siglas)
ES págs. 277–306 (A1 278, A2 285, A3 297, A4 300, A5 301, Referencias 303); EN págs. 275–304 (A1 276, A2 283, A3 295, A4 298, A5 299, Referencias 301). El resto del libro conserva la paginación de la v78. Corpus: `corpus/v79/`.
