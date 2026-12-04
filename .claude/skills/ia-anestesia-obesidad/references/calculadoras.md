# Especificación de calculadoras (v1)

## Principios
- Código determinístico en el cliente (funciona sin conexión). El LLM solo explica el resultado y cita el libro; **nunca** produce la cifra.
- Cada fármaco: descriptor de peso usado (PT/PI/PM/PA), dosis/kg, unidades, rango, tope absoluto si existe, capítulo/tabla de origen y «nivel de evidencia» tal como figura en el libro.
- Cada tabla de dosis se transcribe a un archivo de datos versionado (JSON) con la página fuente. Dos anestesiólogos la verifican contra el libro antes de activarla.
- Entradas: sexo, edad, peso, talla; opcionales: creatinina, comorbilidades relevantes. Salidas: descriptores y dosis con advertencias («confirmar con ficha técnica y juicio clínico»).

## Hecho
- Descriptores de peso (`scripts/pesos.py`): IMC, peso ideal (Devine), peso magro (Janmahasatian), peso ajustado (PI + 0,4 × (PT − PI)). Prueba: hombre 175 cm, 140 kg → IMC 45,7; PI 71; PM 78; PA 98 (figura 7.2).

## Por hacer (en este orden)
1. Anestésicos IV de inducción/relajantes/opioides según cap. 8 y cap. 14 (incluye TIVA/TCI: sin reimplementar modelos farmacocinéticos propios; si se muestran, usar los del libro y marcar la fuente).
2. Tromboprofilaxis (cap. 4 y 17): HBPM por peso/IMC según tabla; aviso de función renal.
3. Antibióticos (cap. 7): cefazolina por peso, redosificación a las 4 h.
4. Gestante (cap. 16) y niños (cap. 15): solo cuando las tablas estén transcritas y revisadas.

## Pruebas obligatorias
- Un caso resuelto del libro por cada tabla; casos límite (talla/peso extremos, IMC > 70, edad < 18).
- Pruebas de regresión en cada cambio del archivo de datos.
- Revisión clínica doble y registro de versión de cada tabla.
