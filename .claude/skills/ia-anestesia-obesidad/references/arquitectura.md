# Arquitectura propuesta (v1)

- **Cliente:** PWA (web instalable) en iPhone, Android y PC; calculadoras en el navegador (sin conexión). Tiendas de aplicaciones (App Store/Google Play) solo después, con un envoltorio (p. ej. Capacitor) si se justifica: la revisión de aplicaciones médicas puede tardar; dejar semanas de margen.
- **Servidor:** API con autenticación, registro de auditoría (sin datos de pacientes), límites de uso y panel administrativo.
- **Conocimiento:** fragmentos del libro (ES y EN) con metadatos: capítulo, sección, tabla, página, versión del libro. Búsqueda híbrida (semántica + palabras clave). Recuperación obligatoria antes de responder.
- **Modelo de lenguaje:** modelo de frontera vía API; elegir por resultados en el conjunto de evaluación, no por marca. No hace falta entrenar un modelo propio para la v1.
- **Respuesta:** resumen breve + cita (capítulo/tabla/página) + advertencias; si la recuperación no encuentra respaldo, «el libro no cubre esto».
- **Herramientas del agente:** calculadoras (llamadas de función), PubMed opcional (etiquetado como externo), sin otras fuentes en v1.
- **Idiomas:** detección por pregunta; respuesta en el idioma del usuario; glosario ES/EN del libro como restricción.
- **Privacidad:** no pedir ni guardar datos identificables; registrar solo consultas anonimizadas con consentimiento.
- **Costos recurrentes a medir en el piloto:** API del modelo (por consulta), nube/base vectorial, monitoreo, soporte, pagos.
