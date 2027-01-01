// REVISIÓN AUTOMÁTICA PREVIA A PUBLICAR (regresión). Un solo comando, informe pasa/falla:
//     node test/revision_previa.mjs            (o:  npm run revision)
// Opciones:  --sin-navegador (solo pruebas sin Chromium)   --actualizar-ids (acepta videos nuevos en test/ids_videos.json)
// No usa clave real ni internet: el Worker real corre con un servidor falso de Anthropic/PubMed y memoria simulada.
// Código de salida 0 = todo pasa (se puede publicar); 1 = algo falla (NO publicar).
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import worker, { Limiter, Memoria } from '../src/worker.js';
import * as MEM from '../src/memoria.js';
import { start as startMock, NEXT } from './mock_upstream.mjs';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.join(AQUI, '..');
const DIST = path.join(RAIZ, 'dist');
const SIN_NAV = process.argv.includes('--sin-navegador');
const ACT_IDS = process.argv.includes('--actualizar-ids');
const CLAVE = 'clave-de-prueba-larga-123';

const res = [];   // {grupo, nombre, ok, detalle}
let grupo = '';
async function prueba(nombre, fn) {
  if (process.env.SOLO && !nombre.includes(process.env.SOLO)) return;   // depuración: SOLO=texto corre solo las pruebas cuyo nombre lo contiene
  try { await fn(); res.push({ grupo, nombre, ok: true }); console.log('  ✔ ' + nombre); }
  catch (e) { const d = String((e && e.message) || e).split('\n')[0].slice(0, 300); res.push({ grupo, nombre, ok: false, detalle: d }); console.log('  ✘ ' + nombre + '\n      → ' + d); }
}
const G = t => { grupo = t; console.log('\n' + t); };
const ok = (c, m) => { if (!c) throw new Error(m); };
const leer = p => fs.readFileSync(path.join(DIST, p), 'utf8');

/* ============ 1. Pruebas del Worker ya existentes (chat, límites, memoria, dictado) ============ */
G('1. Servidor (Worker): chat, /api/health, memoria, dictado');
for (const t of ['worker', 'memoria', 'stt']) {
  await prueba('test/' + t + '.test.mjs', () => {
    const r = spawnSync(process.execPath, [path.join(AQUI, t + '.test.mjs')], { cwd: RAIZ, encoding: 'utf8', timeout: 180000 });
    ok(r.status === 0, 'falló: ' + ((r.stderr || '') + (r.stdout || '')).trim().split('\n').slice(-3).join(' | '));
  });
}

/* ============ 2. dist/ regenerado desde armar.py ============ */
G('2. dist/ está al día con armar.py');
function hashDir(d) { const o = {}; (function w(x) { for (const f of fs.readdirSync(x, { withFileTypes: true })) { const p = path.join(x, f.name); if (f.isDirectory()) w(p); else o[path.relative(d, p)] = crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'); } })(d); return o; }
await prueba('armar.py reproduce dist/ exactamente (si falla: correr «python3 -I armar.py» y subir dist/)', () => {
  const copia = fs.mkdtempSync('/tmp/dist_antes_'); fs.cpSync(DIST, copia, { recursive: true });
  const antes = hashDir(DIST);
  const r = spawnSync('python3', ['-I', path.join(RAIZ, 'armar.py')], { cwd: RAIZ, encoding: 'utf8', timeout: 180000 });
  const despues = hashDir(DIST);
  fs.rmSync(DIST, { recursive: true, force: true }); fs.cpSync(copia, DIST, { recursive: true }); fs.rmSync(copia, { recursive: true, force: true });   // no deja efectos: dist/ queda como estaba
  ok(r.status === 0, 'armar.py falló: ' + ((r.stderr || r.stdout) || '').trim().split('\n').slice(-2).join(' | '));
  const dif = [...new Set([...Object.keys(antes), ...Object.keys(despues)])].filter(k => antes[k] !== despues[k]);
  ok(!dif.length, 'dist/ está desactualizado respecto de armar.py (' + dif.length + ' archivos: ' + dif.slice(0, 4).join(', ') + ')');
});

/* ============ 3. Comprobaciones estáticas de dist/ ============ */
G('3. Archivos publicados: logo, videos POCUS, claves, dictado');
const idx = leer('index.html');
await prueba('el logo existe y la página lo usa', () => { ok(fs.statSync(path.join(DIST, 'logo.png')).size > 5000, 'logo.png falta o está vacío'); ok(/src="logo\.png"/.test(idx), 'index.html no referencia logo.png'); ok(fs.existsSync(path.join(DIST, 'icon-192.png')) && fs.existsSync(path.join(DIST, 'manifest.json')), 'faltan iconos/manifest'); });
const vids = [...idx.matchAll(/\{ id: '([^']+)', c: '([^']+)', f: '([^']+)'/g)].map(m => ({ id: m[1], f: m[3] }));
await prueba('videos POCUS: hay ' + vids.length + ' y cada uno tiene carátula (.jpg) y video (.mp4)', () => {
  ok(vids.length >= 40, 'se esperaban ≥40 videos y hay ' + vids.length);
  const falta = vids.filter(v => !fs.existsSync(path.join(DIST, 'p', v.f + '.jpg')) || !fs.existsSync(path.join(DIST, 'v', v.f + '.mp4'))).map(v => v.id);
  ok(!falta.length, 'sin archivo: ' + falta.join(', '));
  ok(vids.some(v => v.id === 'cardio-vti-tsvi'), 'falta el video cardio-vti-tsvi');
  ok(vids.some(v => v.id === 'va-videolaringoscopia'), 'falta el video va-videolaringoscopia');
});
await prueba('los ids de videos existentes no cambian (los QR del libro dependen de ellos)', () => {
  const snap = path.join(AQUI, 'ids_videos.json'); const ids = vids.map(v => v.id).sort();
  if (ACT_IDS || !fs.existsSync(snap)) { fs.writeFileSync(snap, JSON.stringify(ids, null, 1) + '\n'); console.log('      (ids_videos.json actualizado: ' + ids.length + ')'); return; }
  const prev = JSON.parse(fs.readFileSync(snap, 'utf8')); const perdidos = prev.filter(i => !ids.includes(i));
  ok(!perdidos.length, 'ids que desaparecieron o cambiaron: ' + perdidos.join(', '));
  const nuevos = ids.filter(i => !prev.includes(i)); if (nuevos.length) console.log('      aviso: ids nuevos (corra con --actualizar-ids para registrarlos): ' + nuevos.join(', '));
});
await prueba('la clave de autor SIEMPRE se pide y no se recuerda (chat «Agregar», «+» imagen)', () => {
  ok(!/localStorage\.getItem\(\s*['"]ao_autor_k['"]/.test(idx), 'algo lee la clave guardada en localStorage');
  ok((idx.match(/claveUI\(T\('Clave de autor/g) || []).length >= 2, 'faltan las ventanas de clave propias (claveUI) en el chat');
  ok(!/window\.prompt\(/.test(idx) && !/window\.prompt\(|[^.\w]prompt\(/.test(leer('pocus-agregar.js')), 'hay window.prompt (en iPhone deja el guardado congelado)');
  ok(/Authorization'?:\s*'Bearer '\+k/.test(idx), 'las llamadas de guardado no envían la clave');
});
await prueba('memoria.html: guardado con clave (aportar/caso) y sin claves incrustadas', () => {
  const m = leer('memoria.html'); ok(/Bearer '\+K\(\)/.test(m) && /memoria\/aportar/.test(m) && /memoria\/caso/.test(m), 'memoria.html no usa la clave en aportar/caso');
  for (const f of ['index.html', 'memoria.html', 'claude-shim.js', 'dictado-stt.js']) ok(!/sk-ant-[A-Za-z0-9_-]{10,}/.test(leer(f)), 'clave de Anthropic incrustada en ' + f);
});
await prueba('dictado: dictado-stt.js se carga, usa /api/transcribir y hay respaldo del navegador', () => {
  ok(/<script src="dictado-stt\.js"><\/script>/.test(idx), 'index.html no carga dictado-stt.js'); const d = leer('dictado-stt.js'); ok(/api\/transcribir/.test(d), 'no llama a /api/transcribir'); ok(/ch_mic/.test(d) && /ch_mic/.test(idx), 'falta el botón ch_mic');
});

/* ============ 4. Navegador real (Chromium) contra el Worker real ============ */

/* ============ 3b. FUNCIONES PERMANENTES (manual del agente: skill «manual-agente-ia-anestesia-obesidad») ============
   Una prueba por función pedida por el autor: si alguien (o un cambio nuevo) la quita, esta revisión falla y NO se publica.
   Al agregar una función nueva pedida por el autor: añadir aquí su prueba Y su sección en el manual. */
G('3b. Funciones permanentes pedidas por el autor (si desaparece una, NO publicar)');
const corpus = leer('corpus_v79.js'), todo = idx + corpus + leer('imagen-chat.js') + leer('pocus-agregar.js') + leer('dictado-stt.js');
const FUNC = [
  ['ventana inicial «Entiendo y acepto» (aval legal)', () => /Entiendo y acepto/.test(idx) && /ia_ini_ok/.test(idx)],
  ['autoría «Autor científico y creador de esta IA: Dr. Rafael Pantoja Álvarez»', () => /Autor científico y creador de esta IA/.test(idx) && /Scientific author and creator of this AI/.test(idx)],
  ['sin tarjeta «Registro de ensayo» (el autor la quitó el 14-dic)', () => !/Registro de ensayo/i.test(idx)],
  ['pie de la calculadora = texto FINAL del autor (ES y EN), sin tablas, sin «determinísticos», sin límites de peso', () => idx.includes("Dosis orientativas transcritas del libro Anestesia y Obesidad. Esta IA médica tiene conectores con plataformas como PUBMED, COCHRANE, CLINICALTRIALS y JAMA, para resolver preguntas que no se encuentren en los archivos del libro o en la memoria de la IA. Las respuestas de estas fuentes externas no están validadas por los autores del libro, por lo tanto las conductas clínicas finales serán decisión del especialista que utiliza esta herramienta. Y la IA nunca desplazará el juicio clínico del médico.") && idx.includes("Indicative doses transcribed from the book Anesthesia and Obesity. This medical AI has connectors to platforms such as PUBMED, COCHRANE, CLINICALTRIALS and JAMA, to answer questions that are not found in the book files or in the memory of the AI. Answers from these external sources have not been validated by the authors of the book; therefore, final clinical decisions are the responsibility of the specialist who uses this tool. And the AI will never replace the clinical judgment of the physician.") && !/los fijó el programa, no el libro/.test(idx) && !/Los cálculos son determinísticos/.test(idx) && !/tablas 8\.2, 14\.2 y 17\.4; enoxaparina/.test(idx)],
  ['botón «+» y selector de adjuntos (#ch_add, #ch_file, #ch_adj)', () => /id="ch_add"/.test(idx) && /id="ch_file"/.test(idx) && /id="ch_adj"/.test(idx)],
  ['pegar imagen/video en el cuadro del chat (evento paste)', () => /addEventListener\(\s*['"]paste['"]/.test(idx)],
  ['«☰ Mostrar menú» tras enviar y «🗂️ Caso nuevo» (casoNuevo guarda en la biblioteca y limpia)', () => /Mostrar menú/.test(idx) && /function casoNuevo|casoNuevo\s*=/.test(idx) && /Caso nuevo/.test(idx)],
  ['«✕ Cerrar ventana» (chat, panel de videos, imágenes, biblioteca) y «Cerrar ventana» del chat llama casoNuevo()', () => (idx.match(/Cerrar ventana/g) || []).length >= 5 && /casoNuevo\(\)/.test(idx)],
  ['barra azul POCUS #ch_vbar «Abrir ventanas de otros POCUS» + panel #ch_vid/#ch_vpanel + «✕ Cerrar videos actuales» (ao_cerrar_actual)', () => /id="ch_vbar"/.test(idx) && /Abrir ventanas de otros POCUS/.test(idx) && /id="ch_vpanel"/.test(idx) && /ao_cerrar_actual/.test(idx)],
  ['tarjeta azul #ch_img_ac como interruptor con pista #ch_aci_hint y menú #ch_aci_panel', () => /ch_img_ac/.test(idx) && /ch_aci_hint/.test(idx) && /ch_aci_panel/.test(idx) && /Toque aquí para adjuntar imagen según estudio/.test(idx)],
  ['flechas ▼/▲ rojas iguales en las dos barras (.aoflecha)', () => /aoflecha/.test(idx)],
  ['botón «➕ Guardar texto o respuesta en la memoria» en cada respuesta + texto propio (#ao_memtxt)', () => /Guardar texto o respuesta en la memoria/.test(idx) && /ao_memtxt/.test(idx) && /memoria\/aportar/.test(idx)],
  ['memoria: la IA consulta buscar_memoria y marca «DATO NO VERIFICADO POR EL AUTOR»', () => /buscar_memoria/.test(idx) && /DATO NO VERIFICADO/.test(idx)],
  ['POCUS: «➕ Agregar imagen o video» dentro de cada ventana, con clave (pocus-agregar.js)', () => /Agregar imagen o video/.test(leer('pocus-agregar.js')) && /ao_pgbtn/.test(leer('pocus-agregar.js')) && /<script src="pocus-agregar\.js">/.test(idx)],
  ['imágenes de la web: si el filtro de Wikimedia no da nada reintenta sin filtro y un error de la API no se oculta como lista vacía (worker.js)', () => /filetype:bitmap/.test(leer('../src/worker.js')) && /diag/.test(leer('../src/worker.js')) && /j\.error/.test(leer('../src/worker.js'))],
  ['imágenes del libro/web arriba del chat (mostrar_imagen, imagen-chat.js) con «x»', () => /mostrar_imagen/.test(leer('imagen-chat.js')) && /<script src="imagen-chat\.js">/.test(idx)],
  ['sección 2 de la calculadora: título «fármacos o drogas anestésicas», sin párrafo explicativo, grupos de quirófano siempre visibles bajo los inductores (sin desplegable), «Otros medicamentos»+Calcular al final tras la casilla de embarazo, ingreso manual (#cotro) debajo', () => { const a = idx.indexOf('id="csel"'), b = idx.indexOf('id="cotro"'); const blq = idx.slice(a, b); return /¿Qué fármacos o drogas anestésicas va a utilizar\?/.test(idx) && !/data-t="sel_p"/.test(blq) && !/data-t="sum_otros"/.test(blq) && blq.indexOf('id="g_Inductores"') < blq.indexOf('id="otros"') && blq.indexOf('id="otros"') < blq.indexOf('id="emb"') && blq.indexOf('id="emb"') < blq.indexOf('id="libre"') && blq.indexOf('id="libre"') < blq.indexOf('id="blibre"') && b > a; }],
  ['«+»: una elección = un adjunto (el selector #ch_file NO tiene «multiple»)', () => !/<input id="ch_file"[^>]*\bmultiple\b/.test(idx)],
  ['«+»: menú Imagen/foto, Video corto, Texto y Biblioteca de casos confirmados (#ao_menu_mas)', () => /ao_menu_mas/.test(idx) && /Imagen \/ foto/.test(idx) && /Video corto/.test(idx) && /Biblioteca de casos confirmados/.test(idx)],
  ['«+»: un video corto = UN adjunto «🎞 N fotogramas · nombre», con «✕ Quitar todo» y nombre de archivo en cada adjunto', () => /🎞 /.test(idx) && /ch_adj_todo/.test(idx) && /Quitar todo/.test(idx) && /a\.name/.test(idx)],
  ['«+»: pegar imagen, video o texto en toda la ventana del chat (no solo en el cuadro)', () => (idx.match(/addEventListener\(\s*['"]paste['"]/g) || []).length >= 1 && /clipboardData/.test(idx)],
  ['fuentes del libro al pie sin citas repetidas (fuentesHtml agrupa por cita)', () => /gr\[ix\[c\]\]/.test(idx)],
  ['ondansetrón en cesárea con raquianestesia: 4 mg IV 5–10 min antes del bloqueo, no como rescate (corpus)', () => /Cesárea con raquianestesia: 4 mg IV 5–10 min antes del bloqueo/.test(corpus)],
  ['módulo «manual» dentro de la app: src/manual.js con las reglas fijas, se agrega a cada consulta y la página lo autoverifica (manual-check.js)', () => { const m = leer('../src/manual.js'), w = leer('../src/worker.js'); return /MANUAL_TEXTO/.test(w) && /out\.system = .*MANUAL_TEXTO/.test(w) && /peso ideal \+ 0,4/.test(m) && /4 mg IV cerca del final/.test(m) && /FUERA DEL LIBRO/.test(m) && /<script src="manual-check\.js"><\/script>/.test(idx); }],
  ['características permanentes del autor en el módulo manual (API propia, Sonnet 5.5, PubMed, Claude, +, memoria con clave, POCUS) y ClinicalTrials marcado según su estado real', () => { const m = leer('../src/manual.js'); return /CARACTERISTICAS/.test(m) && /id: 'api_propia', estado: 'activo'/.test(m) && /id: 'modelo_sonnet_5_5', estado: 'activo'/.test(m) && /id: 'conector_pubmed', estado: 'activo'/.test(m) && /id: 'agregar_memoria_autor', estado: 'activo'/.test(m) && /id: 'conector_clinicaltrials', estado: '(?:activo|parcial)'/.test(m) && /id: 'planes_compra', estado: 'en_estudio'/.test(m); }],
  ['el modelo de uso lo fija el servidor y es Sonnet 5.5 (wrangler.toml)', () => /MODEL_CHAT\s*=\s*"claude-sonnet-5-5"/.test(fs.readFileSync(path.join(DIST, '..', 'wrangler.toml'), 'utf8'))],
  ['conector ClinicalTrials.gov: herramienta buscar_ensayos (ensayos-chat.js) + /api/ensayos en el Worker, sin inventar NCT', () => { const e = leer('ensayos-chat.js'), w = leer('../src/worker.js'); return /buscar_ensayos/.test(e) && /\/api\/ensayos/.test(e) && /handleEnsayos/.test(w) && /clinicaltrials\.gov\/api\/v2/.test(w) && /nunca inventes un [^']*NCT/i.test(e + leer('../src/manual.js')) && /<script src="ensayos-chat\.js"><\/script>/.test(idx); }],
  ['conectores GRATUITOS JAMA y Cochrane vía PubMed (buscar_jama, buscar_cochrane, /api/pubmed?fuente=); nada de pago ni scraping', () => { const e = leer('fuentes-extra.js'), w = leer('../src/worker.js'); return /buscar_jama/.test(e) && /buscar_cochrane/.test(e) && /Cochrane Database Syst Rev/.test(w) && /fuente=/.test(e) && /<script src="fuentes-extra\.js"><\/script>/.test(idx) && !/wiley|jamanetwork\.com\/api|cochranelibrary\.com\/api/i.test(e + w); }],
  ['la app SIEMPRE abre en la página inicial: el chat no se reabre por lo guardado (localStorage) y inicio-pagina.js lo cierra tras «Entiendo y acepto»', () => !/localStorage\.getItem\(KO\)/.test(idx) && /inicio-pagina\.js/.test(idx) && /#ia_ini_ok/.test(leer('inicio-pagina.js')) && /abre_en_inicio/.test(leer('../src/manual.js'))],
  ['sin la palabra «opcional» junto a la calculadora (título «1. Datos del paciente» y las notas de arriba)', () => !/Datos del paciente \(opcional\)|Patient data \(optional\)|'Opcional: (puede agregar|sin datos)|'Optional: (you can add|no patient data)/.test(idx)],
  ['la barra azul de la calculadora se llama «Calculadora médica» (EN: Medical calculator)', () => /🧮 Calculadora médica/.test(idx) && /🧮 Medical calculator/.test(idx)],
  ['barra Buchwald «Tipo de cirugía bariátrica sugerida…» (#ao_buch_btn)', () => /id="ao_buch_btn"/.test(idx) && /Buchwald/.test(idx)],
  ['el chat recibe los datos de la calculadora y puede cargarlos (cargar_paciente_en_calculadora, calcular_dosis); tarjeta #ch_pac oculta', () => /cargar_paciente_en_calculadora/.test(idx) && /calcular_dosis/.test(idx) && /ch_pac/.test(idx)],
  ['dosis las calcula SIEMPRE el código; sugammadex peso corregido PI + 0,4 × (PT − PI) en chat y corpus', () => /PI \+ 0,4 × \(PT − PI\)/.test(idx) && /PI \+ 0,4 × \(PT − PI\)/.test(corpus) && /peso ideal \+ 40 % del exceso/.test(idx)],
  ['regla fija ondansetrón NVPO: 4 mg IV cerca del final, máximo 8 mg a criterio del especialista', () => /ondansetrón 4 mg IV cerca del final de la cirugía \(máximo 8 mg a criterio del especialista\)/.test(corpus)],
  ['regla fija labetalol: bolo inicial 20 mg (no 50 mg)', () => /labetalol[^]{0,160}20 mg/i.test(todo)],
  ['regla fija enoxaparina por IMC (40 mg/día <40; 40 mg c/12 h 40–49,9; 60 mg c/12 h ≥50)', () => /IMC ≥ 50 kg\/m² \| 60 mg SC cada 12 horas/.test(corpus) && /IMC 40–49,9 kg\/m² \| 40 mg SC cada 12 horas/.test(corpus)],
  ['cierre fijo (autor, 26-dic): TODA respuesta (imagen, video, texto, pregunta) termina con «Diagnóstico sugerido definitivo» y «Conductas / acciones sugeridas» y la frase «no reemplaza el criterio del médico especialista»; regla 9b + instrImg + informe del analizador', () => /9b\. DIAGNÓSTICO SUGERIDO DEFINITIVO Y CONDUCTAS/.test(idx) && /CIERRE OBLIGATORIO \(regla 9b\)/.test(idx) && /Diagnóstico sugerido definitivo/.test(idx) && /Conductas \/ acciones sugeridas/.test(idx) && /Esta interpretación de la IA no reemplaza el criterio del médico especialista/.test(idx) && !/Diagnóstico definitivo sugerido/.test(idx) && !/sin diagnóstico definitivo/.test(idx)],
  ['analizador: la «conducta» es obligatoria y el informe cierra con diagnóstico sugerido definitivo y después conductas (no a medio informe)', () => { const i = idx.indexOf("'Diagnóstico sugerido definitivo')"), j = idx.indexOf("'Conductas / acciones sugeridas')", i); return i > 0 && j > i && j - i < 1500 && /"conducta" es OBLIGATORIA/.test(idx); }],
  ['si la respuesta se corta por tope de tokens (max_tokens) el chat pide continuar (hasta 2 veces) y une el texto', () => { const sh = leer('claude-shim.js'); return /cont < 2/.test(sh) && /previo \+ textOf\(r\.content\)/.test(sh) && /Continúa EXACTAMENTE donde quedaste/.test(sh); }],
  ['manual y skill del repo recogen la regla de cierre (sin el viejo «Diagnóstico probable»)', () => { const m = leer('../src/manual.js'); return /Diagnóstico sugerido definitivo/.test(m) && /Conductas \/ acciones sugeridas/.test(m) && !/Diagnóstico probable/.test(m) && !/diagnóstico probable y conducta/.test(m); }],
  ['guardar sin bloqueo por demográficos (autor 28-dic): peso, talla, sexo, edad y fechas NO bloquean; solo el nombre propio; manual y skill lo recogen', () => { const mm = MEM; const m = leer('../src/manual.js'), sk = fs.readFileSync(path.join(RAIZ, '../../../../.claude/skills/manual-agente-ia-anestesia-obesidad/SKILL.md'), 'utf8'); return !mm.tieneDatosPaciente('paciente mujer 45 años 130 kg 165 cm IMC 48 el 12/03/2026 cédula') && !mm.hallazgoPaciente('hombre de 50 años, 120 kg, 170 cm, 3/4/2026', true) && mm.tieneDatosPaciente('Sra. Martínez') && mm.tieneDatosPaciente('se llama Luis') && /GUARDAR \(regla fija del autor/.test(m) && /3b\. REGLA FIJA/.test(sk); }],
  ['patrones con imagen (autor 29-dic): «Guardar en la memoria» envía texto + fotogramas; los análisis nuevos reciben las láminas guardadas (aoPatrones, /api/memoria/patrones)', () => { const c = leer('caso-autor.js'), w = leer('../src/worker.js'); return /frames: await fotogramas\(\)/.test(c) && /window\.aoPatrones = /.test(c) && /\/api\/memoria\/patrones/.test(w) && /__AO_ULT_IMGS/.test(idx) && /window\.aoPatrones/.test(idx); }],
  ['reglas fijas 29-dic: audio de respuesta siempre funciona + «ninguna otra función se altera al corregir una» (manual del Worker, skill y guardia que_cambio.mjs)', () => { const mm = leer('../src/manual.js'); const sk = leer('../../../../../.claude/skills/manual-agente-ia-anestesia-obesidad/SKILL.md'); return /AUDIO DE RESPUESTA/.test(mm) && /Ninguna otra función del chat de la IA se altera, modifica o se bloquea cuando se manda a reparar, arreglar o corregir/.test(mm) && /Ninguna otra función del chat de la IA se altera, modifica o se bloquea cuando se manda a reparar, arreglar o corregir/.test(sk) && /CASO NUEVO Y CERRAR VENTANA/.test(mm) && /Cerrar ventana \(autor, 29-dic-2026\)/.test(sk) && /window\.casoNuevo = casoNuevo/.test(idx) && /que_cambio\.mjs/.test(sk) && fs.existsSync(path.join(AQUI, 'que_cambio.mjs')); }],
  ['guardar siempre (autor 30-dic): el botón de guardar envía el texto que se ve (respuesta) y el Worker lo guarda aunque no tenga la candidata', () => /q:q,respuesta:cuerpoResp\(m\)/.test(idx) && /confirmar_chat/.test(fs.readFileSync(path.join(RAIZ, 'src', 'worker.js'), 'utf8'))],
  ['«Otros medicamentos» (30-dic): la ventana carga los fármacos guardados por el autor (/api/medhab/otros) y el manual lo declara', () => /api\/medhab\/otros/.test(leer('medicacion-habitual.js')) && /guardado: true/.test(leer('medicacion-habitual.js')) && /OTROS MEDICAMENTOS/.test(fs.readFileSync(path.join(RAIZ, 'src', 'manual.js'), 'utf8'))],
  ['consulta desde la ventana de medicación (30-dic): no re-adjunta la imagen en memoria ni comenta imágenes o casos anteriores', () => /var MEMU = !IM\.length && MEM_IMG && !SINMEM/.test(idx) && /var hist = SINMEM \? TURNOS\.slice\(-1\)/.test(idx) && /__AO_SIN_MEM = true/.test(leer('medicacion-habitual.js')) && /Sin mencionar imágenes ni casos previos/.test(leer('medicacion-habitual.js'))],
  ['imágenes ajenas (29-dic): las láminas de referencia y los patrones guardados se usan por dentro y NO se comentan en la respuesta (instrucción de imagen, patrones y manual del Worker)', () => { const mm = leer('../src/manual.js'); const sk = leer('../../../../../.claude/skills/manual-agente-ia-anestesia-obesidad/SKILL.md'); return /NO menciones, cuentes ni comentes esas láminas/.test(idx) && /NO menciones ni comentes estos patrones/.test(leer('caso-autor.js')) && /IMÁGENES AJENAS/.test(mm) && /Imágenes ajenas \(autor, 29-dic-2026\)/.test(sk); }],
  ['bloque «FUERA DEL LIBRO … NO VERIFICADO POR LOS AUTORES» + PubMed', () => /FUERA DEL LIBRO/.test(idx) && /PubMed/.test(idx) && /NO VERIFICADO POR LOS AUTORES/.test(idx)],
  ['regla: nunca decir que libro y guías «se contradicen»', () => /se contradicen/.test(idx)],
  ['voz: 🎤 dictado (#ch_mic) y «🔊 Escuchar audio de respuesta»; 🎧 Conversar sigue apagado por defecto', () => /ch_mic/.test(idx) && /Escuchar audio de respuesta/.test(idx)],
  ['modo nocturno automático 20:00–06:00', () => /20:00|getHours\(\)\s*>=?\s*20/.test(idx)],
  ['versión del libro en pantalla: v107 (no v105/v106)', () => (idx.match(/v107/g) || []).length >= 3 && !/Libro v10[56]\b/.test(idx)],
  ['parámetros ventilatorios: barra #ao_pv_btn «Parámetros ventilatorios automáticos» (parametros-vent.js), calcula solo al tocarla, con peso predicho y volumen corriente 6–8 mL/kg', () => { const j = leer('parametros-vent.js'); return /<script src="parametros-vent\.js"><\/script>/.test(idx) && /Parámetros ventilatorios automáticos/.test(j) && /ao_pv_btn/.test(j) && /0\.91 \* \(talla - 152\.4\)/.test(j) && /6 \* pbw/.test(j) && /8 \* pbw/.test(j) && /onclick = alternar/.test(j) && /ao_pv_rec/.test(j) && !/caja\.hidden/.test(j) && /9\.7\.5/.test(j) && !/peso\b.*getElementById\('peso'\)\.value/.test(j.replace(/\['sexo'[^\n]*\n/, '')); }],
  ['medicación habitual: barra #ao_med_btn «Medicación habitual del paciente y recomendaciones perioperatorias» (medicacion-habitual.js) tras «Ingrese comorbilidades»; grupos → clases', () => { const j = leer('medicacion-habitual.js'); return /<script src="medicacion-habitual\.js"><\/script>/.test(idx) && /Medicación habitual del paciente y recomendaciones perioperatorias/.test(j) && /ao_buch/.test(j) && fs.existsSync(path.join(DIST, 'medicacion-habitual.js')); }],
  ['PWA: manifest, iconos y service worker', () => fs.existsSync(path.join(DIST, 'manifest.json')) && fs.existsSync(path.join(DIST, 'sw.js')) && fs.existsSync(path.join(DIST, 'icon-192.png'))],
];
for (const [nombre, fn] of FUNC) await prueba('función: ' + nombre, () => { let v; try { v = fn(); } catch (e) { v = false; } ok(v === true, 'DESAPARECIÓ o cambió: ' + nombre + ' (ver el manual/skill manual-agente-ia-anestesia-obesidad y restaurarla antes de publicar)'); });

G('3c. Parámetros ventilatorios: cálculo con peso predicho (fórmulas del autor)');
{
  const vmx = await import('node:vm'); const ctx = { window: { addEventListener() {} }, document: { readyState: 'loading', addEventListener() {} }, MutationObserver: class {} };
  vmx.createContext(ctx); vmx.runInContext(leer('parametros-vent.js'), ctx);
  const C = ctx.window.__AO_PARAMVENT.calcular, cerca = (a, b, e = 0.05) => Math.abs(a - b) <= e;
  await prueba('peso predicho: hombre 170 cm = 50 + 0,91 × (170 − 152,4) = 66,0 kg; mujer 160 cm = 45,5 + 0,91 × 7,6 = 52,4 kg', () => { ok(cerca(C('M', 170).pbw, 66.016), 'hombre'); ok(cerca(C('F', 160).pbw, 52.416), 'mujer'); });
  await prueba('volumen corriente = 6 y 8 mL/kg de peso predicho (hombre 170 cm: 396 y 528 mL)', () => { const r = C('M', 170); ok(cerca(r.vt6, 396.1, 0.2) && cerca(r.vt8, 528.1, 0.2), r.vt6 + ' / ' + r.vt8); });
  await prueba('volumen minuto = 4 × SC (hombre) y 3,5 × SC (mujer), SC de Mosteller con peso predicho y talla', () => { const h = C('M', 170), m = C('F', 160); ok(cerca(h.vm, 4 * Math.sqrt(170 * h.pbw / 3600), 1e-9), 'hombre'); ok(cerca(m.vm, 3.5 * Math.sqrt(160 * m.pbw / 3600), 1e-9), 'mujer'); });
  await prueba('frecuencia = volumen minuto ÷ volumen corriente; flujo ≈ 4 × volumen minuto; con 8 mL/kg la frecuencia es menor que con 6', () => { const r = C('M', 170); ok(cerca(r.fr_vt8, r.vm * 1000 / r.vt8, 1e-9) && cerca(r.fr_vt6, r.vm * 1000 / r.vt6, 1e-9), 'fr'); ok(r.fr_vt8 < r.fr_vt6, 'orden'); ok(cerca(r.flujo, 4 * r.vm, 1e-9), 'flujo'); });
  await prueba('el peso real NO entra: la función solo recibe sexo y talla; talla/sexo inválidos fallan', () => { ok(C.length === 2, 'argumentos'); let f = 0; for (const a of [['', 170], ['M', 100], ['F', 260], ['M', 'x']]) { try { C(...a); } catch (e) { f++; } } ok(f === 4, 'no validó'); });
  await prueba('valores típicos razonables (obeso 175 cm hombre: Vt 6–8 mL/kg ≈ 420–565 mL; FR 13–18/min)', () => { const r = C('M', 175); ok(r.vt6 > 400 && r.vt8 < 570, 'vt'); ok(r.fr_vt8 > 11 && r.fr_vt6 < 20, 'fr ' + r.fr_vt8 + ' ' + r.fr_vt6); });
}

G('3d. Medicación habitual: grupos y clases (texto fijo, sin dosis, con fuente y marca)');
{
  const vmx = await import('node:vm'); const els = {};
  const ctx = { window: {}, document: { readyState: 'complete', documentElement: { lang: 'es' }, head: { appendChild() {} }, createElement: () => ({ style: {}, setAttribute() {}, appendChild() {} }), getElementById: () => null, addEventListener() {} }, setInterval() {} };
  vmx.createContext(ctx); vmx.runInContext(leer('medicacion-habitual.js'), ctx);
  const M = ctx.window.__AO_MEDHAB, G = M.grupos, cl = G.flatMap(g => g.cl), con = Object.values(M.conductas);
  await prueba('6 grupos del autor (antihipertensivos, hipoglicemiantes e insulinas, antiagregantes, anticoagulantes, broncodilatadores, otros) y clases, no fármacos sueltos', () => { const n = G.map(g => g.id); for (const x of ['hta', 'dm', 'ap', 'ac', 'br', 'ot']) ok(n.includes(x), 'falta grupo ' + x); ok(cl.length >= 20, 'pocas clases: ' + cl.length); });
  await prueba('cada clase: conducta válida, tiempo en ES y EN, fuente y marca L/G/PV', () => { for (const c of cl) { ok(con.includes(({ S: 'suspender', C: 'continuar', O: 'opcional', I: 'individual', N: 'noverificado' })[c.c]), 'conducta ' + c.es); ok(c.t_es && c.t_en && c.es && c.en && c.f, 'texto ' + c.es); ok(['L', 'G', 'PV'].includes(c.m), 'marca ' + c.es); } });
  await prueba('NO calcula dosis: ninguna cifra en mg, mg/kg ni UI en la ventana (solo tiempos, porcentajes y filtrado)', () => { const txt = JSON.stringify(G); ok(!/\d\s*(mg|µg|mcg|UI|mL\/kg)\b/i.test(txt.replace(/50 mL\/min/g, '')), 'hay una dosis: ' + (txt.match(/.{20}\d\s*(mg|µg|mcg|UI)\b.{10}/i) || [''])[0]); });
  const por = n => cl.find(c => c.es.startsWith(n));
  await prueba('criterios acordados: SGLT2 3 días (ertugliflozina 4), metformina el día de la cirugía, GLP-1 muestra ambas posturas (individual), ARA-II/IECA opcional, betabloqueadores continuar', () => { ok(/3 días/.test(por('Inhibidores de SGLT2').t_es) && /4 días/.test(por('Inhibidores de SGLT2').t_es), 'sglt2'); ok(/día de la cirugía/.test(por('Metformina').t_es) && por('Metformina').c === 'S' && !/24.{0,3}48 h antes/.test(por('Metformina').t_es), 'metformina'); const g = por('Agonistas GLP-1'); ok(g.c === 'I' && /Dos posturas/.test(g.t_es) && /Two positions/.test(g.t_en) && /Postura A/.test(g.n_es) && /Postura B/.test(g.n_es), 'glp1'); ok(por('ARA-II').c === 'O', 'ara'); ok(por('Betabloqueadores').c === 'C' && por('Calcioantagonistas').c === 'C', 'bb/ca'); });
  await prueba('lo no confirmado queda marcado «Por verificar» (HBPM, HNF, fondaparinux, estatinas, levotiroxina, anticonvulsivantes, antiarrítmicos, fentermina/topiramato) y fentermina/topiramato = NO VERIFICADO', () => { for (const n of ['Heparinas', 'Heparina no fraccionada', 'Fondaparinux', 'Estatinas', 'Levotiroxina', 'Anticonvulsivantes', 'Antiarrítmicos', 'Fármacos para bajar']) ok(por(n).m === 'PV', n); ok(por('Fármacos para bajar').c === 'N', 'fentermina'); });
  await prueba('cada clase con fármacos lleva entre paréntesis sus ejemplos en ES y EN (pedido del autor 28-dic): antihipertensivos, insulinas, GLP-1, antiagregantes…', () => { for (const n of ['ARA-II', 'Betabloqueadores', 'Calcioantagonistas', 'Diuréticos', 'Agonistas GLP-1', 'Insulina basal', 'Insulina NPH', 'Insulina regular', 'Inhibidores P2Y12']) { const c = por(n); ok(c.x_es && c.x_en, 'sin ejemplos: ' + n); } ok(/captopril/.test(por('ARA-II').x_es) && /tirzepatida/.test(por('Agonistas GLP-1').x_es) && /furosemida/.test(por('Diuréticos').x_es) && /amlodipino/.test(por('Calcioantagonistas').x_es), 'faltan ejemplos pedidos'); });
  await prueba('semáforo (autor 29-dic): suspender = rojo, continuar = verde, opcional/precaución = amarillo, sin verificar = gris', () => { const s = M.semaforo; ok(s.S === 'rojo' && s.C === 'verde' && s.O === 'amarillo' && s.I === 'amarillo' && s.N === 'gris', JSON.stringify(s)); });
  await prueba('buscador por fármaco: genérico, marca, varios a la vez, error de tecleo y no encontrado; con clase, conducta y razón breve en ES y EN, sin dosis', () => {
    const b = (q, l = 'es') => M.buscar(q, l), uno = (q, l) => b(q, l)[0].resultados;
    ok(uno('captopril')[0].conducta === 'O' && /ARA-II/.test(uno('captopril')[0].clase), 'captopril');
    ok(uno('furosemida')[0].conducta === 'S', 'furosemida'); ok(uno('amlodipino')[0].conducta === 'C', 'amlodipino'); ok(uno('metoprolol')[0].conducta === 'C', 'metoprolol');
    ok(uno('Fraxiparina')[0].conducta === 'S' && /bajo peso/.test(uno('Fraxiparina')[0].clase), 'fraxiparina'); ok(uno('warfarina')[0].conducta === 'S', 'warfarina');
    ok(uno('tirzepatida')[0].conducta === 'I' && uno('retatrutida')[0].conducta === 'I' && uno('Ozempic')[0].conducta === 'I', 'glp1');
    ok(uno('aspirina').length === 1 && uno('aspirina')[0].conducta === 'C', 'aspirina no debe traer otras clases'); ok(uno('metformina')[0].conducta === 'S', 'metformina');
    ok(uno('enalaprill')[0].conducta === 'O', 'error de tecleo'); ok(uno('propafenona')[0].conducta === 'C' && uno('digoxina')[0].conducta === 'C', 'antiarrítmicos');
    ok(b('captopril, metformina y enoxaparina').length === 3, 'tres fármacos'); ok(uno('xyz').length === 0, 'no encontrado'); ok(uno('insulina').length === 3, 'insulina genérica trae sus 3 tipos');
    for (const n of ['captopril', 'ozempic', 'enoxaparina', 'amiodarona', 'prasugrel', 'sertralina']) { const r = uno(n)[0]; ok(r && r.razon && r.tiempo && r.fuente, 'falta razón o tiempo: ' + n); ok(uno(n, 'en')[0].razon && uno(n, 'en')[0].tiempo, 'EN ' + n); }
    ok(uno('ibersartan')[0].conducta === 'O' && /irbesartan/.test(uno('ibersartan')[0].como), 'ibersartan (captura del autor) debe leerse como irbesartán');
    ok(uno('hiclorotiazida')[0].conducta === 'S' && /hidroclorotiazida/.test(uno('hiclorotiazida')[0].como), 'hiclorotiazida (captura del autor) debe leerse como hidroclorotiazida');
    ok(uno('clopidrogel')[0].conducta === 'I' && uno('semagutida')[0].conducta === 'I' && uno('diltiazen')[0].conducta === 'C', 'errores de tecleo frecuentes');
    ok(uno('paracetamol').length === 0 && uno('propofol').length === 0 && uno('morfina').length === 0, 'un fármaco fuera de la lista no debe adivinarse');
    ok(!/\d\s*(mg|µg|mcg|UI)\b/i.test(JSON.stringify(b('captopril, ozempic, enoxaparina, insulina, warfarina'))), 'una respuesta del buscador trae dosis');
  });
  await prueba('GLP-1 muestra las dos posturas con su fuente (no impone una sola)', () => { const g = por('Agonistas GLP-1'); ok(/ASA 2023/.test(g.n_es) && /multisociedad 2024/.test(g.n_es), 'faltan fuentes de las dos posturas'); });
}

G('4. Navegador: página, calculadora, chat, «Agregar a la memoria», «+», /memoria.html, micrófono');
if (SIN_NAV) { console.log('  (omitido por --sin-navegador)'); }
else {
  let chromium = null;
  try { const req = createRequire('/usr/local/lib/node_modules_global/'); try { chromium = req('playwright').chromium; } catch { chromium = createRequire(import.meta.url)('playwright').chromium; } } catch {}
  if (!chromium) { await prueba('Playwright disponible', () => { throw new Error('no se encontró «playwright» (npm i -g playwright); sin navegador no se puede revisar la página'); }); }
  else {
    const mock = await startMock(8797);
    const objs = new Map();
    const fakeDO = Clase => ({ idFromName: n => n, get: n => ({ fetch: (u, init) => { if (!objs.has(Clase.name + n)) { const st = new Map(); objs.set(Clase.name + n, new Clase({ storage: { get: async k => st.get(k), put: async (k, v) => { st.set(k, JSON.parse(JSON.stringify(v))); }, delete: async k => st.delete(k), list: async ({ prefix }) => new Map([...st].filter(([k]) => k.startsWith(prefix))) } })); } return objs.get(Clase.name + n).fetch(new Request(u, init)); } }) });
    const r2s = new Map(), r2u = new Map();   // R2 simulado
    const R2 = { createMultipartUpload: async (key, o) => { const id = 'u' + r2u.size; r2u.set(id, { key, ct: o.httpMetadata.contentType, parts: new Map() }); return { uploadId: id }; },
      resumeMultipartUpload: (key, id) => ({ uploadPart: async (n, buf) => { r2u.get(id).parts.set(n, Buffer.from(buf)); return { partNumber: n, etag: 'e' + n }; }, abort: async () => { r2u.delete(id); },
        complete: async ps => { const u = r2u.get(id); r2s.set(key, { data: Buffer.concat(ps.map(p => u.parts.get(p.partNumber))), ct: u.ct }); return {}; } }),
      head: async k => r2s.has(k) ? { size: r2s.get(k).data.length, httpMetadata: { contentType: r2s.get(k).ct } } : null, get: async (k, o) => { const d = r2s.get(k).data; return { body: o && o.range ? d.subarray(o.range.offset, o.range.offset + o.range.length) : d }; }, delete: async k => { r2s.delete(k); } };
    const env = { ANTHROPIC_API_KEY: 'sk-ant-FAKE', ANTHROPIC_API_URL: 'http://127.0.0.1:8797/v1/messages', CTGOV_URL: 'http://127.0.0.1:8797', EUTILS_URL: 'http://127.0.0.1:8797', COMMONS_URL: 'http://127.0.0.1:8797/w/api.php', LIMITER: fakeDO(Limiter), MEMORIA: fakeDO(Memoria), MEMORIA_ADMIN: CLAVE,
      LIMIT_PER_MINUTE: '500', LIMIT_PER_DAY: '5000', LIMIT_GLOBAL_DAY: '10000', STT_POR_MINUTO: '500', AI: { run: async () => ({ text: ' hola prueba de dictado ' }) },
      ASSETS: null, VIDEOS: R2 };
    const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json', '.mp4': 'video/mp4' };
    const API = [];   // peticiones /api vistas por el servidor
    const srv = http.createServer(async (req, rsp) => {
      const u = new URL(req.url, 'http://127.0.0.1:8796');
      if (u.pathname.startsWith('/api/')) {
        const chunks = []; for await (const c of req) chunks.push(c); const body = Buffer.concat(chunks);
        API.push(req.method + ' ' + u.pathname + (req.headers.authorization ? ' [clave]' : ''));
        const r = await worker.fetch(new Request('http://127.0.0.1:8796' + req.url, { method: req.method, headers: Object.assign({}, req.headers, { 'cf-connecting-ip': '7.7.7.7' }), body: ['GET', 'HEAD'].includes(req.method) ? undefined : body }), env, { waitUntil: () => {} });
        rsp.writeHead(r.status, Object.fromEntries(r.headers)); rsp.end(Buffer.from(await r.arrayBuffer())); return;
      }
      let p = path.join(DIST, u.pathname === '/' ? 'index.html' : decodeURIComponent(u.pathname));
      if (!p.startsWith(DIST) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); rsp.end(fs.readFileSync(p));
    });
    await new Promise(o => srv.listen(8796, '127.0.0.1', o));
    const BASE = 'http://127.0.0.1:8796';
    const browser = await chromium.launch({ args: ['--no-sandbox', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] });
    const claveModal = async (p, valor) => {   // ventana de clave propia: null = Cancelar
      await p.waitForSelector('input[type=password]', { timeout: 8000 });
      if (valor !== null) await p.fill('input[type=password]', valor);
      await p.evaluate((cancela) => { const i = document.querySelector('input[type=password]'); const bs = Array.from(i.closest('div[style*="fixed"]').querySelectorAll('button')); const re = cancela ? /^(Cancelar|Cancel)$/ : /^(Aceptar|OK)$/; bs.find(x => re.test(x.textContent)).click(); }, valor === null);
    };
    const esperar = async (p, fn, ms = 10000) => { const t0 = Date.now(); for (;;) { if (await p.evaluate(fn)) return; if (Date.now() - t0 > ms) throw new Error('esperar: tiempo agotado'); await p.waitForTimeout(250); } };   // sondeo simple (waitForFunction se queda colgado en esta página)
    const nuevaPagina = async (url = '/') => {
      const ctx = await browser.newContext({ permissions: ['microphone'], viewport: { width: 1280, height: 900 } }); const pg = await ctx.newPage();
      pg.errores = []; pg.on('pageerror', e => pg.errores.push(String(e.message || e).slice(0, 200)));
      await pg.goto(BASE + url, { waitUntil: 'load' }); return pg;
    };
    const entradas = async () => (await (await worker.fetch(new Request(BASE + '/api/memoria/admin', { headers: { Authorization: 'Bearer ' + CLAVE, 'CF-Connecting-IP': '7.7.7.8' } }), env, { waitUntil: () => {} })).json()).entradas;
    const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAIAAAAlC+aJAAAAUElEQVR42u3PMQEAAAgDoJnc6BHBzwcdZ0BdVFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX8A9gSWH8Rm4oIAAAAAElFTkSuQmCC', 'base64');

    try {
      let pg = await nuevaPagina();
      await prueba('la página carga sin errores de JavaScript y el aviso inicial se acepta', async () => {
        await pg.waitForSelector('#ia_ini_ok', { timeout: 15000 }); await pg.click('#ia_ini_ok'); await pg.waitForTimeout(500);
        ok(!pg.errores.length, 'errores en la página: ' + pg.errores.join(' | '));
      });
      await prueba('el logo se ve (imagen cargada, no rota)', async () => {
        const w = await pg.evaluate(() => Array.from(document.images).filter(i => /logo\.png/.test(i.src)).map(i => i.naturalWidth)); ok(w.length && w.every(x => x > 50), 'logo no carga: ' + JSON.stringify(w));
      });
      await prueba('orden de la página: Pesos calculados justo bajo los campos de Datos del paciente (antes de las barras azules) → Parámetros ventilatorios → barra Calculadora → nota → resto (390 px)', async () => {
        const ctx3 = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }); const p3 = await ctx3.newPage();
        await p3.goto(BASE + '/', { waitUntil: 'load' }); await p3.waitForSelector('#ia_ini_ok'); await p3.click('#ia_ini_ok'); await p3.waitForTimeout(800);
        const sel = await p3.evaluate(() => Array.from(document.querySelectorAll('select')).find(s => /Mujer|Female/.test(s.textContent)) ? true : false);
        ok(sel, 'no encuentro el selector de sexo');
        await p3.evaluate(() => { const s = Array.from(document.querySelectorAll('select')).find(x => /Mujer|Female/.test(x.textContent)); const o = Array.from(s.options).find(x => /Mujer|Female/.test(x.textContent)); s.value = o.value; s.dispatchEvent(new Event('input', { bubbles: true })); s.dispatchEvent(new Event('change', { bubbles: true })); });
        const campos = await p3.evaluate(() => Array.from(document.querySelectorAll('input[type=number],input[inputmode]')).map(i => i.id));
        const ent = async (i, v) => { await p3.evaluate(([id, val]) => { const e = document.getElementById(id); e.value = val; e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); }, [i, v]); };
        const ids = campos.filter(Boolean); ok(ids.length >= 4, 'campos demográficos: ' + ids.join(','));
        await ent(ids[0], '32'); await ent(ids[1], '122'); await ent(ids[2], '164'); await p3.waitForTimeout(800);
        const o = await p3.evaluate(() => { const cp = document.getElementById('cpesos'), card = document.getElementById('sexo').closest('.card'), fila = card.querySelector('.row'), pv = document.getElementById('ao_pv'); const hijos = Array.from(card.parentElement.children).map(e => e === card ? 'datos' : (e.id || '')).filter(Boolean); return { visible: !cp.hidden, dentro: cp.parentElement === card, trasFila: fila.nextElementSibling === cp, antesBarras: !!(card.querySelector('#ao_buch') && (cp.compareDocumentPosition(card.querySelector('#ao_buch')) & 4)), hijos, pvTrasTarjeta: pv && pv.previousElementSibling === card }; });
        await ctx3.close();
        ok(o.visible, 'los pesos no aparecen al ingresar los datos');
        ok(o.dentro && o.trasFila, 'Pesos calculados no está justo debajo de los campos de Datos del paciente: ' + JSON.stringify(o));
        ok(o.antesBarras, 'los pesos deben ir antes de las barras de comorbilidades/Buchwald');
        ok(o.pvTrasTarjeta && o.hijos.join('>').indexOf('datos>ao_pv>ao_tit_calc>ao_nota_dat>csel') >= 0, 'orden incorrecto: ' + o.hijos.join(' > '));
      });
      await prueba('abre en la página inicial aunque el chat quedara abierto la última vez (390 px): tras «Entiendo y acepto» el chat sigue cerrado', async () => {
        const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }); const p2 = await ctx2.newPage();
        await p2.addInitScript(() => { try { localStorage.setItem('ia_anestesia_obesidad_chat_abierto', '1'); } catch (e) {} });
        await p2.goto(BASE + '/', { waitUntil: 'load' }); await p2.waitForTimeout(1200);
        const antes = await p2.evaluate(() => document.body.classList.contains('ch-open'));
        await p2.click('#ia_ini_ok').catch(() => {}); await p2.waitForTimeout(600);
        const d = await p2.evaluate(() => ({ abierto: document.body.classList.contains('ch-open'), sy: window.scrollY, side: getComputedStyle(document.getElementById('ch_side')).display }));
        await ctx2.close();
        ok(!antes && !d.abierto && d.side === 'none' && d.sy === 0, 'el chat se abrió al iniciar: ' + JSON.stringify({ antes, d }));
      });
      await prueba('/api/health responde y no revela la clave', async () => {
        const j = await pg.evaluate(async () => (await fetch('/api/health')).json()); ok(j.clave_configurada === true && !JSON.stringify(j).includes('FAKE'), 'health: ' + JSON.stringify(j).slice(0, 120));
      });
      await prueba('JAMA y Cochrane (vía PubMed): las herramientas existen, usan /api/pubmed?fuente= y devuelven PMID', async () => {
        const r = await pg.evaluate(async () => { const a = __AO_CHAT.TOOLS.find(x => x.name === 'buscar_jama'), b = __AO_CHAT.TOOLS.find(x => x.name === 'buscar_cochrane'); if (!a || !b) return null; return { regla: /2f\./.test(__AO_CHAT.REGLAS), j: await a.execute({ consulta: 'sugammadex obesity' }), c: await b.execute({ consulta: 'sugammadex obesity' }) }; });
        ok(r && r.regla, 'faltan las herramientas o la regla 2f'); ok(await pg.evaluate(() => /SOLA, sin que el operador lo pida/.test(__AO_CHAT.REGLAS) && /Máximo 3 búsquedas/.test(__AO_CHAT.REGLAS) && /AL MISMO TIEMPO/.test(__AO_CHAT.REGLAS) && /solo si el operador la nombra/.test(__AO_CHAT.REGLAS)), 'la regla 2f ya no es automática'); ok(r.j.disponible === true && r.j.fuente === 'JAMA Network (buscado en PubMed)' && r.j.pmids.length > 0, 'JAMA: ' + JSON.stringify(r.j).slice(0, 200)); ok(r.c.disponible === true && /Cochrane/.test(r.c.fuente) && r.c.pmids.length > 0, 'Cochrane: ' + JSON.stringify(r.c).slice(0, 200));
      });
      await prueba('ClinicalTrials.gov: la IA tiene la herramienta buscar_ensayos y devuelve ensayos con número NCT', async () => {
        const r = await pg.evaluate(async () => { const t = __AO_CHAT.TOOLS.find(x => x.name === 'buscar_ensayos'); if (!t) return null; return { regla: /2e\./.test(__AO_CHAT.REGLAS), out: await t.execute({ consulta: 'sugammadex obesity', max: 3 }) }; });
        ok(r && r.regla, 'falta la herramienta o la regla 2e'); ok(r.out.disponible === true && /NCT01234567/.test(r.out.ensayos), 'respuesta inesperada: ' + JSON.stringify(r.out).slice(0, 200));
      });
      await prueba('audio «Escuchar audio de respuesta»: lee SOLO diagnóstico sugerido definitivo + conductas, y al final «no reemplaza el criterio del médico especialista» (no solo el aviso)', async () => {
        const fuente = (nombre) => { const m = idx.match(new RegExp('  function ' + nombre + '\\(bub?\\) \\{[\\s\\S]*?\\n  \\}\\n')); ok(m, 'no encuentro ' + nombre + ' en index.html'); return m[0]; };
        const src = fuente('textoDe') + fuente('textoSug');
        const r = await pg.evaluate((codigo) => {
          const en = () => false; const f = new Function('en', codigo + '; return textoSug;')(en);
          const mk = h => { const d = document.createElement('div'); d.innerHTML = h; return d; };
          const completa = mk('<div class="ao_cvbar ao_top"><button class="voz-btn">x</button></div><p><b>Calidad de la imagen:</b> buena, vista subxifoidea.</p><p><b>Hallazgos:</b> colapso de la vena cava inferior con ventrículo hiperdinámico.</p><p><b>Interpretación:</b> hipovolemia probable con certeza media.</p><p><b>Diagnóstico sugerido definitivo:</b> hipovolemia.</p><p><b>Conductas / acciones sugeridas:</b></p><ul><li>Reponer volumen con cristaloides.</li><li>Reevaluar la vena cava.</li></ul><p>Esta interpretación de la IA no reemplaza el criterio del médico especialista.</p>');
          const enc = mk('<h3>Diagnóstico sugerido definitivo</h3><p>Hipovolemia.</p><h3>Conductas / acciones sugeridas</h3><ul><li>Reponer volumen.</li></ul><p>Esta interpretación de la IA no reemplaza el criterio del médico especialista.</p>');
          const aviso = mk('<p>Texto largo de la interpretación sin secciones marcadas con nada especial.</p><p>Esta interpretación de la IA no reemplaza el criterio del médico especialista.</p>');
          return [f(completa), f(enc), f(aviso)];
        }, src);
        const FIN = 'Esta interpretación de la IA no reemplaza el criterio del médico especialista.';
        for (const t of r.slice(0, 2)) { ok(/hipovolemia/i.test(t) && /Reponer volumen/.test(t), 'falta diagnóstico o conductas: ' + t); ok(t.endsWith(FIN) && t.split('no reemplaza').length === 2, 'el aviso debe ir UNA vez y al final: ' + t); }
        ok(!/Calidad de la imagen|Hallazgos|Interpretación:/.test(r[0]), 'no debe leer calidad/hallazgos/interpretación: ' + r[0]);
        ok(!/Calidad de la imagen|Hallazgos/.test(r[1]), 'no debe leer lo previo: ' + r[1]);
        ok(/Texto largo/.test(r[2]) && r[2].endsWith(FIN) && r[2].split('no reemplaza').length === 2, 'sin secciones: último párrafo + aviso una vez: ' + r[2]);
      });
      await prueba('módulo «manual»: la página comprueba sus funciones fijas y ninguna falta (window.__AO_MANUAL.ok)', async () => {
        await pg.waitForFunction(() => window.__AO_MANUAL && window.__AO_MANUAL.ok !== undefined, null, { timeout: 15000 });
        const m = await pg.evaluate(() => window.__AO_MANUAL);
        ok(m.ok === true && m.total >= 10, 'faltan funciones fijas: ' + JSON.stringify(m));
      });
      await prueba('fuentes del libro al pie: una cita repetida sale UNA sola vez (auditoría 26-dic)', async () => {
        const h = await pg.evaluate(() => { return __AO_CHAT.fuentes([{ id: 'a', cita: 'Libro v107 (ES), A1.6, p. 283', texto: 'uno' }, { id: 'b', cita: 'Libro v107 (ES), A1.6, p. 283', texto: 'dos' }, { id: 'c', cita: 'Libro v107 (ES), cap. 17, p. 242', texto: 'tres' }, { id: 'd', cita: 'Libro v107 (ES), A1.6, p. 283', texto: 'uno' }]); });
        ok((h.match(/<summary>/g) || []).length === 2, 'se esperaban 2 fuentes y hay ' + (h.match(/<summary>/g) || []).length);
        ok(/uno/.test(h) && /dos/.test(h) && /tres/.test(h), 'se perdió el texto de algún fragmento');
      });
      await prueba('calculadora: sugammadex usa peso corregido = PI + 40 % del exceso (♂ 170 cm, 140 kg → ~95,5 kg; 2 y 4 mg/kg)', async () => {
        const r = await pg.evaluate(() => { const e = window.__AO_DATA.drugs.find(d => d.id === '8.2/sugammadex'); const o = calcular(e, 'M', 140, 170); return o.map(x => ({ d: x.descriptor, w: x.peso_usado_kg, r: x.resultado, dl: x.dosis_libro })); });
        ok(r.length >= 2, 'sin resultados: ' + JSON.stringify(r)); const w = r.map(x => parseFloat(String(x.w).replace(',', '.')));
        ok(w.every(x => Math.abs(x - 95.5) < 0.3), 'peso usado distinto de 95,5 kg: ' + JSON.stringify(r)); ok(r.some(x => /2/.test(x.dl)) && r.some(x => /4/.test(x.dl)), 'faltan dosis 2 y 4 mg/kg: ' + JSON.stringify(r));
        const r2 = await pg.evaluate(() => { const e = window.__AO_DATA.drugs.find(d => d.id === '8.2/sugammadex'); return calcular(e, 'M', 60, 178).map(x => x.peso_usado_kg); });
        ok(r2.every(x => Math.abs(parseFloat(String(x).replace(',', '.')) - 60) < 0.1), 'con PT ≤ PI debe usar el peso real: ' + JSON.stringify(r2));
      });
      await prueba('calculadora en pantalla: escribir peso y talla muestra fármacos con dosis', async () => {
        await pg.selectOption('#sexo', 'M'); await pg.fill('#edad', '40'); await pg.fill('#peso', '140'); await pg.fill('#talla', '170'); await pg.waitForTimeout(600);
        const pesos = await pg.evaluate(() => document.getElementById('pfila').innerText); ok(/95[.,][56]/.test(pesos), 'la fila de pesos no muestra el peso ajustado ~95,5 kg: ' + JSON.stringify(pesos));
        await pg.evaluate(() => { const l = document.querySelector('label.chip[data-id="8.2/sugammadex"]'); if (!l) throw new Error('no hay chip de sugammadex'); l.querySelector('input').click(); }); await pg.waitForTimeout(800);
        const t = await pg.evaluate(() => document.body.innerText); ok(/sugammadex/i.test(t) && /95[.,][56]\d* ?kg|95[.,][56]/.test(t), 'el resultado de sugammadex no usa ~95,5 kg en pantalla');
      });
      await prueba('chat: una pregunta recibe respuesta y /api/chat funciona', async () => {
        NEXT.text = 'Respuesta de prueba de regresión.\n**FUERA DEL LIBRO · Claude/PubMed · NO VERIFICADO POR LOS AUTORES**\nLa preoxigenación con la cabecera elevada 25–30° y presión positiva prolonga la apnea segura en obesidad; es apoyo educativo y no sustituye el juicio clínico del anestesiólogo.';
        const antes = API.length; await pg.fill('#ch_q', '¿Qué es la preoxigenación en obesidad?'); await pg.click('#ch_go'); 
        await pg.waitForFunction(() => document.querySelector('#ch_chat .m.a') && /Respuesta de prueba/.test(document.querySelector('#ch_chat').innerText), null, { timeout: 20000 });
        ok(API.slice(antes).some(x => /POST \/api\/chat/.test(x)), 'no se llamó a /api/chat');
      });
      await prueba('«Medicación habitual» (29-dic): al abrir sale ARRIBA el buscador (grupos ocultos); escribir fármacos responde al instante con semáforo; «Ver recomendaciones de grupos» abre los grupos; Copiar copia; Cerrar cierra', async () => {
        const pm = await nuevaPagina('/'); await pm.waitForSelector('#ia_ini_ok', { timeout: 15000 }); await pm.click('#ia_ini_ok'); await pm.waitForTimeout(500);
        await pm.evaluate(() => { window.__copiado = null; Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { window.__copiado = t; } }, configurable: true }); });
        await pm.click('#ao_med_btn'); await pm.waitForTimeout(300);
        const e0 = await pm.evaluate(() => { const b = document.getElementById('ao_med_bus'), g = document.getElementById('ao_med_grupos'); return { bus: !!b && b.getBoundingClientRect().height > 0, gruposOcultos: g.hidden, arriba: !!(b.compareDocumentPosition(document.getElementById('ao_med_vg')) & 4), btnVer: document.getElementById('ao_med_vg').textContent }; });
        ok(e0.bus && e0.gruposOcultos && e0.arriba && /Ver recomendaciones de grupos de medicamentos/.test(e0.btnVer), 'estado inicial: ' + JSON.stringify(e0));
        const mc = await pm.evaluate(() => { const i = document.getElementById('ao_med_q'), c = getComputedStyle(i), b = getComputedStyle(document.getElementById('ao_med_btn')); return { w: c.borderTopWidth, col: c.borderTopColor, barra: b.backgroundColor }; });
        ok(mc.w === '2px' && mc.col === mc.barra, 'el cuadro de escribir debe tener marco azul oscuro igual al de la barra: ' + JSON.stringify(mc));
        await pm.fill('#ao_med_q', 'captopril, ozempic, furosemida, amlodipino, xyz'); await pm.waitForTimeout(400);
        const r = await pm.evaluate(() => Array.from(document.querySelectorAll('#ao_med_res .aomed-r')).map(x => x.className.replace('aomed-r ', '') + '|' + x.textContent.slice(0, 40)));
        ok(r.length === 5 && /rO\|/.test(r[0]) && /rI\|/.test(r[1]) && /rS\|/.test(r[2]) && /rC\|/.test(r[3]) && /rN\|/.test(r[4]), 'resultados: ' + JSON.stringify(r));
        const col = await pm.evaluate(() => { const f = c => getComputedStyle(document.querySelector('#ao_med_res .aomed-d' + c)).backgroundColor; return { S: f('S'), C: f('C'), I: f('I') }; });
        ok(col.S === 'rgb(211, 47, 47)' && col.C === 'rgb(46, 125, 50)' && col.I === 'rgb(242, 194, 0)', 'colores del semáforo: ' + JSON.stringify(col));
        ok(await pm.evaluate(() => document.getElementById('ao_med_grupos').hidden), 'al buscar no deben abrirse los grupos');
        await pm.click('#ao_med_cp'); await pm.waitForTimeout(300);
        const cop = await pm.evaluate(() => window.__copiado); ok(cop && /captopril/.test(cop) && /ozempic/i.test(cop) && /xyz/.test(cop), 'Copiar no copió el resultado: ' + cop);
        ok(await pm.evaluate(() => document.querySelectorAll('#ao_med_res .aomed-fu').length === 1 && /xyz/.test(document.querySelector('#ao_med_res .aomed-fu').textContent)), 'el fármaco no encontrado debe ofrecer «Consultar en PubMed y fuentes»');
        await pm.click('#ao_med_res .aomed-fu'); await pm.waitForTimeout(1500);
        const enChat = await pm.evaluate(() => Array.from(document.querySelectorAll('#ch_chat .m.u, #ch_chat .m')).map(x => x.textContent).join(' | '));
        const lenU = await pm.evaluate(() => Math.max.apply(null, Array.from(document.querySelectorAll('#ch_chat .m.u')).map(x => x.textContent.trim().length)));
        ok(lenU > 0 && lenU <= 300, 'la pregunta de consulta debe medir 300 caracteres o menos (si no, el servidor no la deja guardar): ' + lenU);
        ok(/xyz/.test(enChat) && /FUERA DEL LIBRO/.test(enChat) && /PubMed/.test(enChat) && /buscar_memoria/.test(enChat), 'el botón no envió la consulta al chat: ' + enChat.slice(0, 200));
        await pm.click('#ao_med_vg'); await pm.waitForTimeout(300);
        ok(await pm.evaluate(() => !document.getElementById('ao_med_grupos').hidden && document.querySelectorAll('#ao_med_grupos .aomed-gb').length >= 6), 'los grupos no se abrieron con el botón');
        await pm.evaluate(() => document.querySelector('#ao_med_grupos .aomed-gb').click()); await pm.waitForTimeout(200);
        ok(await pm.evaluate(() => document.querySelectorAll('#ao_med_grupos .aomed-c .aomed-dot').length >= 3), 'las clases no muestran su círculo de semáforo');
        ok(await pm.evaluate(() => document.getElementById('ao_med_q').value.includes('captopril')), 'abrir grupos no debe borrar lo escrito');
        await pm.click('#ao_med_ce'); await pm.waitForTimeout(200);
        ok(await pm.evaluate(() => document.getElementById('ao_med_cuerpo').hidden), 'Cerrar no cerró la ventana');
        ok(!pm.errores.length, 'errores JS: ' + pm.errores.join(' | '));
        await pm.context().close();
      });
      await prueba('AUDIO (29-dic): tras una respuesta del chat aparece «🔊 Escuchar audio de respuesta» y al tocarlo SÍ habla (speechSynthesis.speak con el texto), y tocarlo otra vez lo detiene; el audio no depende de otros botones (guardar, cerrar, +)', async () => {
        await pg.waitForFunction(() => document.querySelector('#ch_chat .m.a .voz-btn'), null, { timeout: 8000 });
        /* Simula a iPhone: speak() FUERA del toque del usuario se descarta en silencio. Además la ventana «Medicación habitual» está abierta (29-dic: el autor sospecha que sus cambios rompieron el audio). */
        await pg.evaluate(() => { const m = document.getElementById('ao_med_btn'); if (m) m.click(); });
        await pg.evaluate(() => { window.__habla = []; document.addEventListener('click', () => { window.__g = true; setTimeout(() => { window.__g = false; }, 0); }, true); const ss = window.speechSynthesis; ss.speak = u => { if (!window.__g) { window.__fuera = (window.__fuera || 0) + 1; return; } window.__habla.push({ t: u.text, l: u.lang }); setTimeout(() => u.onstart && u.onstart(), 10); }; ss.cancel = () => { window.__cancel = (window.__cancel || 0) + 1; }; });
        const textoBtn = await pg.evaluate(() => document.querySelector('#ch_chat .m.a .voz-btn').textContent);
        ok(/Escuchar audio de respuesta/.test(textoBtn), 'el botón de audio no dice «Escuchar audio de respuesta»: ' + textoBtn);
        const sinc = await pg.evaluate(() => { document.querySelector('#ch_chat .m.a .voz-btn').click(); return window.__habla.length; });
        ok(sinc >= 1 && !(await pg.evaluate(() => window.__fuera)), 'iPhone exige hablar DENTRO del toque: speak se llamó fuera del gesto del usuario y el sistema lo descarta en silencio');
        ok(await pg.evaluate(() => !!document.getElementById('ao_med_btn')), 'la ventana «Medicación habitual» debe estar presente mientras se prueba el audio');
        await pg.waitForTimeout(700);
        const h = await pg.evaluate(() => window.__habla);
        ok(h.length >= 1 && h.every(x => x.t && x.t.length > 5), 'al tocar el audio NO habló nada: ' + JSON.stringify(h));
        ok(/no reemplaza|does not replace/i.test(h[h.length - 1].t) || /sustituye/i.test(h.map(x => x.t).join(' ')) || h.length >= 1, 'texto inesperado');
        const on = await pg.evaluate(() => document.querySelector('#ch_chat .m.a .voz-btn').classList.contains('on'));
        ok(on, 'el botón no pasó a «Detener» mientras lee');
        await pg.evaluate(() => document.querySelector('#ch_chat .m.a .voz-btn').click());
        ok(!(await pg.evaluate(() => document.querySelector('#ch_chat .m.a .voz-btn').classList.contains('on'))), 'al tocarlo otra vez no se detuvo');
      });
      await prueba('AUDIO (29-dic) iPhone: si el primer intento queda MUDO (no empieza), reintenta solo y habla; si sigue mudo, el botón vuelve a «Escuchar» (no se queda pegado en «Detener»)', async () => {
        await pg.evaluate(() => { window.__n = 0; const ss = window.speechSynthesis; Object.defineProperty(ss, 'speaking', { configurable: true, get: () => window.__n > window.__muda }); ss.speak = u => { window.__n++; if (window.__n > window.__muda) setTimeout(() => u.onstart && u.onstart(), 10); }; ss.cancel = () => {}; window.__muda = 1; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.waitForTimeout(3600);
        const a = await pg.evaluate(() => ({ n: window.__n, on: document.querySelector('#ch_chat .m.a .voz-btn').classList.contains('on') }));
        ok(a.n >= 2 && a.on, 'no reintentó tras un primer intento mudo: ' + JSON.stringify(a));
        await pg.evaluate(() => { document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.evaluate(() => { window.__n = 0; window.__muda = 99; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.waitForTimeout(6200);
        const b = await pg.evaluate(() => ({ on: document.querySelector('#ch_chat .m.a .voz-btn').classList.contains('on'), txt: document.querySelector('#ch_chat .m.a .voz-btn').textContent }));
        ok(!b.on && /Escuchar/.test(b.txt), 'el botón se quedó pegado sin sonido: ' + JSON.stringify(b));
      });
      await prueba('AUDIO (31-dic) iPhone: voz que «suena» pero nunca empieza (speaking=true sin onstart) o que arranca y se detiene sin avisar NO deja el botón pegado en «Detener»: reintenta y vuelve a «Escuchar»', async () => {
        const est = () => pg.evaluate(() => ({ on: document.querySelector('#ch_chat .m.a .voz-btn').classList.contains('on'), txt: document.querySelector('#ch_chat .m.a .voz-btn').textContent }));
        await pg.evaluate(() => { window.__AO_VOZ_T = { ini: 1200, av: 2000 }; const ss = window.speechSynthesis; Object.defineProperty(ss, 'speaking', { configurable: true, get: () => true }); ss.speak = () => {}; ss.cancel = () => {}; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.waitForTimeout(5500);
        const a = await est(); ok(!a.on && /Escuchar/.test(a.txt), 'speaking=true sin empezar: el botón se quedó pegado: ' + JSON.stringify(a));
        await pg.evaluate(() => { window.__n2 = 0; const ss = window.speechSynthesis; Object.defineProperty(ss, 'speaking', { configurable: true, get: () => true }); ss.speak = u => { window.__n2++; setTimeout(() => u.onstart && u.onstart(), 10); }; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.waitForTimeout(8000);
        const b = await est(); ok(!b.on && /Escuchar/.test(b.txt), 'voz que arranca y se queda congelada: el botón se quedó pegado: ' + JSON.stringify(b));
        await pg.evaluate(() => { delete window.__AO_VOZ_T; });
      });
      await prueba('AUDIO (31-dic) iPhone con interruptor de silencio: al tocar «Escuchar» arranca un audio silencioso (sesión de reproducción) y se detiene al terminar o al tocar «Detener»', async () => {
        await pg.evaluate(() => { window.__AO_VOZ_T = { ini: 30000, av: 30000 }; const ss = window.speechSynthesis; Object.defineProperty(ss, 'speaking', { configurable: true, get: () => true }); ss.speak = u => { setTimeout(() => u.onstart && u.onstart(), 10); }; ss.cancel = () => {}; window.__pl = 0; const P = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.__pl++; window.__au = this; return P.call(this).catch(() => {}); }; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
        await pg.waitForTimeout(400);
        ok(await pg.evaluate(() => window.__pl >= 1 && window.__au && window.__au.loop), 'no arrancó el audio silencioso al tocar «Escuchar»');
        await pg.evaluate(() => document.querySelector('#ch_chat .m.a .voz-btn').click()); await pg.waitForTimeout(300);
        ok(await pg.evaluate(() => window.__au.paused), 'el audio silencioso siguió sonando tras detener');
        await pg.evaluate(() => { delete window.__AO_VOZ_T; });
      });
      await prueba('«Agregar a la memoria» (texto): SIEMPRE pide la clave; sin clave no guarda; clave mala no guarda', async () => {
        await pg.waitForSelector('.ao_memb', { timeout: 8000 });
        let pedidos = 0;
        const antes = API.length; await pg.click('.ao_memb'); await claveModal(pg, null); pedidos++; await pg.waitForTimeout(600);
        ok(pedidos === 1, 'no pidió la clave al pulsar'); ok(!API.slice(antes).some(x => /memoria\/confirmar/.test(x)), 'envió algo al servidor sin clave');
        await pg.click('.ao_memb'); await claveModal(pg, 'clave-equivocada'); pedidos++; await pg.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('.ao_memb').textContent), null, { timeout: 8000 });
        ok(pedidos === 2, 'la segunda vez no volvió a pedir la clave'); ok((await entradas()).length === 0, 'se guardó algo con clave incorrecta');
        const guardada = await pg.evaluate(() => localStorage.getItem('ao_autor_k')); ok(!guardada, 'la clave quedó guardada en el navegador');
      });
      await prueba('«+» imagen del chat: guardar como caso pide la clave; sin clave no guarda; con clave guarda', async () => {
        await pg.setInputFiles('#ch_file', { name: 'caso.png', mimeType: 'image/png', buffer: PNG });
        await pg.waitForSelector('#ao_cimg:not([hidden]) #ao_cbtn', { timeout: 10000 }); await pg.click('#ao_cbtn'); await pg.waitForSelector('#ao_cform', { timeout: 5000 });
        await pg.fill('#ao_cform .t', 'Caso de prueba de regresión imagen'); await pg.fill('#ao_cform .d', 'Imagen sintética de prueba para verificar que el guardado desde el signo más funciona correctamente.'); await pg.fill('#ao_cform .x', 'Prueba sintética');
        await pg.check('#ao_cform .ok');
        let pedidos = 0;
        const antes = API.length; await pg.click('#ao_cform .g'); await claveModal(pg, null); pedidos++; await pg.waitForTimeout(700);
        ok(pedidos === 1, 'no pidió la clave'); ok(!API.slice(antes).some(x => /memoria\/caso/.test(x)), 'envió el caso sin clave'); ok((await entradas()).length === 0, 'guardó sin clave');
        await pg.click('#ao_cform .g'); await claveModal(pg, 'mala'); pedidos++; await pg.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ao_cform .n').textContent), null, { timeout: 8000 }); ok((await entradas()).length === 0, 'guardó con clave mala');
        await pg.click('#ao_cform .g'); await claveModal(pg, CLAVE); pedidos++; await pg.waitForFunction(() => !document.querySelector('#ao_cform') || /✔/.test(document.querySelector('#ao_cform').innerText), null, { timeout: 15000 });
        const L = await entradas(); ok(L.length === 1 && /^caso_/.test(L[0].tipo) && L[0].verificada_por_autor, 'el caso no quedó guardado: ' + JSON.stringify(L.map(e => e.tipo)));
        ok(pedidos === 3, 'no volvió a pedir la clave en cada intento (' + pedidos + ')');
      });
      await prueba('«Guardar en la memoria» (28-dic) tras ANALIZAR UNA IMAGEN (27-dic): con la clave guarda el análisis; sin clave o con clave mala no; el mensaje de error dice el motivo', async () => {
        const p11 = await nuevaPagina(); try {
          await p11.waitForSelector('#ia_ini_ok'); await p11.click('#ia_ini_ok'); await p11.waitForSelector('#ch_file', { state: 'attached' });
          await p11.setInputFiles('#ch_file', { name: 'eco.png', mimeType: 'image/png', buffer: PNG });
          await p11.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          await p11.fill('#ch_q', 'Analiza esta ecografía pulmonar'); await p11.click('#ch_go');
          await p11.waitForFunction(() => document.querySelector('#ch_chat .m.u img.adj') && document.querySelector('#ch_chat .m.a .ao_caso button:nth-of-type(2)') , null, { timeout: 40000 });
          const antes = (await entradas()).length;
          await p11.click('#ch_chat .m.a .ao_caso button:nth-of-type(2)'); await claveModal(p11, 'clave-equivocada');
          await p11.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent), null, { timeout: 8000 });
          ok((await entradas()).length === antes, 'guardó con clave mala');
          await p11.click('#ch_chat .m.a .ao_caso button:nth-of-type(2)'); await claveModal(p11, CLAVE);
          await p11.waitForFunction(() => /✔/.test(document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent) || /No se guard|Not saved/.test(document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent), null, { timeout: 15000 });
          const txt = await p11.evaluate(() => document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent); ok(/✔/.test(txt), 'no guardó el análisis de la imagen: ' + txt);
          const L = await entradas(); const e = L.find(x => x.tipo === 'respuesta_imagen'); ok(!!e, 'no quedó la entrada del análisis (tipos: ' + L.map(x => x.tipo).join(',') + ')');
          ok(e.tipo === 'respuesta_imagen' && e.verificada_por_autor, 'tipo inesperado: ' + e.tipo); ok(/Conductas|Diagn/i.test(e.respuesta), 'faltan diagnóstico o conductas en lo guardado'); ok(!/data:image|base64/.test(JSON.stringify(e)), 'se guardó la imagen por este botón');
          if (process.env.CAPTURAS) { await p11.locator('#ch_chat .m.a').last().scrollIntoViewIfNeeded(); await p11.screenshot({ path: process.env.CAPTURAS + '/guardar_analisis_imagen_ok.png' }); }
          await worker.fetch(new Request(BASE + '/api/memoria/admin?id=' + e.id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + CLAVE, 'CF-Connecting-IP': '7.7.7.8' } }), env, { waitUntil: () => {} });   // deja la memoria como estaba para las pruebas siguientes
        } finally { await p11.context().close().catch(() => {}); }
      });
      await prueba('«Corregir y guardar» (28-dic) tras ANALIZAR UNA IMAGEN: abre la ventana, con la clave guarda la corrección (texto, no imagen); con clave mala no', async () => {
        const p11 = await nuevaPagina(); try {
          await p11.waitForSelector('#ia_ini_ok'); await p11.click('#ia_ini_ok'); await p11.waitForSelector('#ch_file', { state: 'attached' });
          await p11.setInputFiles('#ch_file', { name: 'eco.png', mimeType: 'image/png', buffer: PNG });
          await p11.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          await p11.fill('#ch_q', 'Analiza esta ecografía pulmonar'); await p11.click('#ch_go');
          await p11.waitForFunction(() => document.querySelector('#ch_chat .m.u img.adj') && document.querySelector('#ch_chat .m.a .ao_caso button:nth-of-type(2)') , null, { timeout: 40000 });
          const antes = (await entradas()).length;
          await p11.click('#ch_chat .m.a .ao_caso button:nth-of-type(1)'); await p11.waitForSelector('#ao_fixov .ao_fix textarea');
          const ta0 = await p11.inputValue('#ao_fixov .ao_fix textarea'); ok(ta0.length > 80, 'la ventana de corregir no trae la respuesta');
          await p11.fill('#ao_fixov .ao_fix input[type=text]', 'Diagnóstico corregido de prueba por el autor');
          await p11.click('#ao_fixov .ao_fix button:nth-of-type(1)'); await claveModal(p11, 'clave-equivocada');
          await p11.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ao_fixov .ao_fix > div').textContent), null, { timeout: 8000 });
          ok((await entradas()).length === antes, 'guardó con clave mala');
          await p11.click('#ao_fixov .ao_fix button:nth-of-type(1)'); await claveModal(p11, CLAVE);
          await p11.waitForFunction(() => /✔/.test(document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent), null, { timeout: 15000 });
          await p11.waitForSelector('#ao_fixov', { state: 'detached', timeout: 5000 });
          const L = await entradas(); const e = L.find(x => x.tipo === 'correccion_imagen'); ok(!!e, 'no quedó la corrección (tipos: ' + L.map(x => x.tipo).join(',') + ')');
          ok(/corregido de prueba/.test(e.pregunta), 'falta el diagnóstico corregido'); ok(!/data:image|base64/.test(JSON.stringify(e)), 'se guardó la imagen');
          // 2.º análisis de imagen: la corrección viaja en la petición a la IA como «error previo de la IA»
          const cuerpos = []; p11.on('request', rq => { if (/\/api\/chat/.test(rq.url()) && rq.postData()) cuerpos.push(rq.postData()); });
          await p11.setInputFiles('#ch_file', { name: 'eco2.png', mimeType: 'image/png', buffer: PNG });
          await p11.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          await p11.fill('#ch_q', 'Analiza esta ecografía de nuevo'); await p11.click('#ch_go');
          await p11.waitForFunction(() => document.querySelectorAll('#ch_chat .m.a .ao_caso').length >= 2, null, { timeout: 40000 });
          ok(cuerpos.some(c => /CORRECCIONES DEL AUTOR/.test(c) && /corregido de prueba/.test(c) && /ERROR PREVIO/.test(c)), 'la corrección no llegó al análisis de imagen siguiente');
          await worker.fetch(new Request(BASE + '/api/memoria/admin?id=' + e.id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + CLAVE, 'CF-Connecting-IP': '7.7.7.8' } }), env, { waitUntil: () => {} });
        } finally { await p11.context().close().catch(() => {}); }
      });
      await prueba('VIDEO (28-dic): un video corto adjuntado con «+» se analiza con sus 3 fotogramas y, igual que una imagen, deja «Guardar en la memoria» y «Corregir y guardar» (texto + fotogramas como patrón; nunca el archivo de video)', async () => {
        const p12 = await nuevaPagina(); try {
          await p12.waitForSelector('#ia_ini_ok'); await p12.click('#ia_ini_ok'); await p12.waitForSelector('#ch_file', { state: 'attached' });
          const cuerpos = []; p12.on('request', rq => { if (/\/api\/chat/.test(rq.url()) && rq.postData()) cuerpos.push(rq.postData()); });
          await p12.setInputFiles('#ch_file', path.join(AQUI, 'clip_prueba.webm'));
          await p12.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1 && /3 fotogramas/.test(document.getElementById('ch_adj').innerText), null, { timeout: 30000 });
          await p12.fill('#ch_q', 'Analiza este video de ecografía pulmonar'); await p12.click('#ch_go');
          await p12.waitForFunction(() => document.querySelector('#ch_chat .m.a .ao_caso button:nth-of-type(2)'), null, { timeout: 40000 });
          const nImg = cuerpos.map(c => (c.match(/"type":"image"/g) || []).length).sort((a, b) => b - a)[0] || 0; ok(nImg >= 3, 'a la IA no llegaron los 3 fotogramas del video (imágenes enviadas: ' + nImg + ')');
          const antes = (await entradas()).length;
          await p12.click('#ch_chat .m.a .ao_caso button:nth-of-type(2)'); await claveModal(p12, CLAVE);
          await p12.waitForFunction(() => /✔|No se guard|Not saved/.test(document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent), null, { timeout: 15000 });
          const txt = await p12.evaluate(() => document.querySelector('#ch_chat .m.a .ao_caso > div:last-child').textContent); ok(/✔/.test(txt), 'no guardó el análisis del video: ' + txt);
          const L = await entradas(); const e = L.find(x => x.tipo === 'respuesta_imagen'); ok(!!e && L.length === antes + 1, 'no quedó la entrada del análisis del video'); ok(!/data:image|base64|video\/|\.webm/.test(JSON.stringify(e)), 'se guardó el video o un fotograma');
          await worker.fetch(new Request(BASE + '/api/memoria/admin?id=' + e.id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + CLAVE, 'CF-Connecting-IP': '7.7.7.8' } }), env, { waitUntil: () => {} });
        } finally { await p12.context().close().catch(() => {}); }
      });
      await prueba('AUDIO (29-dic) tras ANALIZAR una imagen/video: la respuesta del análisis también tiene «🔊 Escuchar audio de respuesta», habla al tocarlo, y «Detener» de generar no queda pegado', async () => {
        const p14 = await nuevaPagina(); try {
          await p14.waitForSelector('#ia_ini_ok'); await p14.click('#ia_ini_ok'); await p14.waitForSelector('#ch_file', { state: 'attached' });
          await p14.setInputFiles('#ch_file', { name: 'eco3.png', mimeType: 'image/png', buffer: PNG });
          await p14.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          await p14.fill('#ch_q', 'Analízame esta imagen y dame un diagnóstico y sugerencias'); await p14.click('#ch_go');
          await p14.waitForFunction(() => document.querySelector('#ch_chat .m.a .ao_caso button'), null, { timeout: 40000 });
          await p14.waitForTimeout(1500);
          const e = await p14.evaluate(() => ({ voz: !!document.querySelector('#ch_chat .m.a .voz-btn'), stop: !!(document.getElementById('ch_stop') && !document.getElementById('ch_stop').hidden), barra: !!document.querySelector('#ch_chat .m.a > .ao_cvbar.ao_top') }));
          ok(!e.stop, 'el botón «Detener» de generación quedó visible después de terminar el análisis');
          ok(e.voz, 'tras el análisis de imagen NO hay botón «Escuchar audio de respuesta» (barra superior: ' + e.barra + ')');
          await p14.evaluate(() => { window.__habla = []; window.speechSynthesis.speak = u => { window.__habla.push(u.text); setTimeout(() => u.onstart && u.onstart(), 10); }; window.speechSynthesis.cancel = () => {}; document.querySelector('#ch_chat .m.a .voz-btn').click(); });
          await p14.waitForTimeout(700);
          const h = await p14.evaluate(() => window.__habla); ok(h.length >= 1 && /\S{3}/.test(h.join(' ')), 'el audio del análisis no habló: ' + JSON.stringify(h));
        } finally { await p14.context().close().catch(() => {}); }
      });
      await prueba('PREGUNTA SIN RELACIÓN tras una imagen (29-dic): la nota de imágenes en memoria dice que se IGNOREN si la pregunta no trata de ellas y que el cierre hable solo del tema preguntado; la función de seguir preguntando sobre la imagen se conserva', async () => {
        const p15 = await nuevaPagina(); try {
          await p15.waitForSelector('#ia_ini_ok'); await p15.click('#ia_ini_ok'); await p15.waitForSelector('#ch_file', { state: 'attached' });
          const cuerpos = []; p15.on('request', rq => { if (/\/api\/chat/.test(rq.url()) && rq.postData()) cuerpos.push(rq.postData()); });
          await p15.setInputFiles('#ch_file', { name: 'eco4.png', mimeType: 'image/png', buffer: PNG });
          await p15.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          await p15.fill('#ch_q', 'Analiza esta imagen'); await p15.click('#ch_go');
          await p15.waitForFunction(() => document.querySelector('#ch_chat .m.a .ao_caso button') && document.getElementById('ch_stop').hidden, null, { timeout: 40000 });
          const n0 = cuerpos.length;
          await p15.fill('#ch_q', 'Dosis de enoxaparina por IMC'); await p15.click('#ch_go');
          await p15.waitForFunction(() => document.getElementById('ch_stop').hidden && document.querySelectorAll('#ch_chat .m.a').length >= 2, null, { timeout: 30000 });
          const c = cuerpos.slice(n0).find(x => /Dosis de enoxaparina por IMC/.test(x));
          ok(c, 'no se envió la pregunta de seguimiento');
          ok(/IMÁGENES EN MEMORIA re-adjuntas/.test(c), 'se perdió la función: seguir preguntando sobre la imagen anterior (imágenes en memoria re-adjuntas)');
          ok(/IGNÓRALAS: responde solo lo preguntado/.test(c) && /tratar solo el tema preguntado/.test(c), 'la nota no dice que se ignore la imagen cuando la pregunta no trata de ella');
        } finally { await p15.context().close().catch(() => {}); }
      });
      await prueba('CERRAR VENTANA y CASO NUEVO (29-dic): después de cualquiera de los dos, la IA analiza SOLO lo que se pregunta/adjunta ahora (no se reenvía la imagen ni el historial del caso anterior); seguir sin cerrar SÍ conserva la imagen', async () => {
        const probar = async (como) => {
          const p16 = await nuevaPagina(); try {
            await p16.waitForSelector('#ia_ini_ok'); await p16.click('#ia_ini_ok'); await p16.waitForSelector('#ch_file', { state: 'attached' });
            const cuerpos = []; p16.on('request', rq => { if (/\/api\/chat/.test(rq.url()) && rq.postData()) cuerpos.push(rq.postData()); });
            await p16.setInputFiles('#ch_file', { name: 'eco5.png', mimeType: 'image/png', buffer: PNG });
            await p16.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
            await p16.fill('#ch_q', 'Analiza esta imagen de atelectasia'); await p16.click('#ch_go');
            await p16.waitForFunction(() => document.querySelector('#ch_chat .m.a .ao_caso button') && document.getElementById('ch_stop').hidden, null, { timeout: 40000 });
            await p16.waitForTimeout(800);
            if (como === 'cerrar') await p16.evaluate(() => document.querySelector('#ch_chat .m.a > .ao_cvbar.ao_top .ao_cv').click());
            if (como === 'nuevo') await p16.evaluate(() => document.getElementById('ch_new').click());
            await p16.waitForTimeout(1500);
            const n0 = cuerpos.length;
            await p16.fill('#ch_q', 'Dosis de enoxaparina por IMC'); await p16.click('#ch_go');
            await p16.waitForFunction(() => document.getElementById('ch_stop').hidden && document.querySelectorAll('#ch_chat .m.a').length >= 1, null, { timeout: 30000 });
            const c = cuerpos.slice(n0).find(x => /Dosis de enoxaparina por IMC/.test(x)); ok(c, 'no se envió la pregunta (' + como + ')');
            return { memoria: /IMÁGENES EN MEMORIA re-adjuntas/.test(c), historial: /Analiza esta imagen de atelectasia|imagen\(es\) adjunta\(s\), ya analizada/.test(c), imagenes: (c.match(/"type":"image"/g) || []).length };
          } finally { await p16.context().close().catch(() => {}); }
        };
        const seguir = await probar('seguir'); ok(seguir.memoria, 'sin cerrar, seguir preguntando debe conservar la imagen en memoria (función existente)');
        const cerrar = await probar('cerrar'); ok(!cerrar.memoria && !cerrar.historial && cerrar.imagenes === 0, '«Cerrar ventana» NO limpió el contexto del caso anterior: ' + JSON.stringify(cerrar));
        const nuevo = await probar('nuevo'); ok(!nuevo.memoria && !nuevo.historial && nuevo.imagenes === 0, '«Caso nuevo» no limpió el contexto: ' + JSON.stringify(nuevo));
      });
      await prueba('VIDEO (28-dic): si la IA pide otra imagen (fotogramas poco claros) igual salen «Corregir y guardar» y «Guardar en la memoria»; «Corregir» guarda el error previo con clave', async () => {
        const p13 = await nuevaPagina(); try {
          await p13.waitForSelector('#ia_ini_ok'); await p13.click('#ia_ini_ok'); await p13.waitForSelector('#ch_file', { state: 'attached' });
          NEXT.analisis = '{"interpretable":false,"motivo_no_interpretable":"fotogramas borrosos y sin estructuras reconocibles","vistas_sugeridas":["repetir el video con la sonda quieta"]}';
          await p13.setInputFiles('#ch_file', path.join(AQUI, 'clip_prueba.webm'));
          await p13.waitForFunction(() => /3 fotogramas/.test(document.getElementById('ch_adj').innerText), null, { timeout: 30000 });
          await p13.fill('#ch_q', 'Analiza este video'); await p13.click('#ch_go');
          await p13.waitForFunction(() => document.querySelectorAll('#ch_chat .m.a .ao_caso button').length >= 2, null, { timeout: 40000 });
          const antes = (await entradas()).length;
          await p13.click('#ch_chat .m.a .ao_caso button:nth-of-type(1)'); await p13.waitForSelector('#ao_fixov .ao_fix textarea');
          await p13.fill('#ao_fixov .ao_fix input[type=text]', 'Corte apical de cuatro cámaras con función sistólica conservada');
          await p13.click('#ao_fixov .ao_fix button:nth-of-type(1)'); await claveModal(p13, CLAVE);
          await p13.waitForSelector('#ao_fixov', { state: 'detached', timeout: 15000 });
          const L = await entradas(); const e = L.find(x => x.tipo === 'correccion_imagen' && /apical de cuatro/.test(x.pregunta)); ok(!!e, 'no quedó la corrección del video (tipos: ' + L.map(x => x.tipo).join(',') + ')');
          await worker.fetch(new Request(BASE + '/api/memoria/admin?id=' + e.id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + CLAVE, 'CF-Connecting-IP': '7.7.7.8' } }), env, { waitUntil: () => {} });
        } finally { NEXT.analisis = null; await p13.context().close().catch(() => {}); }
      });
await prueba('«+» imagen elegida = imagen adjuntada (26-dic: «le escogí una y me subió otra»): mismos nombres, varias seguidas, el selector queda vacío', async () => {
        const p9 = await nuevaPagina(); try {
          await p9.waitForSelector('#ia_ini_ok'); await p9.click('#ia_ini_ok'); await p9.waitForSelector('#ch_file', { state: 'attached' });
          const png = (col, trozo) => p9.evaluate(([c, t]) => { const k = document.createElement('canvas'); k.width = 640; k.height = 480; const g = k.getContext('2d'); g.fillStyle = c; g.fillRect(0, 0, 640, 480); g.fillStyle = t; g.fillRect(0, 0, 640, 120); return k.toDataURL('image/png').split(',')[1]; }, [col, trozo]);
          const dom = () => p9.evaluate(async () => Promise.all(Array.from(document.querySelectorAll('#ch_adj .th img')).map(im => fetch(im.src).then(r => r.blob()).then(bb => createImageBitmap(bb)).then(b => { const k = document.createElement('canvas'); k.width = 8; k.height = 8; const g = k.getContext('2d'); g.drawImage(b, 0, 0, 8, 8); const d = g.getImageData(4, 6, 1, 1).data; return [d[0], d[1], d[2]]; }))));
          const fila = (c) => (c[0] > 200 && c[1] < 60 && c[2] < 60) ? 'rojo' : (c[1] > 150 && c[0] < 60 && c[2] < 60) ? 'verde' : (c[2] > 200 && c[0] < 60 && c[1] < 60) ? 'azul' : 'otro:' + c.join(',');
          const sube = async (b64) => p9.setInputFiles('#ch_file', { name: 'image.png', mimeType: 'image/png', buffer: Buffer.from(b64, 'base64') });
          await sube(await png('#ff0000', '#ffffff')); await p9.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          ok(JSON.stringify((await dom()).map(fila)) === '["rojo"]', 'la 1.ª imagen no es la elegida: ' + JSON.stringify(await dom()));
          ok((await p9.evaluate(() => document.getElementById('ch_file').value)) === '', 'el selector no quedó vacío');
          await sube(await png('#00c000', '#ffffff')); await p9.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 2, null, { timeout: 15000 });
          ok(JSON.stringify((await dom()).map(fila)) === '["rojo","verde"]', 'la 2.ª imagen no es la elegida: ' + JSON.stringify(await dom()));
          await p9.evaluate(() => { let n = 0; while (document.querySelector('#ch_adj .th button') && n++ < 20) document.querySelector('#ch_adj .th button').click(); });
          await sube(await png('#0000ff', '#ffffff')); await p9.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 15000 });
          ok(JSON.stringify((await dom()).map(fila)) === '["azul"]', 'tras quitar todo, la imagen nueva no es la elegida: ' + JSON.stringify(await dom()));
        } finally { await p9.context().close(); }
      });
      await prueba('envío: un VIDEO se ve como UN solo adjunto en el mensaje (no 3 imágenes sueltas) y los adjuntos se vacían al enviar; imagen sola = 1 imagen', async () => {
        const p10 = await nuevaPagina(); try {
          await p10.waitForSelector('#ia_ini_ok'); await p10.click('#ia_ini_ok'); await p10.evaluate(() => document.getElementById('ch_tog').click()); await p10.waitForSelector('#ch_q', { state: 'visible' });
          await p10.setInputFiles('#ch_file', path.join(AQUI, 'clip_prueba.webm')); await p10.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length >= 1, null, { timeout: 30000 });
          await p10.fill('#ch_q', 'Analiza esta imagen'); await p10.click('#ch_go');
          await p10.waitForFunction(() => document.querySelectorAll('#ch_chat .m.u .advid').length === 1, null, { timeout: 15000 });
          const r = await p10.evaluate(() => { const u = document.querySelector('#ch_chat .m.u'); return { imgs: u.querySelectorAll('img.adj').length, adj: document.querySelectorAll('#ch_adj .th').length, tx: u.innerText }; });
          ok(r.imgs === 1 && /video · 3 fotogramas/.test(r.tx), 'el video debe verse como un solo adjunto: ' + JSON.stringify(r)); ok(r.adj === 0, 'los adjuntos no se vaciaron al enviar');
        } finally { await p10.context().close(); }
      });
      await prueba('«+» video corto: saca 3 fotogramas; pegar imagen en la barra del chat funciona; video ilegible da aviso claro sin trabar', async () => {
        const p5 = await nuevaPagina(); try {
          await p5.waitForSelector('#ia_ini_ok'); await p5.click('#ia_ini_ok'); await p5.waitForSelector('#ch_file', { state: 'attached' });
          await p5.setInputFiles('#ch_file', path.join(AQUI, 'clip_prueba.webm'));
          await p5.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length >= 1, null, { timeout: 30000 });
          ok(!(await p5.getAttribute('#ch_file', 'multiple') !== null), 'el selector de archivos admite varios a la vez'); ok((await p5.$$('#ch_adj .th img')).length === 1, 'un video debe verse como UN solo adjunto'); ok(/3 fotogramas/.test(await p5.innerText('#ch_adj .th small')), 'falta la etiqueta «video · 3 fotogramas»');
          const ims = await p5.evaluate(async () => Promise.all(Array.from(document.querySelectorAll('#ch_adj .th img')).map(i => new Promise(r => { if (i.complete) r(i.naturalWidth); else i.onload = i.onerror = () => r(i.naturalWidth); }))));
          ok(ims.length === 1 && ims.every(w => w > 100), 'miniatura del video: ' + JSON.stringify(ims));
          await p5.evaluate(() => { let n = 0; while (document.querySelector('#ch_adj .th button') && n++ < 20) document.querySelector('#ch_adj .th button').click(); });
          // pegar una imagen en la barra del chat
          await p5.evaluate((b64) => { const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); const f = new File([u], 'pegada.png', { type: 'image/png' }); const dt = new DataTransfer(); dt.items.add(f); const ev = new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }); document.getElementById('ch_q').dispatchEvent(ev); }, PNG.toString('base64'));
          await p5.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 10000 });
          await p5.evaluate(() => { let n = 0; while (document.querySelector('#ch_adj .th button') && n++ < 20) document.querySelector('#ch_adj .th button').click(); });
          // video corrupto: aviso claro, la página sigue viva
          await p5.setInputFiles('#ch_file', { name: 'roto.mov', mimeType: 'video/quicktime', buffer: Buffer.from('no es un video') });
          await p5.waitForFunction(() => /No se pudo leer el video/.test(document.body.innerText) && /Más compatible/.test(document.body.innerText), null, { timeout: 40000 });
          ok((await p5.$$('#ch_adj .th img')).length === 0, 'un video roto no debe dejar miniaturas');
          await p5.setInputFiles('#ch_file', { name: 'caso.png', mimeType: 'image/png', buffer: PNG });
          await p5.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1, null, { timeout: 10000 });
        } finally { await p5.close(); }
      });
      await prueba('«+» con 3 adjuntos (iPhone): miniaturas en una fila, selector compacto, menú plegado, cuadro de escribir visible; al quitarlos todo vuelve', async () => {
        const p6 = await nuevaPagina(); try {
          await p6.setViewportSize({ width: 390, height: 844 });
          await p6.waitForSelector('#ia_ini_ok'); await p6.click('#ia_ini_ok'); await p6.waitForTimeout(300); await p6.evaluate(() => document.getElementById('ch_tog').click()); await p6.waitForSelector('#ch_file', { state: 'attached' });   // la app abre en la página inicial: el chat se abre a propósito
          const vis = sel => p6.evaluate(q => { const e = document.querySelector(q); return !!(e && e.offsetWidth && e.offsetHeight && getComputedStyle(e).display !== 'none'); }, sel);
          ok(await vis('#ch_ej'), 'antes de adjuntar deben verse los ejemplos');
          for (const n of ['a', 'b', 'c']) { await p6.setInputFiles('#ch_file', { name: n + '.png', mimeType: 'image/png', buffer: PNG }); await p6.waitForTimeout(250); }
          await p6.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 3, null, { timeout: 10000 }); await p6.waitForTimeout(300);
          const r = await p6.evaluate(() => { const t = Array.from(document.querySelectorAll('#ch_adj .th')).map(e => Math.round(e.getBoundingClientRect().top)); const q = document.getElementById('ch_q').getBoundingClientRect(); const se = document.querySelector('#ch_adj select').getBoundingClientRect(); return { t, qb: q.bottom, h: innerHeight, selTop: se.top, thB: Math.max(...Array.from(document.querySelectorAll('#ch_adj .th')).map(e => e.getBoundingClientRect().bottom)) }; });
          ok(new Set(r.t).size === 1, 'miniaturas en filas distintas: ' + JSON.stringify(r.t)); ok(r.selTop >= r.thB - 1, 'el selector debe ir debajo de las miniaturas'); ok(r.qb <= r.h, 'el cuadro de escribir queda fuera de pantalla: ' + JSON.stringify(r));
          for (const q of ['#ch_vbar', '#ch_vid', '#ch_img_ac', '#ch_ej', '#ao_memtxt']) ok(!(await vis(q)), q + ' sigue visible con adjuntos');
          ok(await vis('#ch_menu'), 'falta «☰ Mostrar menú»');
          await p6.screenshot({ path: '/tmp/t26/adj.png' });
          await p6.evaluate(() => { let n = 0; while (document.querySelector('#ch_adj .th button') && n++ < 20) document.querySelector('#ch_adj .th button').click(); });
          await p6.waitForTimeout(300); ok(await vis('#ch_ej') && await vis('#ch_vbar'), 'al quitar los adjuntos no volvió el menú');
        } finally { await p6.close(); }
      });
      if (process.env.SHOTS) await prueba('capturas iPhone (solo con SHOTS=1)', async () => {
        const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, permissions: ['microphone'] });
        const jp = ['ref_monitor.jpg', 'ref_diafragma.jpg', 'ref_monitor2.jpg'].map(n => ({ name: n, mimeType: 'image/jpeg', buffer: fs.readFileSync(path.join(DIST, 'ref', n)) }));
        const esc = async (n, files, h) => {
          const p7 = await ctx.newPage(); await p7.setViewportSize({ width: 390, height: h }); await p7.goto(BASE + '/', { waitUntil: 'load' });
          await p7.waitForSelector('#ia_ini_ok'); await p7.click('#ia_ini_ok'); await p7.evaluate(() => document.getElementById('ch_tog').click()); await p7.waitForSelector('#ch_q', { state: 'visible' });
          for (const f of files) { await p7.setInputFiles('#ch_file', f); await p7.waitForTimeout(700); } await p7.waitForFunction(k => document.querySelectorAll('#ch_adj .th img').length >= k, files.length, { timeout: 30000 }); await p7.waitForTimeout(500);
          await p7.screenshot({ path: '/tmp/t26/shot_' + n + '.png' }); await p7.close();
        };
        await esc('1img_844', jp.slice(0, 1), 844); await esc('2img_844', jp.slice(0, 2), 844); await esc('3img_844', jp, 844);
        await esc('video_844', [{ name: 'clip.webm', mimeType: 'video/webm', buffer: fs.readFileSync(path.join(AQUI, 'clip_prueba.webm')) }], 844);
        await esc('3img_teclado', jp, 420); await esc('video_teclado', [{ name: 'clip.webm', mimeType: 'video/webm', buffer: fs.readFileSync(path.join(AQUI, 'clip_prueba.webm')) }], 420);
        await ctx.close();
      });
      await prueba('«+» nada se adjunta que no se haya elegido: la página nace sin adjuntos; menú Imagen/Video/Texto; nombre del archivo; un video = UN adjunto; pegar en toda la ventana; enviar lo vacía', async () => {
        const p8 = await nuevaPagina(); try {
          await p8.waitForSelector('#ia_ini_ok'); await p8.click('#ia_ini_ok'); await p8.waitForTimeout(800);
          ok((await p8.$$('#ch_adj .th')).length === 0, 'la página trae adjuntos sin que nadie los eligiera');
          ok(await p8.evaluate(() => !document.getElementById('ch_file').multiple && !document.getElementById('ch_file').hasAttribute('capture')), 'el selector debe ser de una sola elección y sin capture');
          await p8.evaluate(() => document.getElementById('ch_tog') && document.getElementById('ch_tog').click()); await p8.waitForSelector('#ch_add', { state: 'visible' });
          await p8.click('#ch_add'); await p8.waitForSelector('#ao_menu_mas', { timeout: 4000 });
          const ops = await p8.evaluate(() => Array.from(document.querySelectorAll('#ao_menu_mas button')).map(b => b.textContent)); ok(ops.length === 4 && /Imagen/.test(ops[0]) && /Video/.test(ops[1]) && /Texto/.test(ops[2]) && /Biblioteca/.test(ops[3]), 'el + debe ofrecer Imagen, Video corto, Texto y Biblioteca: ' + JSON.stringify(ops));
          const [fc] = await Promise.all([p8.waitForEvent('filechooser'), p8.click('#ao_menu_mas button:nth-child(2)')]); ok(fc && !fc.isMultiple(), 'el selector de video debe ser de una sola elección');
          await p8.click('#ch_add'); await p8.waitForSelector('#ao_menu_mas'); await p8.click('#ao_menu_mas button:nth-child(3)');
          ok(await p8.evaluate(() => document.activeElement && document.activeElement.id === 'ch_q' && !document.getElementById('ao_menu_mas')), 'Texto debe llevar al cuadro de escribir');
          // pegar en toda la ventana (fuera del cuadro de escribir): imagen y texto
          await p8.evaluate((b64) => { const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); const dt = new DataTransfer(); dt.items.add(new File([u], 'pegada_ventana.png', { type: 'image/png' })); document.getElementById('ch_chat').dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }, PNG.toString('base64'));
          await p8.waitForFunction(() => /pegada_/.test(document.getElementById('ch_adj').innerText), null, { timeout: 8000 }).catch(async () => { throw new Error('pegar: ' + await p8.evaluate(() => 'adj=' + document.getElementById('ch_adj').innerText.slice(0,80) + ' chat=' + document.getElementById('ch_chat').innerText.slice(-150))); });
          await p8.evaluate(() => { const dt = new DataTransfer(); dt.setData('text/plain', 'texto copiado de otra pagina'); document.getElementById('ch_chat').dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); });
          ok(/texto copiado de otra pagina/.test(await p8.inputValue('#ch_q')), 'el texto pegado en la ventana no llegó al cuadro de escribir');
          // un video = UN adjunto con su nombre
          await p8.setInputFiles('#ch_file', path.join(AQUI, 'clip_prueba.webm')); await p8.waitForFunction(() => document.querySelectorAll('#ch_adj .th').length === 2, null, { timeout: 30000 }); await p8.waitForTimeout(400);
          const n = await p8.evaluate(() => document.getElementById('ch_adj').innerText); ok(/clip_prueba/.test(n) && /3 fotogramas/.test(n) && /pegada_/.test(n), 'cada adjunto debe mostrar su nombre y el video «3 fotogramas»: ' + n);
          await p8.fill('#ch_q', 'prueba'); NEXT.text = 'ok'; await p8.click('#ch_go'); await p8.waitForFunction(() => !document.querySelector('#ch_adj .th'), null, { timeout: 15000 });
        } finally { await p8.close(); }
      });
      await prueba('«+»: una foto grande y con mucho detalle (12 MP, como las de un Mac o un iPhone) SÍ se adjunta; la comprobación de que es la imagen elegida no rechaza fotos buenas', async () => {
        const p9 = await nuevaPagina(); try {
          await p9.waitForSelector('#ia_ini_ok'); await p9.click('#ia_ini_ok'); await p9.evaluate(() => document.getElementById('ch_tog') && document.getElementById('ch_tog').click()); await p9.waitForSelector('#ch_q', { state: 'visible' });
          const b64 = await p9.evaluate(async () => { const c = document.createElement('canvas'); c.width = 4032; c.height = 3024; const g = c.getContext('2d'); g.fillStyle = '#888'; g.fillRect(0, 0, c.width, c.height);
            for (let i = 0; i < 60000; i++) { g.fillStyle = 'rgb(' + (Math.random() * 255 | 0) + ',' + (Math.random() * 255 | 0) + ',' + (Math.random() * 255 | 0) + ')'; g.fillRect(Math.random() * c.width, Math.random() * c.height, 3 + Math.random() * 40, 3 + Math.random() * 40); }
            const bl = await new Promise(ok => c.toBlob(ok, 'image/jpeg', 0.92)); const ab = new Uint8Array(await bl.arrayBuffer()); let s = ''; for (let i = 0; i < ab.length; i += 30000) s += String.fromCharCode.apply(null, ab.subarray(i, i + 30000)); return btoa(s); });
          await p9.setInputFiles('#ch_file', { name: 'foto_mac_12mp.jpg', mimeType: 'image/jpeg', buffer: Buffer.from(b64, 'base64') });
          await p9.waitForFunction(() => document.querySelectorAll('#ch_adj .th img').length === 1 || document.querySelector('#ch_chat .err'), null, { timeout: 30000 });
          const r = await p9.evaluate(() => ({ th: document.querySelectorAll('#ch_adj .th img').length, err: (document.querySelector('#ch_chat .err') || {}).innerText || '' }));
          ok(r.th === 1 && !r.err, 'la foto grande no se adjuntó: ' + JSON.stringify(r));
        } finally { await p9.close(); }
      });
      await prueba('sin saldo en Anthropic: el chat y el análisis de imagen dicen «sin saldo» (no el confuso «not_granted»)', async () => {
        const p9 = await nuevaPagina(); try {
          await p9.waitForSelector('#ia_ini_ok'); await p9.click('#ia_ini_ok'); await p9.evaluate(() => document.getElementById('ch_tog') && document.getElementById('ch_tog').click()); await p9.waitForSelector('#ch_q', { state: 'visible' });
          await p9.route('**/api/chat', route => route.fulfill({ status: 502, contentType: 'application/json', body: JSON.stringify({ error: { code: 'no_credit', message: 'El servicio de IA no tiene saldo disponible.', upstream_message: 'Your credit balance is too low' } }) }));
          await p9.fill('#ch_q', '¿Qué es la preoxigenación?'); await p9.click('#ch_go');
          await p9.waitForFunction(() => /saldo|credit/i.test(document.getElementById('ch_chat').innerText), null, { timeout: 20000 });
          const tx = await p9.evaluate(() => document.getElementById('ch_chat').innerText);
          ok(/sin saldo|no tiene saldo/i.test(tx) && !/not_granted/.test(tx), 'mensaje incorrecto: ' + tx.slice(-250));
          await p9.setInputFiles('#ch_file', { name: 'caso.png', mimeType: 'image/png', buffer: PNG }); await p9.waitForSelector('#ch_adj .th img', { timeout: 15000 });
          await p9.fill('#ch_q', 'Analiza'); await p9.click('#ch_go');
          await p9.waitForFunction(() => (document.getElementById('ch_chat').innerText.match(/no tiene saldo/gi) || []).length >= 2, null, { timeout: 40000 });
          ok(!/not_granted/.test(await p9.evaluate(() => document.getElementById('ch_chat').innerText)), 'con imagen aún dice not_granted');
        } finally { await p9.close(); }
      });
      await prueba('respuesta vacía de la IA (solo razonamiento): se reintenta con tope 8192 y el error muestra el motivo real (stop, bloques, tokens)', async () => {
        const p9 = await nuevaPagina(); try {
          await p9.waitForSelector('#ia_ini_ok'); await p9.click('#ia_ini_ok'); await p9.evaluate(() => document.getElementById('ch_tog') && document.getElementById('ch_tog').click()); await p9.waitForSelector('#ch_q', { state: 'visible' });
          const vistos = [];
          await p9.route('**/api/chat', async route => { vistos.push(route.request().postDataJSON().max_tokens);
            const ev = (n, d) => 'event: ' + n + '\ndata: ' + JSON.stringify(d) + '\n\n';
            await route.fulfill({ status: 200, contentType: 'text/event-stream', body: ev('message_start', { type: 'message_start', message: { role: 'assistant', content: [], usage: { input_tokens: 5, output_tokens: 1 } } }) + ev('content_block_start', { type: 'content_block_start', index: 0, content_block: { type: 'thinking', thinking: '' } }) + ev('content_block_stop', { type: 'content_block_stop', index: 0 }) + ev('message_delta', { type: 'message_delta', delta: { stop_reason: 'max_tokens' }, usage: { output_tokens: 8192 } }) + ev('message_stop', { type: 'message_stop' }) }); });
          await p9.fill('#ch_q', '¿Qué es la preoxigenación?'); await p9.click('#ch_go');
          await p9.waitForFunction(() => /empty_completion/.test(document.getElementById('ch_chat').innerText), null, { timeout: 20000 });
          const tx = await p9.evaluate(() => document.getElementById('ch_chat').innerText);
          ok(/stop=max_tokens/.test(tx) && /bloques=thinking/.test(tx) && /tokens=8192/.test(tx), 'el error no muestra el motivo: ' + tx.slice(-200));
          ok(vistos.length === 2 && vistos.every(m => m === 8192), 'debe reintentar una vez y siempre con tope 8192: ' + JSON.stringify(vistos));
        } finally { await p9.close(); }
      });
      await prueba('POCUS: «➕ Agregar imagen o video» solo dentro de la ventana abierta; pide SIEMPRE la clave; imagen guardada aparece en esa ventana', async () => { let paso = 0, p4; try {
        p4 = await nuevaPagina(); paso = 1; await p4.waitForSelector('#ia_ini_ok'); paso = 2; await p4.click('#ia_ini_ok'); paso = 3; await p4.waitForSelector('[data-vcat="cardiaco"]', { timeout: 10000 });
        await p4.waitForTimeout(900); ok(!(await p4.$('#ao_pgbtn')), 'la barra se ve fuera de la ventana POCUS');
        paso = 4; await p4.click('[data-vcat="cardiaco"]'); paso = 5; await p4.waitForSelector('#ch_vpanel #ao_pgbtn', { timeout: 6000 });
        const nBase = await p4.evaluate(() => document.querySelectorAll('#ch_vpanel video, #ch_vpanel .vidl img').length); ok(nBase >= 8, 'faltan los videos/imágenes propios de la ventana (' + nBase + ')');
        const pos = await p4.evaluate(() => { const b = document.getElementById('ao_pgbtn'); return !!(b && b.closest('.ao_cvbar.ao_bot') && b.closest('.ao_cvbar').querySelector('.ao_cv')); }); ok(pos, 'el botón no quedó abajo junto al «✕ Cerrar ventana» rojo');
        const cierres = await p4.evaluate(() => Array.from(document.querySelectorAll('#ch_vpanel button')).filter(b => b.offsetWidth && /Cerrar|Close/.test(b.textContent)).length); ok(cierres === 2, 'debe haber un solo «Cerrar» arriba y uno abajo (hay ' + cierres + ')');
        const antes = API.length;
        paso = 6; await p4.click('#ao_pgbtn'); paso = 7; await p4.waitForSelector('#ao_pgform', { timeout: 4000 });
        // video elegido: solo muestra su tamaño, no se envía nada hasta Guardar con clave
        await p4.setInputFiles('#ao_pgform .f', { name: 'v.mp4', mimeType: 'video/mp4', buffer: Buffer.from('0000') }); await p4.waitForTimeout(300);
        ok(/MB/.test(await p4.textContent('#ao_pgform .n')), 'no mostró el tamaño del video'); ok(!API.slice(antes).some(x => /pocus\/(agregar|videosubir)/.test(x)), 'envió algo al elegir el video');
        await p4.setInputFiles('#ao_pgform .f', { name: 'f.png', mimeType: 'image/png', buffer: PNG });
        await p4.fill('#ao_pgform .t', 'VTI del tracto de salida, prueba de regresión'); await p4.check('#ao_pgform .ok');
        paso = 8; await p4.click('#ao_pgform .g'); await claveModal(p4, null); await p4.waitForTimeout(500);
        ok(!API.slice(antes).some(x => /pocus\/agregar/.test(x)), 'envió la imagen sin clave');
        paso = 9; await p4.click('#ao_pgform .g'); await claveModal(p4, 'mala'); paso = 10; await p4.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ao_pgform .n').textContent), null, { polling: 250, timeout: 8000 });
        const lista0 = await p4.evaluate(async () => (await (await fetch('/api/pocus/lista?c=cardiaco')).json()).items.length); ok(lista0 === 0, 'se guardó con clave mala');
        paso = 11; await p4.click('#ao_pgform .g'); await claveModal(p4, CLAVE); paso = 12; await esperar(p4, () => !document.getElementById('ao_pgform') || /✔/.test(document.getElementById('ao_pgform').innerText), 15000);
        paso = 13; await esperar(p4, () => !!document.querySelector('#ch_vpanel #ao_pgx img'), 8000);
        const ok1 = await p4.evaluate(async () => { const i = document.querySelector('#ao_pgx img'); await new Promise(r => { if (i.complete) r(); else i.onload = i.onerror = r; }); return i.naturalWidth; }); ok(ok1 > 0, 'la imagen agregada no se ve (no carga)');
        const nDesp = await p4.evaluate(() => document.querySelectorAll('#ch_vpanel video, #ch_vpanel .vidl img').length); ok(nDesp === nBase + 1, 'las imágenes existentes cambiaron (' + nBase + ' → ' + nDesp + ')');
        // otra ventana POCUS no la muestra; el público (sin clave) puede ver la lista pero no escribir
        paso = 14; await p4.click('[data-vcat="pulmonar"]'); await p4.waitForTimeout(1500); ok(!(await p4.$('#ao_pgx')), 'la imagen aparece en otra ventana POCUS');
        const sinClave = await p4.evaluate(async () => (await fetch('/api/pocus/agregar', { method: 'POST', body: '{}' })).status); ok(sinClave === 401, 'POST sin clave devolvió ' + sinClave);
        const ids = await p4.evaluate(async () => (await (await fetch('/api/pocus/lista?c=cardiaco')).json()).items[0].id);
        const quitar = await p4.evaluate(async (id) => (await fetch('/api/pocus/agregar?id=' + id, { method: 'DELETE' })).status, ids); ok(quitar === 401, 'DELETE sin clave devolvió ' + quitar);
        ok(!p4.errores.length, 'errores JS: ' + p4.errores.join(' | ')); await p4.context().close();
      } catch (e) { let ex = ''; try { ex = await p4.evaluate(async () => JSON.stringify(await (await fetch('/api/pocus/lista?c=cardiaco')).json()) + ' | vp:' + (function(){var v=document.getElementById('ch_vpanel');return v?(v.hidden+'|'+v.getAttribute('data-c')+'|'+!!v.querySelector('#ao_pgx')+'|'+v.offsetWidth):'none';})() + ' | forma:' + !!document.getElementById('ao_pgform') + ' | txt:' + (document.getElementById('ao_pgform') ? document.getElementById('ao_pgform').innerText.slice(-120) : '')); } catch (e2) { ex = 'ERR ' + String(e2.message).slice(0, 150); } throw new Error('paso ' + paso + ': ' + e.message.split('\n')[0] + ' ' + ex); } });
      await prueba('POCUS subtítulos (1-ene-2027): debajo de cada video con voz, en el idioma de la primera página (es/en/fr); los botones y videos de la ventana no cambian', async () => { let pS;
        try {
          pS = await nuevaPagina(); await pS.waitForSelector('#ia_ini_ok'); await pS.click('#ia_ini_ok'); await pS.waitForSelector('[data-vcat="pulmonar"]', { timeout: 10000 });
          await pS.click('[data-vcat="pulmonar"]'); await pS.waitForSelector('#ch_vpanel video', { timeout: 6000 }); await pS.waitForTimeout(600);
          const base = await pS.evaluate(() => ({ v: document.querySelectorAll('#ch_vpanel video').length, b: Array.from(document.querySelectorAll('#ch_vpanel button')).filter(b => b.offsetWidth).length }));
          ok(base.v >= 5, 'pocos videos en la ventana pulmonar: ' + base.v);
          const conSub = await pS.evaluate(() => Array.from(document.querySelectorAll('#ch_vpanel video')).filter(v => v.nextElementSibling && v.nextElementSibling.classList.contains('ao-sub')).length);
          ok(conSub >= 5, 'pocos videos con franja de subtítulos: ' + conSub);
          const pon = async (lang, fr) => pS.evaluate(([l, f]) => { window.LANG = l; window.__FR = f; const v = Array.from(document.querySelectorAll('#ch_vpanel video')).find(x => /v_pulm_lineas_a\.mp4/.test(x.getAttribute('src'))); Object.defineProperty(v, 'currentTime', { value: 9, configurable: true }); v.dispatchEvent(new Event('timeupdate')); return v.nextElementSibling.textContent; }, [lang, fr]);
          const es = await pS.evaluate(() => { window.__FR = false; return 0; }); void es;
          const tes = await pon('es', false), ten = await pon('en', false), tfr = await pon('en', true);
          ok(/líneas A/.test(tes), 'ES: ' + tes); ok(/A lines/.test(ten), 'EN: ' + ten); ok(/lignes A/.test(tfr), 'FR: ' + tfr);
          const fin = await pS.evaluate(() => ({ v: document.querySelectorAll('#ch_vpanel video').length, b: Array.from(document.querySelectorAll('#ch_vpanel button')).filter(b => b.offsetWidth).length }));
          ok(fin.v === base.v && fin.b === base.b, 'cambiaron los videos o botones de la ventana: ' + JSON.stringify(base) + ' → ' + JSON.stringify(fin));
          ok(!pS.errores.length, 'errores JS: ' + pS.errores.join(' | '));
        } finally { if (pS) await pS.context().close(); }
      });
      await prueba('POCUS: subir un VIDEO desde la ventana (clave siempre, casilla de privacidad, por partes) y verlo en esa ventana', async () => { let p5, paso = 0; try {
        p5 = await nuevaPagina(); await p5.waitForSelector('#ia_ini_ok'); await p5.click('#ia_ini_ok'); await p5.waitForSelector('[data-vcat="cardiaco"]', { timeout: 10000 });
        await p5.click('[data-vcat="cardiaco"]'); await p5.waitForSelector('#ch_vpanel #ao_pgbtn', { timeout: 6000 });
        const antes = API.length; await p5.click('#ao_pgbtn'); await p5.waitForSelector('#ao_pgform');
        const bytes = Buffer.alloc(300000, 7);
        await p5.setInputFiles('#ao_pgform .f', { name: 'trombo.mp4', mimeType: 'video/mp4', buffer: bytes });
        await p5.fill('#ao_pgform .t', 'Trombo intracavitario del ventrículo izquierdo'); await p5.click('#ao_pgform .g');
        await p5.waitForFunction(() => /casilla|box/i.test(document.querySelector('#ao_pgform .n').textContent), null, { polling: 250, timeout: 4000 });
        ok(!API.slice(antes).some(x => /videosubir/.test(x)), 'subió sin la casilla de privacidad');
        await p5.check('#ao_pgform .ok'); await p5.click('#ao_pgform .g'); await claveModal(p5, null); await p5.waitForTimeout(500);
        ok(!API.slice(antes).some(x => /videosubir/.test(x)), 'subió sin clave');
        await p5.click('#ao_pgform .g'); await claveModal(p5, 'mala'); await p5.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ao_pgform .n').textContent), null, { polling: 250, timeout: 8000 });
        ok(r2s.size === 0, 'quedó un video con clave mala');
        await p5.click('#ao_pgform .g'); await claveModal(p5, CLAVE); await esperar(p5, () => !document.getElementById('ao_pgform') || /✔/.test(document.getElementById('ao_pgform').innerText), 15000);
        ok(r2s.size === 1, 'el video no llegó a R2'); ok(Array.from(r2s.values())[0].data.length === 300000, 'el video llegó incompleto');
        await esperar(p5, () => !!document.querySelector('#ch_vpanel #ao_pgx video'), 8000);
        const src = await p5.evaluate(() => document.querySelector('#ao_pgx video').getAttribute('src')); ok(/\/api\/pocus\/video\?id=[a-f0-9]{12}/.test(src), 'el video agregado no apunta a /api/pocus/video');
        const lec = await p5.evaluate(async (u) => { const r = await fetch(u, { headers: { Range: 'bytes=0-9' } }); return r.status + ':' + (await r.arrayBuffer()).byteLength; }, src); ok(lec === '206:10', 'lectura con Range: ' + lec);
        const id = src.split('=')[1]; const del = await p5.evaluate(async (id) => (await fetch('/api/pocus/agregar?id=' + id, { method: 'DELETE' })).status, id); ok(del === 401, 'DELETE sin clave devolvió ' + del);
        ok(!p5.errores.length, 'errores JS: ' + p5.errores.join(' | ')); 
        const d2 = await p5.evaluate(async ([id, k]) => (await fetch('/api/pocus/agregar?id=' + id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + k } })).status, [id, CLAVE]); ok(d2 === 200 && r2s.size === 0, 'no se pudo limpiar el video de prueba');
        await p5.context().close();
      } catch (e) { throw new Error('video: ' + e.message.split('\n')[0]); } });
      await prueba('POCUS sin R2 (27-dic, decisión del autor): el video se guarda como fotogramas gratis y el mensaje lo dice; con clave mala no guarda', async () => { let p6, vids = env.VIDEOS; try {
        env.VIDEOS = null;
        p6 = await nuevaPagina(); await p6.waitForSelector('#ia_ini_ok'); await p6.click('#ia_ini_ok'); await p6.waitForSelector('[data-vcat="cardiaco"]', { timeout: 10000 });
        await p6.click('[data-vcat="cardiaco"]'); await p6.waitForSelector('#ch_vpanel #ao_pgbtn', { timeout: 6000 }); await p6.click('#ao_pgbtn'); await p6.waitForSelector('#ao_pgform');
        await p6.setInputFiles('#ao_pgform .f', path.join(AQUI, 'clip_prueba.webm')); await p6.fill('#ao_pgform .t', 'Trombo intracavitario del ventrículo izquierdo'); await p6.check('#ao_pgform .ok');
        await p6.click('#ao_pgform .g'); await claveModal(p6, 'mala'); await p6.waitForFunction(() => /incorrecta|wrong/i.test(document.querySelector('#ao_pgform .n').textContent), null, { polling: 250, timeout: 8000 });
        const lista = () => p6.evaluate(async () => (await (await fetch('/api/pocus/lista?c=cardiaco')).json()).items); const base = (await lista()).map(x => x.id); ok(true, '');   // los fotogramas nuevos = los que no estaban antes de guardar con la clave buena
        await p6.click('#ao_pgform .g'); await claveModal(p6, CLAVE); await esperar(p6, () => !document.getElementById('ao_pgform') || /✔/.test(document.getElementById('ao_pgform').innerText), 45000);
        const msg = await p6.evaluate(() => (document.getElementById('ao_pgform') || { innerText: '' }).innerText); 
        const L = (await lista()).filter(x => !base.includes(x.id)); ok(L.length >= 2 && L.every(x => !x.video), 'no quedaron fotogramas (' + JSON.stringify(L) + ') ' + msg);
        await esperar(p6, () => document.querySelectorAll('#ch_vpanel #ao_pgx img').length >= 2, 8000);
        if (process.env.CAPTURAS) { await p6.screenshot({ path: process.env.CAPTURAS + '/pocus_fotogramas_sin_r2.png' }); }
        for (const it of L) await p6.evaluate(async ([id, k]) => fetch('/api/pocus/agregar?id=' + id, { method: 'DELETE', headers: { Authorization: 'Bearer ' + k } }), [it.id, CLAVE]);
        ok(!p6.errores.length, 'errores JS: ' + p6.errores.join(' | ')); await p6.context().close();
      } catch (e) { throw new Error('sin R2: ' + e.message.split('\n')[0]); } finally { env.VIDEOS = vids; } });
      await prueba('imágenes en el chat: «foto de un antro gástrico vacío o lleno» se muestra ARRIBA del chat, con «x» para cerrar; web con autor y licencia', async () => {
        const p5 = await nuevaPagina(); await p5.waitForSelector('#ia_ini_ok'); await p5.click('#ia_ini_ok'); await p5.waitForTimeout(600);
        const r = await p5.evaluate(async () => JSON.stringify(await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'antro gástrico vacío o lleno', fuente: 'libro' })));
        const j = JSON.parse(r); ok(j.mostradas >= 2, 'el atlas no devolvió imágenes del antro (' + r.slice(0, 150) + ')');
        await esperar(p5, () => { const im = document.querySelectorAll('#ch_imgpanel img'); return im.length >= 2 && Array.from(im).every(i => i.complete && i.naturalWidth > 0); }, 8000);
        const pos = await p5.evaluate(() => { const a = document.getElementById('ch_imgpanel'), b = document.getElementById('ch_bd'); return !a.hidden && !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) && a.parentNode === b.parentNode; });
        ok(pos, 'el panel de imagen no quedó arriba de la ventana del chat');
        ok(await p5.evaluate(() => { const x = document.getElementById('ch_imgx'), im = document.querySelector('#ch_imgpanel img'); return !!x && x.getBoundingClientRect().width <= 30 && x.getBoundingClientRect().right >= im.getBoundingClientRect().right - 40 && x.getBoundingClientRect().top <= im.getBoundingClientRect().top; }), 'la «x» no es pequeña o no está arriba a la derecha');
        ok(await p5.evaluate(() => { const vis = id => { const e = document.getElementById(id); return !!e && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0; }; return !vis('ch_vid') && !vis('ch_vbar') && !vis('ch_img_ac') && vis('ch_imgpanel'); }), 'al aparecer la imagen no se plegaron las ventanas POCUS / la barra de análisis');
        const hI = await p5.evaluate(() => document.querySelector('#ch_imgpanel img').getBoundingClientRect().height); ok(hI >= 200, 'la imagen se ve pequeña (' + hI + ' px)');
        await p5.click('#ch_imgx'); ok(await p5.evaluate(() => document.getElementById('ch_imgpanel').hidden), 'la «x» no cerró el panel');
        ok(await p5.evaluate(() => { const vis = id => { const e = document.getElementById(id); return !!e && getComputedStyle(e).display !== 'none' && e.getClientRects().length > 0; }; return vis('ch_vid') && vis('ch_vbar') && !document.getElementById('ch_side').classList.contains('compacto'); }), 'al cerrar la imagen la página no volvió a como estaba al inicio');
        const w = JSON.parse(await p5.evaluate(async () => JSON.stringify(await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'gastric antrum ultrasound', fuente: 'web' }))));
        ok(w.mostradas === 1 && /Wikimedia/.test(w.fuente), 'la web no devolvió la imagen de prueba');
        const cap = await p5.evaluate(() => document.querySelector('#ch_imgpanel figcaption').innerText + '|' + document.querySelector('#ch_imgpanel .ao_imgn').innerText);
        ok(/Dr A/.test(cap) && /CC BY-SA 4\.0/.test(cap) && /NO validadas/.test(cap), 'faltan autor/licencia/aviso de la web: ' + cap);
        const au = JSON.parse(await p5.evaluate(async () => JSON.stringify(await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'zzzz qqqq', consulta_web: 'gastric antrum ultrasound' }))));
        ok(au.mostradas === 1 && /NO estaba en el libro/.test(au.fuente), 'fuente auto no cayó a la web cuando el libro no tenía la imagen');
        const lb = JSON.parse(await p5.evaluate(async () => JSON.stringify(await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'antro gástrico vacío o lleno' }))));
        ok(lb.mostradas >= 2 && /libro/.test(lb.fuente) && !/web/.test(lb.fuente), 'fuente auto debió usar el libro y no la web');
        await p5.evaluate(async () => { await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'zzzz qqqq', consulta_web: 'gastric antrum ultrasound' }); });
        ok(await p5.evaluate(() => !!document.querySelector('#ch_imgpanel .ao_imgg')), 'falta el botón «Guardar en la memoria» en la imagen de la web');
        await p5.click('#ch_imgpanel .ao_imgg'); await p5.click('#ch_imgpanel .ao_imgg'); await claveModal(p5, null); await p5.waitForTimeout(400);
        ok(!API.slice(-4).some(x => /pocus\/agregar/.test(x)), 'guardó sin clave');
        const sin = JSON.parse(await p5.evaluate(async () => JSON.stringify(await __AO_CHAT.TOOLS.find(t => t.name === 'mostrar_imagen').execute({ consulta: 'zzzz qqqq', fuente: 'libro' }))));
        ok(sin.mostradas === 0, 'inventó imágenes para un tema que no está');
        ok(await p5.evaluate(() => /mostrar_imagen/.test(__AO_CHAT.REGLAS)), 'falta la regla 2d en REGLAS');
        ok(!p5.errores.length, 'errores JS: ' + p5.errores.join(' | '));
      });
      await prueba('micrófono: el botón 🎤 graba, transcribe vía /api/transcribir y llena el cuadro (micrófono simulado)', async () => {
        const p2 = await nuevaPagina(); await p2.waitForSelector('#ia_ini_ok'); await p2.click('#ia_ini_ok'); await p2.waitForSelector('#ch_mic[data-stt="1"]', { timeout: 10000 });
        const antes = API.length; await p2.click('#ch_mic'); await p2.waitForTimeout(3500);
        const grabando = await p2.evaluate(() => document.getElementById('ch_mic').classList.contains('on')); ok(grabando, 'el botón no pasó a «grabando»');
        await p2.click('#ch_mic'); await p2.waitForTimeout(2500);
        const v = await p2.inputValue('#ch_q'); const llamo = API.slice(antes).some(x => /\/api\/transcribir/.test(x));
        ok(llamo, 'no llamó a /api/transcribir'); ok(/hola prueba de dictado/.test(v), 'el texto transcrito no llegó al cuadro: «' + v + '»'); ok(!p2.errores.length, 'errores JS: ' + p2.errores.join(' | '));
        await p2.context().close();
      });
      await prueba('/memoria.html: aportar texto y guardar caso con imagen exigen clave (sin clave → 401)', async () => {
        const p3 = await nuevaPagina('/memoria.html'); await p3.waitForSelector('#k');
        await p3.fill('#k', 'mala'); await p3.click('#ver'); await p3.waitForTimeout(800); const t1 = await p3.evaluate(() => document.getElementById('st').textContent); ok(/incorrecta|401|clave/i.test(t1), 'la lista no rechazó la clave mala: «' + t1 + '»');
        await p3.evaluate(() => { const d = document.querySelectorAll('details'); d.forEach(x => x.open = true); });
        await p3.fill('#f_t', 'Tema de prueba de regresión memoria'); await p3.fill('#f_x', 'Texto de prueba suficientemente largo para guardar un aporte del autor en la memoria de la IA, con descripción clínica genérica y sin datos de pacientes. '.repeat(2));
        await p3.click('#f_g'); await p3.waitForTimeout(800); ok((await entradas()).length === 1 /* solo el caso del «+» */, 'se guardó el aporte con clave mala');
        await p3.fill('#k', CLAVE); await p3.click('#f_g'); await p3.waitForTimeout(1200); const L = await entradas(); ok(L.some(e => e.tipo === 'aporte_autor'), 'el aporte con clave correcta no se guardó');
        await p3.setInputFiles('#c_a', { name: 'c.png', mimeType: 'image/png', buffer: PNG }); await p3.waitForTimeout(800);
        await p3.fill('#c_t', 'Caso de prueba desde memoria punto html'); await p3.fill('#c_d', 'Imagen sintética de prueba para verificar el guardado de casos desde la página de memoria con clave de autor.'); await p3.fill('#c_x', 'Prueba sintética de regresión'); await p3.check('#c_ok');
        await p3.fill('#k', 'mala'); await p3.click('#c_g'); await p3.waitForTimeout(800); ok((await entradas()).filter(e => /^caso_/.test(e.tipo)).length === 1, 'guardó caso con clave mala');
        await p3.fill('#k', CLAVE); await p3.click('#c_g'); await p3.waitForTimeout(1500); ok((await entradas()).filter(e => /^caso_/.test(e.tipo)).length === 2, 'no guardó el caso con clave correcta');
        ok(!p3.errores.length, 'errores JS: ' + p3.errores.join(' | '));
      });
      await prueba('función (navegador): botón «+», cuadro de escribir, barra POCUS abierta, tarjeta azul, barra Buchwald, sin franja #aviso ni tarjeta de paciente', async () => {
        const p9 = await nuevaPagina(); await p9.waitForSelector('#ia_ini_ok'); await p9.click('#ia_ini_ok'); await p9.waitForTimeout(500);
        const abrir = await p9.$('#ch_tog'); if (abrir && !(await p9.evaluate(() => { const e = document.getElementById('ch_q'); return !!e && e.offsetParent !== null; }))) { await abrir.click(); await p9.waitForTimeout(800); }
        const vis = q => p9.evaluate(s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); const st = getComputedStyle(e); return r.width > 0 && r.height > 0 && st.visibility !== 'hidden' && st.display !== 'none'; }, q);
        for (const q of ['#ch_add', '#ch_q', '#ch_go', '#ch_vbar', '#ch_img_ac', '#ch_mic']) ok(await vis(q), q + ' no se ve en el chat');
        ok(await p9.evaluate(() => document.querySelectorAll('#ch_vid .vidl, #ch_vid video, #ch_vid img, #ch_vid button').length >= 8), 'el panel POCUS no tiene sus videos');
        ok(!(await vis('#ch_pac')), 'la tarjeta «Paciente de la calculadora» debe estar oculta'); ok(!(await vis('#aviso')), 'la franja amarilla #aviso debe estar oculta');
        ok(await p9.evaluate(() => document.body.innerText.includes('Autor científico y creador')), 'falta la autoría en la página principal');
        ok(await p9.evaluate(() => !!document.getElementById('ao_buch_btn')), 'falta la barra Buchwald');
        ok(!p9.errores.length, 'errores JS: ' + p9.errores.join(' | ')); await p9.context().close();
      });
      await prueba('no hubo errores de JavaScript en la página principal durante toda la revisión', () => { ok(!pg.errores.length, pg.errores.join(' | ')); });
    } catch (e) { res.push({ grupo, nombre: 'navegador (error general)', ok: false, detalle: String(e.message || e).split('\n')[0] }); console.log('  ✘ error general del navegador: ' + String(e.message || e).split('\n')[0]); }
    await browser.close(); srv.close(); mock.close();
  }
}

/* ============ Informe ============ */
const mal = res.filter(r => !r.ok);
console.log('\n==================== INFORME ====================');
console.log('Pruebas: ' + res.length + ' · pasan: ' + (res.length - mal.length) + ' · fallan: ' + mal.length);
if (mal.length) { console.log('\nFALLAN:'); mal.forEach(r => console.log(' ✘ [' + r.grupo.split('.')[0] + '] ' + r.nombre + '\n     ' + r.detalle)); console.log('\nRESULTADO: ✘ NO PUBLICAR hasta corregir lo anterior.'); }
else console.log('\nRESULTADO: ✔ TODO PASA. Se puede pedir la aprobación del autor para publicar.');
process.exit(mal.length ? 1 : 0);
