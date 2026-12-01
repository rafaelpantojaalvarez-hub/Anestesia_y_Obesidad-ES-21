# -*- coding: utf-8 -*-
import sys
P = '/home/user/Anestesia_y_Obesidad-ES-21/tools/capitulo18/content_es.py'
s = open(P, encoding='utf-8').read()
E = []
def r(old, new): E.append((old, new))

r(''' ('h1', "18.1.", "La obesidad como problema de seguridad del paciente y del sistema"),''',
''' ('box', "Cómo leer la evidencia de este capítulo", [
   "Cada afirmación lleva una de estas etiquetas; sirven para valorar hasta dónde se puede confiar en cada recomendación.",
   "- <b>Guía o consenso.</b> Recomendación de una sociedad profesional o de un panel de expertos, con su propia graduación.",
   "- <b>Ensayo o revisión sistemática.</b> Ensayos aleatorizados y metaanálisis; se indican la heterogeneidad y la calidad cuando se conocen.",
   "- <b>Datos observacionales.</b> Auditorías, registros, reclamaciones cerradas y estudios de cohortes; muestran asociación, no causalidad.",
   "- <b>Nivel experto.</b> Propuesta de los autores sin datos de resultados: una práctica razonable, no una recomendación validada.",
 ]),
 ('h1', "18.1.", "La obesidad como problema de seguridad del paciente y del sistema"),''')
r("(figura 18.1) {sta}", "(figura 18.1) {hol}")
r("más personal y más espacio.\"),",
  "más personal y más espacio. La extensión SEIPS 3.0 sigue el recorrido del paciente a través de los distintos entornos {car}, lo que encaja con este capítulo: los principales riesgos están en las transiciones (quirófano, URPA, sala, domicilio) más que dentro de una sola sala.\"),")
r("Esquema didáctico basado en el modelo {sta}", "Esquema didáctico basado en el modelo {hol}")
r("(marco conceptual de Reason; nivel experto). El caso clínico del final del capítulo está construido con esa lógica.",
  "(modelo de Reason {rea}). También hay una brecha entre el trabajo imaginado y el trabajo real {hw}: los protocolos de obesidad suponen que están presentes la mesa, la grúa y el personal adecuados, mientras que el turno de noche suele adaptarse a su ausencia, y en esa brecha vive el riesgo. El caso clínico del final del capítulo está construido con esa lógica.")
r("Por eso Safety-II se propone aquí como complemento de la revisión de eventos y no como su sustituto.",
  "Por eso Safety-II {hw} se propone aquí como complemento de la revisión de eventos y no como su sustituto. Una forma práctica y de bajo costo para que los servicios recojan lo que sale bien es el informe de «aprender de la excelencia» (Learning from Excellence) {kel}.")
r("cuatro veces más en la obesidad mórbida;", "cuatro veces más en la obesidad clase 3 (IMC ≥40 kg/m²; NAP4 usó el término «obesidad mórbida»);")
r("el déficit es sistémico y prevenible.\"),",
  "el déficit es sistémico y prevenible. Conviene explicar por qué NAP funciona como método, porque la sección 18.8.2 propone copiarlo: una encuesta nacional de actividad aporta el denominador, un panel multidisciplinario independiente revisa cada caso y los hallazgos se devuelven a escala nacional. Ese método, y no solo las cifras, es lo que Latinoamérica puede adoptar.\"),")
r("y se pierde en la superobesidad con síndrome metabólico, que duplica el riesgo de muerte {gla}. La paradoja no justifica",
  "y se pierde con IMC ≥50 kg/m² y síndrome metabólico, que duplica el riesgo de muerte {gla}. También contribuye el sesgo de selección: los cirujanos y los centros pueden rechazar a los pacientes de mayor riesgo con IMC alto, de modo que quienes llegan a la cirugía están más sanos que el promedio y los resultados agregados parecen mejores que la práctica real. La Comisión de The Lancet Diabetes & Endocrinology de 2025 redefinió la obesidad clínica y preclínica más allá del IMC {rub25}, lo que apoya el argumento de que el IMC por sí solo es un mal descriptor del riesgo. La paradoja no justifica")
r("con la financiación de quienes recogen los datos como obstáculo {kif}. No encontré datos de resultados anestésicos específicos de la obesidad en países de ingresos bajos; por eso",
  "con la financiación de quienes recogen los datos como obstáculo {kif}. En el African Surgical Outcomes Study, la mortalidad hospitalaria tras la cirugía fue el doble del promedio mundial a pesar de una población más joven y de menor riesgo, y la mayoría de las muertes siguió a complicaciones, una señal de fallo en el rescate {asos}. Los Planes Nacionales de Cirugía, Obstetricia y Anestesia (NSOAP) son la vía de política pública que recomienda la Lancet Commission on Global Surgery para cerrar esas brechas {mea}. No se identificaron datos de resultados anestésicos específicos de la obesidad en países de ingresos bajos; por eso")
r("y se audita el cumplimiento {als,hab}.",
  "y se audita el cumplimiento {als,hab}. En Ontario, la adopción obligatoria de la lista no produjo una caída significativa de la mortalidad {urb}; junto con el estudio original, esto muestra que importa más cómo se implementa la lista que su existencia, y un análisis cualitativo del programa de Michigan describe las condiciones del contexto que explican una implementación eficaz {dix}.")
r("La lista debe completarse en su fondo y no como un trámite.\"),",
  "La lista debe completarse en su fondo y no como un trámite. En el paciente con obesidad, es preferible añadir los ítems de obesidad a la verificación de entrada (sign-in) de la OMS ya existente en lugar de crear una lista paralela.\"),")
r("no encontré ensayos específicos de obesidad, por lo que la recomendación es de nivel experto.\"),",
  "no se identificaron ensayos específicos de obesidad, por lo que la recomendación es de nivel experto. La simulación in situ puede además funcionar como sonda del sistema: detecta amenazas latentes para la seguridad, por ejemplo una extensión de mesa que falta, una grúa que no alcanza o un kit de acceso quirúrgico que no está en la sala {pat}. Se recomienda un simulacro bariátrico sin aviso dos veces al año en el quirófano, la URPA y la sala, con los hallazgos registrados como notificaciones de seguridad (nivel experto); programas de entrenamiento de equipos como TeamSTEPPS tienen una base de evidencia más amplia {tst}.\"),")
r("dedica secciones a los factores humanos y al entrenamiento {ahm}.\"),",
  "dedica secciones a los factores humanos y al entrenamiento {ahm}. El papel debe ser interprofesional, porque las enfermeras, los técnicos de quirófano y los camilleros asumen buena parte del riesgo de la movilización.\"),\n"
  " ('box', \"Descripción del puesto del líder de obesidad en anestesia (propuesta de nivel experto)\", [\n"
  "   \"- <b>Tiempo protegido</b> en el plan de trabajo.\",\n"
  "   \"- <b>Auditoría del equipo:</b> mesa, grúa, kit de vía aérea y monitores revisados según la tabla 18.1.\",\n"
  "   \"- <b>Calendario de formación:</b> talleres de simulación, de movilización de pacientes y de vía aérea.\",\n"
  "   \"- <b>Revisión de casos:</b> debriefing de eventos críticos y de casi eventos.\",\n"
  "   \"- <b>Datos e indicadores:</b> informes periódicos al servicio (sección 18.8.1).\",\n"
  "   \"- <b>Vínculo</b> con los equipos de cirugía, de enfermería y de camilleros.\",\n"
  " ]),")
r("expone a lesiones musculoesqueléticas (nivel experto; no revisé datos específicos en esta edición).\"),",
  "expone a lesiones musculoesqueléticas. Los programas de movilización segura de pacientes y el equipo de elevación reducen las lesiones del personal, y la guía NIOSH fija un máximo recomendado de unos 35 lb (16 kg) para levantar manualmente a un paciente {wat}. La lesión del personal es también un problema de seguridad del paciente, por las bajas y la falta de personal.\"),")
r("agujas intraóseas de longitud adecuada\"]],",
  "agujas intraóseas de longitud adecuada\"],\n    [\"Imagen\",\"Límites de peso de las mesas de TC y RM y diámetro del túnel comprobados de antemano\"],\n    [\"Instalaciones\",\"Puertas, ascensores, baños y morgue aptos para pacientes bariátricos\"]],")
r(''' ('h2', "18.4.2.", "Entornos de recursos limitados y estándares OMS-WFSA"),''',
''' ('p', "Una lista de equipo no equivale a tener el equipo disponible a las 02:00. Para cada elemento conviene registrar quién lo revisa, con qué frecuencia y dónde se guarda; una ronda mensual de «preparación bariátrica» con una lista de comprobación sencilla es una defensa práctica y auditable."),
 ('h2', "18.4.2.", "Entornos de recursos limitados y estándares OMS-WFSA"),''')
r("para la práctica segura de la anestesia son la referencia mínima.", "para la práctica segura de la anestesia son la referencia mínima {gel}.")
r("no una recomendación validada.\"),",
  "no una recomendación validada.\"),\n ('p', \"Algunas filas pueden relacionarse con los niveles de los estándares OMS-WFSA {gel}. La oximetría con alarma audible, la medición de la presión arterial, la presencia continua de un profesional formado y una zona de recuperación con oxígeno, aspiración y medios de ventilación son MUY RECOMENDADAS (el equivalente funcional de los estándares obligatorios); la capnografía de onda, la monitorización neuromuscular y la alarma de falla del suministro de oxígeno son RECOMENDADAS. No se verificaron los niveles de las demás filas (equipo de vía aérea, técnica). El programa de oxímetros de Lifebox es un ejemplo de mínimo viable.\"),")
r("aquí se resumen desde la perspectiva de las defensas del sistema (tabla 18.3).\"),",
  "aquí se resumen desde la perspectiva de las defensas del sistema (tabla 18.3). Las defensas no tienen la misma fuerza, según la jerarquía de controles (ISMP): las funciones de forzamiento y la automatización son las más fuertes, seguidas de la estandarización y las listas de verificación, y después las reglas y la formación. La mayoría de las defensas que se enumeran aquí están en el extremo más débil. Son ejemplos de defensas fuertes los campos de la historia clínica electrónica que obligan a registrar talla y peso y calculan automáticamente el peso ideal y el magro, las bibliotecas de las bombas inteligentes con límites para la obesidad, las concentraciones estándar de fármacos y la capnografía integrada en la cama de la URPA y de la sala.\"),")
r("80 pacientes con obesidad mórbida", "80 pacientes con obesidad clase 3")
r("no incluye la dieta líquida {elb} (capítulos 5 y 6).\"),",
  "no incluye la dieta líquida {elb} (capítulos 5 y 6). La conciliación de la medicación es otro punto de seguridad: muchos pacientes obtienen estos fármacos de forma privada, por internet o como preparados magistrales y no lo refieren, por lo que la valoración preanestésica debe preguntar específicamente por los fármacos privados o compuestos para bajar de peso. La agencia británica MHRA emitió en 2025 una advertencia sobre el riesgo de aspiración a pesar del ayuno {mhra}.\"),")
r("[\"Fallo en el rescate\",\"Taquicardia como signo precoz de fuga\",",
  "[\"Fallo en el rescate\",\"Hospitales con tasas de complicaciones similares difieren en la mortalidad por el rescate {gha}; taquicardia como signo precoz de fuga\",")
r("analgesia neuroaxial precoz (capítulo 16).\"),",
  "analgesia neuroaxial precoz (capítulo 16).\"),\n"
  " ('box', \"Anestesia neuroaxial: seguridad de la cadena de suministro\", [\n"
  "   \"Los brotes de meningitis fúngica en México (Durango, 2022-23, y Matamoros, 2023) siguieron a anestesias espinales, muchas en pacientes obstétricas, y se vincularon con fármacos e insumos contaminados. Un capítulo que promueve las técnicas neuroaxiales precoces en la obesidad obstétrica debe añadir por ello salvaguardas en la cadena de suministro (nivel experto):\",\n"
  "   \"- <b>Origen de los fármacos:</b> proveedores autorizados y verificación del producto.\",\n"
  "   \"- <b>Viales de un solo uso,</b> sin compartirlos entre pacientes.\",\n"
  "   \"- <b>Preparación aséptica</b> de los fármacos y los insumos neuroaxiales.\",\n"
  "   \"- <b>Trazabilidad:</b> registrar los lotes usados en cada paciente para responder con rapidez ante una alerta.\",\n"
  " ]),")
r("<b>Cirugía urgente y superobesidad.</b>", "<b>Cirugía urgente e IMC ≥50 kg/m².</b>")
r("No encontré estudios específicos sobre desastres o incidentes con víctimas múltiples en pacientes con obesidad; es razonable que los planes de contingencia incluyan la capacidad bariátrica (camillas, grúas, ambulancias y mesas) y la formación del personal (nivel experto).\"),",
  "No se identificaron estudios específicos sobre desastres o incidentes con víctimas múltiples en pacientes con obesidad; es razonable que los planes de contingencia incluyan la capacidad bariátrica (camillas, grúas, ambulancias y mesas) y la formación del personal (nivel experto). Los planes de evacuación hospitalaria (incendio, inundación, corte de energía) suelen suponer que los pacientes pueden bajarse por las escaleras; los pacientes con obesidad grave necesitan trineos de evacuación, más personal por paciente y un traslado precoz. Los pacientes bariátricos deben incluirse en los simulacros de sobrecarga y de evacuación y en los acuerdos de traslado con los hospitales receptores; las evacuaciones durante el huracán Katrina mostraron lo difícil que resulta cuando no están planificadas (nivel experto).\"),")
r("sigan un formato estructurado con el plan de vía aérea, las dosis, los eventos y el plan de vigilancia (nivel experto).\"),",
  "sigan un formato estructurado con el plan de vía aérea, las dosis, los eventos y el plan de vigilancia (nivel experto). El programa I-PASS redujo los errores médicos un 23 % y los eventos adversos prevenibles un 30 % {ips}, y un traspaso estructurado del quirófano a la UCI, modelado en las paradas en boxes de la Fórmula 1 y en la aviación, mejoró la calidad del traspaso {cat}. Se sugiere un mínimo de cinco elementos para el paciente con obesidad (nivel experto):\"),\n"
  " ('bul', [\n"
  "  \"Grado y plan de vía aérea.\",\n"
  "  \"Dosis por descriptor de peso.\",\n"
  "  \"AOS y CPAP.\",\n"
  "  \"Eventos durante el caso.\",\n"
  "  \"Nivel de vigilancia, con criterios de escalamiento.\",\n"
  " ]),")
r("y sin apoyo respiratorio; la capnografía continua", "y sin apoyo respiratorio {bol}; la capnografía continua")
r("cuando se suspende el oxígeno {cha}.\"),",
  "cuando se suspende el oxígeno {cha}. En un estudio antes-después en una sala quirúrgica, la vigilancia continua con oximetría redujo los eventos de rescate y los traslados a UCI {tae}, y la puntuación PRODIGY puede ayudar a seleccionar quién necesita monitorización continua {kha}. La vigilancia solo funciona con umbrales de alarma ajustados, para limitar la fatiga de alarmas, y un responsable definido que responda (nivel experto).\"),")
r("El fallo en el rescate es la incapacidad de reconocer y tratar a tiempo el deterioro. En 500 pacientes",
  "El fallo en el rescate es la incapacidad de reconocer y tratar a tiempo el deterioro. El estudio fundacional encontró que los hospitales con mortalidad quirúrgica alta y baja tenían tasas de complicaciones similares; la diferencia estaba en el rescate {gha}, el argumento más sólido para invertir en los sistemas posoperatorios. En 500 pacientes")
r("('p', \"Indicadores propuestos (a adaptar localmente): porcentaje de pacientes con IMC y STOP-Bang registrados, plan de vía aérea y briefing específico, TOF ≥0,9 documentado antes de extubar, desaturaciones < 90 % en la inducción y la URPA, reintubación no planificada, uso de naloxona, activaciones del equipo de respuesta rápida en las primeras 24 horas, ingreso no planificado en UCI, tromboembolismo a 30 días, lesiones por posición y debriefing tras eventos críticos. En NAP7,",
  "('p', \"Indicadores propuestos (a adaptar localmente), organizados según las categorías de Donabedian, cada uno con su numerador y su denominador:\"),\n"
  " ('bul', [\n"
  "  \"<b>Estructura.</b> Equipo bariátrico disponible (tabla 18.1) y revisado cada mes; capnografía en la URPA y la sala; líder de obesidad designado.\",\n"
  "  \"<b>Proceso.</b> Porcentaje de pacientes con IMC y STOP-Bang registrados, plan de vía aérea y briefing específico, TOF ≥0,9 documentado antes de extubar, traspaso estructurado y debriefing tras eventos críticos.\",\n"
  "  \"<b>Resultado.</b> Desaturaciones < 90 % en la inducción y la URPA, reintubación no planificada, uso de naloxona, activaciones del equipo de respuesta rápida en las primeras 24 horas, ingreso no planificado en UCI, tromboembolismo a 30 días y lesiones por posición.\",\n"
  "  \"<b>Medidas de equilibrio.</b> Cancelaciones o rechazos de pacientes con IMC alto, para que las mejoras de seguridad no se logren excluyendo pacientes.\",\n"
  " ]),\n"
  " ('p', \"Todo indicador debe estratificarse por clase de IMC, porque las tasas agregadas ocultan desigualdades, y mostrarse a lo largo del tiempo con gráficos de seguimiento o control estadístico de procesos en lugar de promedios anuales. En NAP7,")
r("No encontré publicaciones sobre un registro de resultados anestésicos de la Confederación Latinoamericana de Sociedades de Anestesiología (CLASA) con datos de obesidad.",
  "No se identificaron publicaciones sobre un registro de resultados anestésicos de la Confederación Latinoamericana de Sociedades de Anestesiología (CLASA) con datos de obesidad.")
r("y mortalidad (propuesta de nivel experto).\"),",
  "y mortalidad (propuesta de nivel experto). Conviene tomar dos elementos prestados: los métodos de tipo NAP (un denominador de encuesta de actividad más la revisión por panel de los eventos graves) y las definiciones estándar de resultados de la iniciativa StEP-COMPAC {myl}, para que los datos sean comparables internacionalmente. El registro necesita además gobernanza: protección de datos, aprobación ética y retroalimentación a los hospitales participantes.\"),")
r("revisión de la calidad {acs}. En Colombia,",
  "revisión de la calidad {acs}. La acreditación puede ampliarse más allá de los programas bariátricos: la acreditación hospitalaria (Joint Commission International, DNV y esquemas nacionales como el Sistema Único de Acreditación de Colombia, gestionado a través de ICONTEC) y los centros de excelencia de IFSO y de la Surgical Review Corporation son una palanca para que los estándares de preparación bariátrica (equipo, líder, indicadores) sean obligatorios y no opcionales (nivel experto). En Colombia,")
r("Un metaanálisis de 43 estudios sobre la predicción de la hipotensión intraoperatoria encontró que el índice de predicción de hipotensión (HPI) redujo la duración de la hipotensión y tuvo un ABC-ROC de 0,89, frente a 0,79 en otros modelos, en los que no está claro si reducen la hipotensión {moh}. Un ensayo pequeño (34 pacientes) redujo los eventos de hipotensión sin diferencias en los resultados clínicos {sri}. Las revisiones recientes proponen",
  "Toda defensa basada en IA conlleva sus propios riesgos de factores humanos: sesgo de automatización (seguir a la herramienta cuando se equivoca), fatiga de alertas, pérdida de habilidades y responsabilidad poco clara cuando la persona ignora o sigue a la herramienta. Las revisiones recientes proponen")
r("No encontré modelos validados específicamente en pacientes con obesidad;", "No se identificaron modelos validados específicamente en pacientes con obesidad;")
r("no encontré estudios de divulgación específicos del paciente con obesidad (nivel experto).\"),",
  "no se identificaron estudios de divulgación específicos del paciente con obesidad (nivel experto). Tres elementos basados en la evidencia la refuerzan: los programas de comunicación y resolución, como el kit CANDOR de la AHRQ para la divulgación {cdr}; el apoyo a los profesionales tras un evento (segundas víctimas) dentro de una cultura justa (Just Culture); y la respuesta rápida activada por la familia («Condition H»), que encaja con el énfasis del capítulo en la participación del paciente en el escalamiento.\"),")
r("La tabla 18.4 propone una lista de verificación basada en la evidencia, para adaptar al protocolo institucional.",
  "La tabla 18.4 propone una lista de verificación informada por la evidencia, que no ha sido validada, para adaptar al protocolo institucional. Antes de usarla conviene probarla localmente en cuanto a su usabilidad y pilotarla, incorporar sus ítems a la lista de la OMS y a la historia clínica electrónica, y auditar que se complete en el fondo y no solo con marcas.")
r("  \"<b>Personas.</b> Anestesiólogo en formación",
  "  \"<b>Primera decisión del sistema.</b> ¿Debía operarse a la paciente un sábado por la noche? Si es clínicamente seguro diferir a una lista diurna con supervisión (principio NCEPOD), diferir elimina varias fallas latentes a la vez.\",\n  \"<b>Personas.</b> Anestesiólogo en formación")
r("sin buscar culpables individuales.\",",
  "sin buscar culpables individuales.\",\n  \"<b>Cerrar el círculo.</b> Definir quién dirige el debriefing, qué se notifica, qué cambia después (por ejemplo, guardar las extensiones laterales en el quirófano y tener capnografía en la sala) y cómo se apoya al residente.\",")
r("lección {sta}.\", 'fig18_5.jpg'", "lección {hol}.\", 'fig18_5.jpg'")
r("de modo que no dependan de una persona atenta.\"),",
  "de modo que no dependan de una persona atenta. Para recoger y difundir este éxito, puede redactarse como un informe de «aprender de la excelencia» y compartirse en la reunión del servicio, de modo que la lección Safety-II se convierta en rutina {kel}.\"),")
r("{sta,duf,bir}", "{hol,duf,bir}")
r("\"La paradoja de la obesidad no autoriza a relajar la seguridad, y el sesgo por peso la degrada {cul,cro}.\",",
  "\"La paradoja de la obesidad no autoriza a relajar la seguridad, y el sesgo por peso la degrada {cul,cro}.\",\n   \"Eliminar por diseño la dependencia de la vigilancia individual: las funciones de forzamiento, el equipo estándar y las reglas de programación superan a los actos heroicos.\",\n   \"Medir lo que importa, estratificar por clase de IMC y devolver los resultados a los equipos.\",")

for old, new in E:
    n = s.count(old)
    if n != 1:
        print('FALLO', n, old[:90]); sys.exit(1)
    s = s.replace(old, new)
open(P, 'w', encoding='utf-8').write(s)
print('ES ok', len(E))
