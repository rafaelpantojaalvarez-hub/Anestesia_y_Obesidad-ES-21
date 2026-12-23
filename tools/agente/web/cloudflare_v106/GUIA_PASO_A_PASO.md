# Guía paso a paso: poner «AI Anesthesia & Obesity» en Cloudflare

Para hacerla desde el iPhone o el computador, sin saber programar. Tiempo: unos 20 minutos.

**Lo que ya tiene:** cuenta de Cloudflare, cuenta de GitHub, y su clave de la API de Anthropic guardada en la nota bloqueada del iPhone.

**Regla de oro:** la clave solo se pega en UN lugar (el panel de Cloudflare, paso 3). No la escriba en el chat con Claude, ni en correos, ni en GitHub. Si alguna vez la comparte por error, entre a la consola de Anthropic, bórrela y cree otra.

---

## Paso 1. Conectar su repositorio de GitHub a Cloudflare

1. Entre a **dash.cloudflare.com** (con su cuenta de Google).
2. Abra el menú y toque **Workers y Pages** (en inglés: *Workers & Pages*).
3. Toque **Crear aplicación** (*Create application*).
4. Elija **GitHub**. Si le pide permiso, toque **Autorizar** y, cuando GitHub le pregunte, elija **solo el repositorio `Anestesia_y_Obesidad-ES-21`**.
5. Seleccione ese repositorio en la lista.

## Paso 2. Llenar los datos del proyecto

En la pantalla de configuración escriba exactamente esto:

| Campo | Qué poner |
|---|---|
| Nombre del proyecto | `ai-anestesia-obesidad` (igual, sin cambiar nada) |
| Rama de producción (*Production branch*) | `claude/project-thread-v0oucq` (la carpeta solo existe en esa rama; si deja `main`, falla con «no se encontró el directorio raíz») |
| Directorio raíz (*Root directory*), dentro de «Opciones avanzadas» | `tools/agente/web/cloudflare_v106` |
| Comando de compilación (*Build command*) | déjelo **vacío** |
| Comando de implementación (*Deploy command*) | `npx wrangler deploy` |

Toque **Guardar e implementar** (*Save and Deploy*). Espere 1 a 3 minutos. Cuando termine verá un enlace parecido a `https://ai-anestesia-obesidad.SU-NOMBRE.workers.dev`.

> Si abre ese enlace ahora, la página aparece, pero el chat dirá que falta la clave. Es normal: sigue el paso 3.

## Paso 3. Pegar su clave de Anthropic (el secreto)

1. En Cloudflare entre a **Workers y Pages** → toque **ai-anestesia-obesidad**.
2. Toque **Configuración** (*Settings*) → **Variables y secretos** (*Variables and Secrets*) → **Agregar** (*Add*).
3. En **Tipo** elija **Secreto** (*Secret*). **No** elija «Texto».
4. En **Nombre** escriba exactamente: `ANTHROPIC_API_KEY`
5. En **Valor** pegue la clave: abra su nota bloqueada, mantenga presionada la clave, toque **Copiar**, vuelva a Cloudflare, mantenga presionado el campo y toque **Pegar**.
6. Toque **Implementar** o **Guardar** (*Deploy / Save*).

Los nombres de los botones pueden cambiar un poco, pero el camino es ese.

## Paso 4. Probar que funciona

1. Abra su enlace `https://ai-anestesia-obesidad.SU-NOMBRE.workers.dev`.
2. Revisión rápida: agregue `/api/health` al final del enlace. Debe decir `"clave_configurada":true`. Si dice `false`, repita el paso 3 (revise que el nombre sea exacto).
3. En la página, acepte el aviso y toque **💬 Chat**. Haga estas 4 pruebas:
   - **Libro:** «¿Cuál es la dosis de sugammadex en un paciente con obesidad?» → debe citar el libro v106 y usar el peso corregido.
   - **PubMed:** «¿Qué revisiones desde 2022 hay sobre X en obesidad?» (un tema que el libro no cubra) → debe salir un bloque «FUERA DEL LIBRO · Claude/PubMed» con PMID.
   - **Calculadora:** ponga sexo, peso y talla y mire que calcule las dosis.
   - **Imagen:** toque **+** → adjunte una foto o captura (por ejemplo del monitor) y pida analizarla.
4. **Instalarla como app en el iPhone:** abra el enlace en **Safari** → toque **Compartir** (cuadrito con flecha) → **Agregar a pantalla de inicio**. En computador con Chrome: icono de instalar en la barra de direcciones.

## Paso 5. Cuidar el gasto

- En la consola de Anthropic su límite de gasto es de US$25: es el freno final.
- La herramienta ya trae sus propios frenos (30 consultas por minuto y 300 por día por dispositivo, y 1.500 por día en total). Se cambian en el archivo `wrangler.toml` (líneas `LIMIT_...`); pídaselo a Claude.
- Revise de vez en cuando el consumo en la consola de Anthropic (sección de uso). Cada pregunta puede usar varias llamadas internas (libro, calculadora, PubMed), y cada análisis de imagen usa 3. El costo por consulta no está medido todavía: mírelo los primeros días.
- Para usar un modelo más potente en imágenes, cambie `MODEL_COMPLEX` en `wrangler.toml` (cuesta más).

## Paso 6. Memoria de consultas (22-dic-2026)

**Qué hace.** Si una pregunta general no está en el libro v106 y la IA la responde con PubMed o con su conocimiento, el servidor guarda la pregunta, la respuesta y los PMID. Si alguien hace la misma pregunta (o una muy parecida), la IA muestra lo guardado con la marca **«DATO NO VERIFICADO POR EL AUTOR»**.

**Qué NO es.** No re-entrena a la IA. Es una libreta de consulta. Puede guardar información equivocada: por eso lleva la marca y usted puede borrarla.

**No hay que crear nada en Cloudflare:** la memoria se crea sola al desplegar. Solo falta **una clave para que usted pueda revisar y borrar**:

1. Cloudflare → **Workers y Pages** → **ai-anestesia-obesidad** → **Configuración** → **Variables y secretos** → **Agregar**.
2. Tipo **Secreto**. Nombre exacto: `MEMORIA_ADMIN`. Valor: invente una clave larga (mínimo 16 caracteres) y guárdela en su nota bloqueada. **Implementar**.
3. Para revisar: abra `https://SU-ENLACE.workers.dev/memoria.html`, escriba la clave y toque **Ver entradas guardadas**. Cada una tiene el botón **Borrar esta entrada**. Sin esta clave, la revisión no existe (nadie puede entrar).

**Protecciones.** Nunca guarda: imágenes, preguntas con datos del paciente (peso, edad, nombre…), preguntas de dosis, ni PMID que PubMed no haya devuelto. Las líneas con dosis se quitan de lo guardado: las dosis salen solo del libro y la calculadora. No sobrescribe lo ya guardado. El libro siempre gana. Topes (en `wrangler.toml`): 800 entradas, 3 nuevas por dispositivo y día, 40 nuevas por día en total. Para apagarla: `MEMORIA_ACTIVA = "0"`.

**Prueba.** Haga una pregunta general que el libro no cubra (sin dosis ni datos del paciente) y espere la respuesta con PMID. Luego, en otro chat, repita la pregunta con otras palabras: debe salir «FUERA DEL LIBRO · Memoria de consultas · DATO NO VERIFICADO POR EL AUTOR» y la fecha. En `/memoria.html` verá la entrada. (Probado con servidor falso; con la API real aún no.)

## Si algo falla

| Qué ve | Qué hacer |
|---|---|
| El chat dice «No se pudo conectar con el servicio de IA» | Abra `/api/health`. Si `clave_configurada` es `false`, repita el paso 3 |
| «El servicio de IA no está disponible (configuración del servidor)» | La clave está mal pegada o fue borrada: cree una nueva en Anthropic y repita el paso 3 |
| Mensaje de saldo o crédito | Recargue crédito en la consola de Anthropic |
| «Demasiadas consultas» | Espere un minuto; es el freno por dispositivo |
| El despliegue falla en Cloudflare | Entre a su Worker → **Implementaciones** → **Ver historial de compilaciones** y mándele una captura a Claude |
| La página se ve vieja después de un cambio | Cierre y abra la app, o recargue sin caché |

## Lo que cambia frente a la versión dentro de Claude

- Ya no necesita cuenta de Claude: las consultas salen con **su** clave de Anthropic (pagan sus US$20 de crédito).
- Videos POCUS: 31 de los 41 videos ya están dentro de la app (carpeta front/media, copiados sin recodificar). Los otros 10 (los más pesados, 4–19 MB: antro decúbito lateral, antro sonoanatomía, eco inducción, FAST hepato-espleno supra, FAST subxifoidea, arteria radial, neuro sagital, pulmón laterales posteriores, neumotórax politrauma, TAPSE A4C) no se pudieron sacar del artefacto; mientras no se suban, al tocarlos la página ofrece abrir la videoteca.
- La biblioteca de casos confirmados que compartía el autor (base de datos del artefacto) no existe todavía; la memoria de imágenes de cada dispositivo sí funciona.
- Todavía sin login ni cobro: es una fase posterior.
- El artefacto publicado en Claude no se tocó: sigue funcionando igual.

## Alternativa desde un computador (sin GitHub)

Solo si el paso 1 no funciona. Necesita Node.js instalado.
1. Descargue el repositorio y abra una terminal en `tools/agente/web/cloudflare_v106`.
2. Ejecute `npm install`, luego `npx wrangler login` (se abre el navegador para entrar a Cloudflare), luego `npx wrangler deploy`.
3. Siga desde el **paso 3** (o ejecute `npx wrangler secret put ANTHROPIC_API_KEY` y pegue la clave cuando la pida).

## Videos desde las ventanas POCUS (23-dic-2026)
1. Panel de Cloudflare > R2 > Create bucket, nombre `ai-anestesia-videos` (gratis hasta 10 GB; la descarga no cobra).
2. En `wrangler.toml` quitar los `#` del bloque `[[r2_buckets]]` (binding `VIDEOS`) y desplegar.
3. En una ventana POCUS: «➕ Agregar imagen o video» > elegir MP4/MOV (hasta 300 MB) > título > casilla de privacidad > clave de autor. Sube por partes de 10 MB. `/api/health` muestra `videos: true`.
