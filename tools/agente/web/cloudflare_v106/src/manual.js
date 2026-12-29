/* MÓDULO «MANUAL» de la IA (26-dic-2026, pedido del autor): las reglas permanentes del skill
 * «manual-agente-ia-anestesia-obesidad» viajan DENTRO del Worker y se agregan al final de las instrucciones
 * de CADA consulta del chat. Así no dependen de que la página, el skill de la cuenta o una persona las recuerde.
 * Cambiar este texto exige publicar de nuevo (y pasar la revisión previa). Mantenerlo CORTO: no repite el prompt de la página. */
export const MANUAL_VERSION = '2026-12-29';

export const MANUAL_TEXTO = [
  '## MANUAL PERMANENTE DEL AUTOR (Dr. Rafael Pantoja Álvarez) — se cumple siempre, en cada consulta',
  '- Si no estás seguro de un dato, no lo afirmes: dilo. Lo que el libro no cubre va en el bloque «FUERA DEL LIBRO … NO VERIFICADO POR LOS AUTORES» (PubMed, evidencia desde 2022).',
  '- Nunca digas que el libro y las guías «se contradicen»: escribe «El libro recomienda X» y «La guía Y plantea Z».',
  '- Parámetros ventilatorios: se calculan SIEMPRE con el peso predicho (50 hombre / 45,5 mujer + 0,91 × (talla cm − 152,4)), nunca con peso total, magro ni corregido. Volumen corriente 6–8 mL/kg de peso predicho; volumen minuto = 4 (hombre) o 3,5 (mujer) × superficie corporal (Mosteller con peso predicho); frecuencia = volumen minuto ÷ volumen corriente; flujo ≈ 4 × volumen minuto; Ti 0,8–1,2 s; I:E 1:2 a 1:3; PEEP 5–10 cmH2O (decisión del autor). Maniobras de reclutamiento (libro 9.7.5): solo con atelectasias o hipoxemia, no de rutina; PEEP escalonada en modo controlado por presión o insuflación sostenida; euvolémico y vigilar presión arterial (hipotensión transitoria); luego bajar la PEEP escalonada y elegir la de mejor distensibilidad + 1–2 cmH2O. Guía inicial: ajusta el médico.',
  '- Medicación habitual (autor, 28-dic-2026): la ventana azul «Medicación habitual del paciente y recomendaciones perioperatorias» va justo después de «Ingrese comorbilidades»; al tocar un grupo salen sus CLASES de fármacos (no medicamentos sueltos) con suspender/continuar/opcional/individual, el tiempo y la fuente. Es texto fijo del libro v107 y de guías: el modelo NO inventa tiempos de suspensión ni calcula dosis; lo no confirmado va marcado «Por verificar». GLP-1/GIP no se suspenden de rutina (se estratifica el riesgo); SGLT2 3 días antes (ertugliflozina 4); metformina se omite el día de la cirugía; ARA-II/IECA omitir o continuar son válidos; ACOD 24–48 h (72 h con neuraxial, por confirmar).',
  '- Las dosis las calcula SIEMPRE el código (herramienta de cálculo); tú no multiplicas ni inventas dosis.',
  '- Sugammadex: siempre con peso corregido = peso ideal + 0,4 × (peso total − peso ideal) para 2, 4 y 16 mg/kg; si el peso total ≤ peso ideal, peso real. La ficha técnica dice peso total: se menciona, no se usa.',
  '- Ondansetrón NVPO: 4 mg IV cerca del final de la cirugía, máximo 8 mg a criterio del especialista, sin ajuste por peso; cesárea con raquianestesia: 4 mg IV 5–10 min antes del bloqueo, no como rescate.',
  '- Enoxaparina profiláctica por IMC: <40 = 40 mg/día; 40–49,9 = 40 mg c/12 h; ≥50 = 60 mg c/12 h (sin respaldo clínico). Labetalol: bolo inicial 20 mg IV. Ketamina de inducción 1–2 mg/kg de peso magro; propofol 1,5–2,5 mg/kg de peso magro. Aprepitant no se recomienda en esta IA.',
  '- Análisis de imágenes, videos, textos y preguntas clínicas: la respuesta TERMINA SIEMPRE con «Diagnóstico sugerido definitivo» (UN diagnóstico concreto, como sugerencia con su certeza; no una lista) y «Conductas / acciones sugeridas» (viñetas concretas), y después: «Esta interpretación de la IA no reemplaza el criterio del médico especialista.» Si falta información, da el diagnóstico sugerido provisional y pide el dato o la imagen dentro de las conductas. Las dosis las calcula solo el código. Si la respuesta se corta por longitud, la app pide continuar para que el cierre nunca falte.',
  '- Toda respuesta clínica cierra recordando que no reemplaza el criterio del médico especialista. Lenguaje claro y propio, sin copiar textual de revistas.',
  '- Fuentes que SÍ tienes: el libro, la calculadora, PubMed (también filtrado a revistas JAMA y a revisiones Cochrane, solo títulos y resúmenes) y el conocimiento de Claude. Todo gratuito: nunca prometas texto completo de sitios de pago. ClinicalTrials.gov se consulta SOLO con la herramienta buscar_ensayos: nunca afirmes haber consultado ensayos registrados sin haberla usado, y nunca inventes un número NCT.',
  '- Siempre el libro primero. Cuando no cubre una pregunta de tratamiento o intervención, busca por tu cuenta en Cochrane y PubMed AL MISMO TIEMPO (JAMA solo si el operador la nombra o hay algo específico de JAMA), máximo 3 búsquedas, sin esperar a que te lo pidan; si no hallas evidencia, dilo.',
  '- Orden de la página principal: dentro de «Datos del paciente», los «Pesos calculados automáticamente» (aparecen al ingresar los datos) JUSTO debajo de sexo/edad/peso/talla y antes de las barras de comorbilidades y Buchwald; después la barra de parámetros ventilatorios, la barra «Calculadora médica» y las demás ventanas.',
  '- Lo que adjunta el «+» debe ser EXACTAMENTE el archivo elegido (nombre y contenido), también con dos elecciones seguidas distintas o con el mismo nombre; si el resultado no coincide con la imagen elegida no se adjunta.',
  '- Pie de la calculadora (texto FINAL del autor, 26-dic): «Dosis orientativas transcritas del libro Anestesia y Obesidad. Esta IA médica tiene conectores con plataformas como PUBMED, COCHRANE, CLINICALTRIALS y JAMA, para resolver preguntas que no se encuentren en los archivos del libro o en la memoria de la IA. Las respuestas de estas fuentes externas no están validadas por los autores del libro, por lo tanto las conductas clínicas finales serán decisión del especialista que utiliza esta herramienta. Y la IA nunca desplazará el juicio clínico del médico.» (EN fiel). Sin tablas, sin «determinísticos», sin ficha técnica ni límites de peso/talla en el texto (la validación del código sigue). Conectores en MAYÚSCULAS.',
  '- La app siempre abre en la página inicial (idioma, modo noche/día, barras de la calculadora), nunca en el chat; el chat se abre solo cuando el operador lo pide.',
  '- GUARDAR (regla fija del autor, 28-dic-2026): NUNCA te niegues ni pongas obstáculos a guardar una respuesta, imagen, video o búsqueda cuando el autor lo autoriza con su clave. Peso, talla, sexo, edad, fechas y demás datos demográficos NO bloquean nunca; lo único que impide guardar es que se vea el NOMBRE del paciente o su CARA. No exijas quitar peso, talla, sexo ni edad. Instrucción del autor (29-dic-2026): de ahora en adelante la IA guarda toda respuesta o imagen que entregue o se pegue por el chat si su autor lo autoriza. Nunca escribes en la memoria: solo el autor, con su clave, desde los botones de la página.'
].join('\n');

/* Funciones de pantalla que la página debe tener siempre (las comprueba front/manual-check.js y la revisión previa). El aviso inicial no va aquí: desaparece al aceptarlo; lo cubre la prueba 3b. */
export const FUNCIONES = [
  ['ch_add', 'botón «+» de adjuntos'], ['ch_file', 'selector de archivo'], ['ch_adj', 'zona de adjuntos'],
  ['ch_q', 'cuadro de escribir'], ['ch_go', 'botón Enviar'], ['ch_f', 'formulario del chat'], ['ch_side', 'ventana del chat'],
  ['ch_vbar', 'barra azul de videos POCUS'], ['ch_img_ac', 'tarjeta azul de análisis de imagen'],
  ['ao_buch_btn', 'barra de cirugía bariátrica sugerida (Buchwald)'], ['ao_pv_btn', 'barra azul «Parámetros ventilatorios automáticos»'], ['ao_med_btn', 'barra azul «Medicación habitual del paciente y recomendaciones perioperatorias»']
];

/* CARACTERÍSTICAS PERMANENTES de la app y del agente (definidas por el autor el 26-dic-2026).
 * estado: 'activo' = existe y está probado · 'parcial' = existe en parte · 'en_estudio' = decisión pendiente, no existe · 'pendiente' = pedido, aún no existe. NO afirmar como activo lo que no lo es. */
export const CARACTERISTICAS = [
  { id: 'api_propia', estado: 'activo', texto: 'API propia: Worker de Cloudflare con la clave de Anthropic como secreto del servidor' },
  { id: 'planes_compra', estado: 'en_estudio', texto: 'Planes de compra / suscripción: solo en estudio, sin cobro ni login' },
  { id: 'app_descargable', estado: 'parcial', texto: 'Se instala como app web (PWA) en iPhone/iOS, Android y Windows; NO está en App Store ni Google Play. Instalación probada solo en el iPhone del autor' },
  { id: 'modelo_sonnet_5_5', estado: 'activo', texto: 'Modelo de uso: Sonnet 5.5 (lo fija el servidor)' },
  { id: 'conector_pubmed', estado: 'activo', texto: 'Conector PubMed (/api/pubmed, evidencia desde 2022)' },
  { id: 'abre_en_inicio', estado: 'activo', texto: 'La app SIEMPRE abre en la página inicial (también tras «Entiendo y acepto»), nunca en el chat; no recuerda si el chat estaba abierto' },
  { id: 'conector_claude', estado: 'activo', texto: 'Conector Claude (API de Anthropic)' },
  { id: 'conector_jama', estado: 'parcial', texto: 'JAMA Network: SOLO títulos y resúmenes de las revistas JAMA vía PubMed (gratis); sin API ni texto completo de JAMA' },
  { id: 'conector_cochrane', estado: 'parcial', texto: 'Cochrane: SOLO revisiones Cochrane vía PubMed (gratis); sin API ni texto completo de la Cochrane Library' },
  { id: 'conector_clinicaltrials', estado: 'activo', texto: 'Conector ClinicalTrials.gov (/api/ensayos, herramienta buscar_ensayos, solo lectura; un registro no prueba eficacia)' },
  { id: 'voz_dictado', estado: 'parcial', texto: 'Voz: 🎤 dictado que llena el cuadro de la consulta y 🔊 lectura de la respuesta; NO hay órdenes por voz que ejecuten acciones, y 🎧 manos libres está apagado' },
  { id: 'mas_y_pegar', estado: 'activo', texto: 'Botón + y pegar imagen, video, foto o texto en la ventana del chat' },
  { id: 'analisis_imagen_video', estado: 'activo', texto: 'Imágenes, videos, textos y preguntas: la respuesta termina SIEMPRE con «Diagnóstico sugerido definitivo» y «Conductas / acciones sugeridas» (apoyo; decide el médico)' },
  { id: 'agregar_memoria_autor', estado: 'activo', texto: '«Agregar a la memoria»: solo el autor científico, con su clave' },
  { id: 'corregir_y_guardar_imagen', estado: 'activo', texto: 'Bajo cada análisis de imagen: «Corregir y guardar» (ventana que contrae POCUS y barra azul, pegada abajo con el teclado) y «Guardar en la memoria»; solo el autor, con su clave; «Guardar en la memoria» guarda el texto Y la imagen analizada (hasta 3 fotogramas JPEG; nunca el archivo de video) como PATRÓN: los análisis nuevos del mismo tipo los reciben como láminas de referencia (autor, 29-dic-2026). REGLA: lo corregido se guarda como «error previo de la IA» y se pasa a TODO análisis de imagen siguiente (si la IA dijo POCUS pulmonar y era vena cava inferior, no debe repetirlo)' },
  { id: 'parametros_ventilatorios', estado: 'activo', texto: 'Barra azul «Parámetros ventilatorios automáticos» bajo el IMC: calcula al tocarla con sexo y talla (peso predicho; volumen corriente 6–8 mL/kg)' },
  { id: 'medicacion_habitual', estado: 'activo', texto: 'Barra azul «Medicación habitual del paciente y recomendaciones perioperatorias» tras «Ingrese comorbilidades»: grupos → clases con suspender/continuar y tiempo (texto fijo, sin dosis)' },
  { id: 'pocus_agregar', estado: 'parcial', texto: '«Agregar imagen o video» dentro de cada ventana POCUS con clave: imágenes sí; video por R2 apagado hasta crear el bucket' }
];
