---
title: "Servidor de «Otros medicamentos» — diseño y costo estimado"
subtitle: "IA de Anestesia y Obesidad · Calculadora médica"
---

# 1. Para qué sirve

Hoy la consulta de fármacos fuera del libro la hace Claude **con la cuenta de quien abre la página**. Quien no tiene cuenta de claude.ai no puede usarla. Con un servidor propio, **cualquier usuario autorizado** escribe el fármaco y recibe bolo y mantenimiento, sin cuenta de Claude. El servidor consulta a Claude por él y guarda la clave de acceso, que nunca llega al celular.

# 2. Cómo funciona

1. El operador ingresa sexo, edad, peso y talla. La página calcula los pesos (ideal, magro, ajustado) **en el propio dispositivo**, como ahora.
2. Escribe el fármaco en «Otros medicamentos».
3. La página envía al servidor **solo el nombre del fármaco y el idioma**. No envía peso, talla, edad ni nada que identifique al paciente.
4. El servidor revisa su memoria («caché»). Si ya consultó ese fármaco, responde al instante y **sin costo**.
5. Si no, consulta a Claude (API de Anthropic) con instrucciones fijas y pide una respuesta con **formato estricto** (esquema JSON): columna bolo o mantenimiento, dosis mínima y máxima, unidad, peso recomendado (real, ideal, magro o ajustado), vía, tope, referencias y advertencias.
6. El servidor **valida** la respuesta (unidades permitidas, números positivos, máximo ≥ mínimo) y la guarda en caché.
7. La página recibe las dosis **por kilo** y hace ella misma la multiplicación por el peso, como ahora. El cálculo sigue siendo determinístico.
8. La fila sale marcada como fuente externa, no validada, en la última columna.

Dato clave: las dosis por kilo **no dependen del paciente**. Por eso la caché por fármaco es segura y muy eficaz.

# 3. Piezas del servidor

| Pieza | Qué hace |
|---|---|
| Punto de acceso `POST /api/otros` | Recibe `{fármaco, idioma}`; devuelve el JSON validado |
| Llamada a Claude | Modelo recomendado `claude-opus-5-5`, razonamiento adaptativo, esfuerzo medio o alto, formato estricto, respaldo automático ante rechazos de seguridad |
| Caché | Clave: fármaco normalizado + idioma + versión de las instrucciones. Vigencia sugerida: 30 días |
| Validación | Rechaza unidades no permitidas, valores no numéricos o incoherentes; nunca inventa una dosis |
| Control de acceso | Código de acceso por usuario (lista de colegas autorizados), límite de consultas por persona y por minuto, solo desde tu dominio |
| Registro | Guarda fármaco, fecha y versión. **No guarda datos de pacientes** |
| Tope de gasto | Límite mensual de gasto configurado en la cuenta de la API |
| Clave de la API | Variable secreta en el servidor. Nunca en la página |

## Dónde alojarlo (opciones)

- **Función en la nube (por ejemplo Cloudflare Workers o Google Cloud Run):** sin servidor que mantener; incluye caché simple. Recomendado.
- **Servidor propio de la universidad:** posible, pero exige mantenimiento y seguridad.

La página ya no viviría como artefacto de claude.ai, sino en **tu propio dominio** (por ejemplo, calculadora.tudominio.com).

# 4. Seguridad clínica

- Las dosis externas **nunca se mezclan** con las del libro y siempre llevan la advertencia de fuente externa no validada.
- Cada respuesta incluye referencias; si el modelo no conoce una referencia con certeza, lo dice, y la página lo muestra tal cual.
- Si el fármaco no se reconoce o no hay dosis establecida, la respuesta es «sin dosis establecida». No se rellena.
- **Etapa futura:** un panel donde dos anestesiólogos revisen las entradas más consultadas. Las aprobadas pasarían de «externa no validada» a «revisada», con el mismo control de cambios que el libro.
- **Etapa futura:** agregar búsqueda en la web (herramienta del servidor) para que las referencias sean enlaces reales de 2022 en adelante. No incluida en el costo de abajo: su precio hay que verificarlo.
- Antes de elegir modelo definitivo: prueba de 30 fármacos conocidos, comparada con tu criterio clínico y con fuentes de referencia, para los tres modelos candidatos.

# 5. Privacidad y regulación

- No se envían datos del paciente: solo el nombre del fármaco.
- Política de privacidad y términos de uso visibles en la página.
- Una herramienta pública que entrega dosis generadas por IA puede considerarse software médico en tu país. **Consultar a un asesor regulatorio y a la oficina jurídica de la universidad antes de abrirla al público.** Mientras tanto, un acceso restringido a colegas con código es un paso intermedio razonable, sujeto a esa misma consulta.

# 6. Costo estimado

**Advertencia:** son estimaciones. No pude medir una consulta real porque no tengo una clave de la API. Supuestos: unas 800 unidades de texto de entrada (las instrucciones) y entre 700 y 2.200 de salida, incluyendo el razonamiento del modelo. Se debe confirmar con las cifras de uso reales en la primera semana de pruebas.

Precios por millón de unidades (entrada / salida), tomados de la tabla de precios vigente de Anthropic a noviembre de 2026; confirmar en la página oficial antes de decidir:

| Modelo | Entrada | Salida | Costo por consulta sin caché | Por 1.000 consultas |
|---|---|---|---|---|
| Haiku 5.5 | 0,10 USD | 0,50 USD | 0,0004 – 0,0012 USD | 0,4 – 1,2 USD |
| Sonnet 5.5 | 2 USD | 10 USD | 0,009 – 0,024 USD | 9 – 24 USD |
| **Opus 5.5 (recomendado)** | 4 USD | 20 USD | 0,017 – 0,047 USD | 17 – 47 USD |

## Costo mensual según el uso (Opus 5.5)

| Consultas al mes | Sin caché | Con caché (70 % de aciertos) |
|---|---|---|
| 1.000 | 17 – 47 USD | 5 – 14 USD |
| 10.000 | 170 – 470 USD | 51 – 141 USD |
| 100.000 | 1.700 – 4.700 USD | 510 – 1.410 USD |

Con Sonnet 5.5 los valores son aproximadamente la mitad.

## Otros costos (orden de magnitud, verificar)

- Alojamiento del servidor: entre 0 y 25 USD al mes para este volumen.
- Dominio: unos 10 a 15 USD al año.
- Revisión legal y regulatoria: depende del asesor; es el costo principal antes de abrirla al público.

## Lectura práctica

Para un grupo de colegas y el ensayo de dos semanas, el uso sería de decenas o pocos cientos de consultas al mes: **menos de 15 USD mensuales** con Opus 5.5 incluso sin caché. El costo solo se vuelve relevante con uso masivo, y ahí la caché y un tope de gasto lo controlan.

# 7. Pasos para construirlo

1. Crear la cuenta de la API de Anthropic a tu nombre, activar un tope de gasto mensual y generar la clave (la ingresas tú; yo no la veo).
2. Yo construyo el servidor, la caché y la validación, y adapto la página para llamarlo.
3. Prueba con 30 fármacos y comparación de modelos.
4. Despliegue con acceso restringido por código.
5. Consulta regulatoria antes de cualquier apertura pública.
6. Si Vera Health responde con la clave, se agrega como segunda fuente sin cambiar el diseño.
