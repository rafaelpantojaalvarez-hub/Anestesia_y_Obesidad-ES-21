s=open('index.orig.html').read()
css = """#ch_vid{display:flex;gap:6px;overflow-x:auto;padding:8px 12px;border-bottom:1px solid var(--br);align-items:center}
#ch_vid b{flex:none;font-size:.78rem;color:var(--mut)}
#ch_vid button{flex:none;font:inherit;font-size:.8rem;padding:6px 10px;border-radius:999px;border:1px solid var(--ac);background:var(--card);color:var(--ac);cursor:pointer;white-space:nowrap}
#ch_vid button:hover{background:var(--ac2)}
#ch_side .vidl{display:flex;flex-direction:column;gap:10px;margin-top:6px}
#ch_side .vidl video,#ch_side .vidl img{width:100%;max-height:60vh;background:#000;border-radius:8px;display:block}
#ch_side .vidl small{color:var(--mut)}
"""
a = "#ch_side .pie{font-size:.72rem;color:var(--mut);margin:8px 0}"
assert s.count(a)==1; s=s.replace(a, a+"\n"+css.strip())
h = '<div class="bd" id="ch_bd">'
assert s.count(h)==1; s=s.replace(h, '<div id="ch_vid" role="toolbar" aria-label="Videos POCUS"></div>\n<div id="ch_vpanel" class="vidpanel" hidden></div>\n'+h)
js = r"""
// ---- Videos POCUS (v81): pestañas arriba del chat y respuesta del chat cuando piden un video ----
var VID_URL = 'https://claude.ai/artifact/436LCvQgMeAT5GFKdt17Ed';
var VCAT = [
 { id: 'cardiaco', es: 'POCUS cardíaco', en: 'Cardiac POCUS', k: /card|coraz|heart|eco ?card|echo|tapse|ventric|fevi|lvef|falla|failure|valv|mitral|a[oó]rt|doppler|regurg|insuficien/i },
 { id: 'pulmonar', es: 'POCUS pulmonar', en: 'Lung POCUS', k: /pulm|lung|pleur|l[ií]neas? a|a-?lines|deslizam|sliding|diafrag|diaphrag|excursi|costofr/i },
 { id: 'neuroeje', es: 'POCUS de neuroeje', en: 'Neuraxial POCUS', k: /neuro ?eje|neurax|espinal|epidural|raqu|spinal|lumbar|columna|spine/i },
 { id: 'fast', es: 'FAST / E-FAST', en: 'FAST / E-FAST', k: /\be-?fast\b|\bfast\b|subx|hepatorr|esplenorr|morri|suprap|l[ií]quido libre|free fluid/i },
 { id: 'via-aerea', es: 'POCUS de vía aérea', en: 'Airway POCUS', k: /v[ií]a a[eé]rea|airway|tr[aá]que|esof|oesoph|esoph|lengua|tongue|cricot|intubaci|tubo|epigl|hioid|hyoid|ment[oó]n/i },
 { id: 'bloqueo', es: 'Bloqueo paragástrico', en: 'Paragastric block', k: /paragastr|parag[aá]str|pg-?anb|bloqueo (neural )?auton|autonomic (nerve|neural)/i },
  { id: 'antro', es: 'POCUS de antro gástrico', en: 'Gastric antrum POCUS', k: /antro|antrum|contenido g[aá]strico|gastric (content|ultrasound)|perlas/i }];
var VIDS = [
 { id: 'cardio-eje-largo-sano', c: 'cardiaco', f: 'v_cardio_eje_largo_sano', es: 'Eje largo paraesternal en un corazón sano', en: 'Parasternal long axis in a healthy heart', r: ['Fig. 6.9 · A2.7', 'Fig. 6.9 · A2.7'] },
 { id: 'cardio-eje-largo-paraesternal', c: 'cardiaco', f: 'v_cardio_eje_largo_paraesternal', es: 'Ventana paraesternal eje largo: adquisición en quirófano', en: 'Parasternal long-axis window: acquisition in the operating room', r: ['Fig. 6.9 · A2.7', 'Fig. 6.9 · A2.7'] },
 { id: 'cardio-hipertension-pulmonar', c: 'cardiaco', f: 'v_cardio_hipertension_pulmonar', es: 'Hipertensión pulmonar: dilatación del ventrículo derecho', en: 'Pulmonary hypertension: right ventricular dilation', r: ['Fig. 6.9 · A2.8', 'Fig. 6.9 · A2.8'] },
 { id: 'cardio-tapse', c: 'cardiaco', f: 'v_tapse_a4c', es: 'TAPSE en ventana apical de 4 cámaras', en: 'TAPSE in the apical 4-chamber view', r: ['Fig. 6.9 · A2.8', 'Fig. 6.9 · A2.8'] },
 { id: 'cardio-induccion', c: 'cardiaco', f: 'v_eco_induccion', es: 'Ecocardiograma en la inducción anestésica: función ventricular global', en: 'Echocardiography at anesthetic induction: global ventricular function', r: ['Fig. 6.9 · A2.8', 'Fig. 6.9 · A2.8'] },
 { id: 'cardio-tapse-foto', c: 'cardiaco', img: 'img/tapse_residente.jpg', es: 'TAPSE medido por un residente (imagen)', en: 'TAPSE measured by a resident (image)', r: ['Fig. 6.9', 'Fig. 6.9'] },
 { id: 'cardio-falla-doppler-mitral', c: 'cardiaco', f: 'v_cardio_falla_1', es: 'Falla cardiaca global: turbulencia (jet de regurgitación) al Doppler color en la válvula mitral, eje corto paraesternal', en: 'Global heart failure: turbulence (regurgitant jet) on color Doppler at the mitral valve, parasternal short axis', r: ['A2.8', 'A2.8'] },
 { id: 'cardio-falla-global', c: 'cardiaco', f: 'v_cardio_falla_2', es: 'Falla cardiaca global: contractilidad severamente comprometida, ventrículos derecho e izquierdo dilatados', en: 'Global heart failure: severely reduced contractility, dilated right and left ventricles', r: ['A2.8', 'A2.8'] },
 { id: 'cardio-falla-aortica', c: 'cardiaco', f: 'v_cardio_falla_3', es: 'Falla cardiaca global: eje corto paraesternal basal, válvula aórtica trivalva, aurículas y ventrículo derecho dilatados', en: 'Global heart failure: basal parasternal short axis, trileaflet aortic valve, dilated atria and right ventricle', r: ['A2.8', 'A2.8'] },
 { id: 'cardio-falla-eje-largo', c: 'cardiaco', f: 'v_cardio_falla_4', es: 'Falla cardiaca global: contractilidad y tamaño de las cavidades en el eje largo paraesternal', en: 'Global heart failure: contractility and chamber size in the parasternal long axis', r: ['A2.8', 'A2.8'] },
 { id: 'pulmon-excursion', c: 'pulmonar', f: 'v_excursion_convex', es: 'Sonda convexa para valorar la excursión pulmonar (diafragmática) en el paciente obeso', en: 'Convex probe to assess lung (diaphragmatic) excursion in the patient with obesity', r: ['Fig. 6.7 · A2.6', 'Fig. 6.7 · A2.6'] },
 { id: 'pulmon-excursion-costofrenica', c: 'pulmonar', f: 'v_pulm_excursion_costofrenica', es: 'Excursión diafragmática con sonda convexa, ventana costofrénica derecha (modo M)', en: 'Diaphragmatic excursion with a convex probe, right costophrenic window (M-mode)', r: ['Fig. 6.7 · A2.6', 'Fig. 6.7 · A2.6'] },
 { id: 'pulmon-excursion-metodo', c: 'pulmonar', f: 'v_pulm_excursion_metodo_1', es: 'Método para medir la excursión pulmonar (diafragmática) en modo M', en: 'How to measure lung (diaphragmatic) excursion in M-mode', r: ['Fig. 6.7 · A2.6', 'Fig. 6.7 · A2.6'] },
 { id: 'pulmon-lineas-a', c: 'pulmonar', f: 'v_pulm_lineas_a', es: 'Líneas A y deslizamiento pulmonar', en: 'A-lines and lung sliding', r: ['Fig. 6.8 · A2.5', 'Fig. 6.8 · A2.5'] },
 { id: 'pulmon-costofrenico', c: 'pulmonar', f: 'v_pulm_costofrenico', es: 'Deslizamiento pleural en los ángulos costofrénicos', en: 'Pleural sliding at the costophrenic angles', r: ['Fig. 6.8 · A2.5', 'Fig. 6.8 · A2.5'] },
 { id: 'neuro-sagital', c: 'neuroeje', f: 'v_neuro_sagital', es: 'Ecografía del neuroeje: vista sagital con transductor convexo', en: 'Neuraxial ultrasound: sagittal view with a convex transducer', r: ['Fig. 6.12 · 16.5 · A2.11', 'Fig. 6.12 · 16.5 · A2.11'] },
 { id: 'neuro-transverso', c: 'neuroeje', f: 'v_neuro_transverso', es: 'POCUS del neuroeje: plano transverso con sonda convexa', en: 'Neuraxial POCUS: transverse plane with a convex probe', r: ['Fig. 6.15 · 16.5 · A2.11', 'Fig. 6.15 · 16.5 · A2.11'] },
 { id: 'fast-ventanas', c: 'fast', f: 'v_fast_efast_ventanas', es: 'Ventanas para realizar FAST y E-FAST', en: 'Windows for FAST and E-FAST', r: ['Cap. 6, FAST posoperatorio', 'Ch. 6, postoperative FAST'] },
 { id: 'fast-subxifoidea', c: 'fast', f: 'v_fast_subxifoidea', es: 'FAST: ventana subxifoidea', en: 'FAST: subxiphoid window', r: ['Cap. 6, FAST posoperatorio', 'Ch. 6, postoperative FAST'] },
 { id: 'fast-hepatorrenal', c: 'fast', f: 'v_fast_hepato_espleno_supra', es: 'FAST: ventanas hepatorrenal, esplenorrenal y suprapúbica', en: 'FAST: hepatorenal, splenorenal and suprapubic windows', r: ['Cap. 6, FAST posoperatorio', 'Ch. 6, postoperative FAST'] },
 { id: 'bloqueo-paragastrico', c: 'bloqueo', f: 'v_bloqueo_paragastrico', es: 'Bloqueo neural autonómico paragástrico (PG-ANB) por vía laparoscópica', en: 'Laparoscopic paragastric autonomic nerve block (PG-ANB)', r: ['Fig. 11.3', 'Fig. 11.3'] },
 { id: 'antro-semilleno', c: 'antro', img: 'img/antro_semilleno.jpg', es: 'Antro semilleno con algo de contenido gástrico (imagen)', en: 'Half-full antrum with some gastric content (image)', r: ['Fig. 5.9 · A2.4', 'Fig. 5.9 · A2.4'] },
 { id: 'antro-decubito-lateral', c: 'antro', f: 'v_antro_decubito_lateral', es: 'Antro gástrico en decúbito lateral, con medición de diámetros', en: 'Gastric antrum in the lateral decubitus position, with diameter measurement', r: ['Fig. 5.9 · A2.4', 'Fig. 5.9 · A2.4'] },
 { id: 'antro-medicion-residuo', c: 'antro', img: 'img/antro_medicion_residuo.jpg', es: 'Medición del antro gástrico con residuo alimentario (imagen)', en: 'Gastric antrum measurement with food residue (image)', r: ['Fig. 5.9 · A2.4', 'Fig. 5.9 · A2.4'] },
 { id: 'antro-camara-llena', c: 'antro', f: 'v_antro_camara_llena', es: 'Cámara gástrica llena', en: 'Full gastric chamber', r: ['Fig. 5.9 · A2.4', 'Fig. 5.9 · A2.4'] },
 { id: 'va-lengua', c: 'via-aerea', f: 'v_va_lengua_sagital', es: 'Visualización de la lengua en plano sagital', en: 'Visualization of the tongue in the sagittal plane', r: ['Fig. 6.5', 'Fig. 6.5'] },
 { id: 'va-traquea-esofago', c: 'via-aerea', f: 'v_va_traquea_esofago', es: 'Sonoanatomía de la tráquea y el esófago', en: 'Sonoanatomy of the trachea and esophagus', r: ['Fig. 6.6 · A2.3', 'Fig. 6.6 · A2.3'] },
 { id: 'va-mento-hioidea', c: 'via-aerea', f: 'v_va_mento_hioidea', es: 'Medición de la distancia mentón-hioides', en: 'Measuring the hyomental distance', r: ['Fig. 6.5', 'Fig. 6.5'] },
 { id: 'va-piel-epiglotis', c: 'via-aerea', f: 'v_va_piel_epiglotis_1', es: 'Distancia piel-epiglotis', en: 'Skin-to-epiglottis distance', r: ['Tabla 6.2', 'Table 6.2'] },
 { id: 'va-piel-epiglotis-medicion', c: 'via-aerea', f: 'v_va_piel_epiglotis_2', es: 'Medición de la distancia piel-epiglotis', en: 'Measuring the skin-to-epiglottis distance', r: ['Tabla 6.2 · A2.3', 'Table 6.2 · A2.3'] },
 { id: 'va-cricotiroidea', c: 'via-aerea', f: 'v_va_cricotiroidea', es: 'Ecografía de la membrana cricotiroidea y los anillos traqueales', en: 'Ultrasound of the cricothyroid membrane and tracheal rings', r: ['Fig. 6.6 · A2.3', 'Fig. 6.6 · A2.3'] },
 { id: 'va-doble-traquea', c: 'via-aerea', img: 'img/doble_traquea.jpg', es: 'Signo de la doble tráquea: tubo endotraqueal en el esófago (imagen)', en: 'Double trachea sign: endotracheal tube in the esophagus (image)', r: ['', ''] }];
function vEsc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
function vLang() { return (window.LANG === 'en') ? 'en' : 'es'; }
function vidHtml(cat) {
  var L = vLang(), c = VCAT.filter(function (x) { return x.id === cat; })[0], it = VIDS.filter(function (v) { return v.c === cat; });
  var h = '<p><b>🎬 ' + vEsc(c[L]) + '</b></p>';
  if (!it.length) return h + '<p>' + vEsc(L === 'en' ? 'Videos for this category will be added soon.' : 'Los videos de esta categoría se agregarán pronto.') + '</p>';
  h += '<div class="vidl">' + it.map(function (v) {
    var m = v.img ? '<img src="' + v.img + '" alt="' + vEsc(v[L]) + '" loading="lazy">' : '<video controls playsinline preload="none" poster="p/' + v.f + '.jpg" src="v/' + v.f + '.mp4"></video>';
    var r = v.r[L === 'en' ? 1 : 0];
    return '<div>' + m + '<div><b>' + vEsc(v[L]) + '</b>' + (r ? ' <small>· ' + vEsc((L === 'en' ? 'Book: ' : 'Libro: ') + r) + '</small>' : '') + '</div></div>';
  }).join('') + '</div>';
  return h + '<p><small><a href="' + VID_URL + (L === 'en' ? '#en' : '') + '" target="_blank" rel="noopener">' + vEsc(L === 'en' ? 'Open the full video library' : 'Abrir la videoteca completa') + '</a></small></p>';
}
function cierraVid() { var pn = $('ch_vpanel'); if (!pn) return; Array.prototype.forEach.call(pn.querySelectorAll('video'), function (v) { try { v.pause(); } catch (e) {} }); pn.hidden = true; pn.innerHTML = ''; pn.removeAttribute('data-c'); Array.prototype.forEach.call(document.querySelectorAll('[data-vcat]'), function (b) { b.setAttribute('aria-pressed', 'false'); }); }
function pintaVid() {
  var b = $('ch_vid'); if (!b) return; var L = vLang();
  b.innerHTML = '<b>' + (L === 'en' ? 'Videos:' : 'Videos:') + '</b>' + VCAT.map(function (c) { return '<button type="button" data-vcat="' + c.id + '">' + vEsc(c[L]) + '</button>'; }).join('');
}
document.addEventListener('click', function (e) {
  var t = e.target && e.target.closest ? e.target.closest('[data-vcat]') : null; if (!t) return;
  var c = t.getAttribute('data-vcat'), pn = $('ch_vpanel'); if (!pn) return;
  if (!pn.hidden && pn.getAttribute('data-c') === c) { cierraVid(); return; }
  pn.setAttribute('data-c', c); pn.hidden = false;
  pn.innerHTML = '<div class="vph"><button type="button" id="ch_vclose">' + (vLang() === 'en' ? '✕ Close videos' : '✕ Cerrar videos') + '</button></div>' + vidHtml(c);
  Array.prototype.forEach.call(document.querySelectorAll('[data-vcat]'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-vcat') === c ? 'true' : 'false'); });
  $('ch_vclose').onclick = cierraVid; pn.scrollTop = 0;
});
var enviarBase = enviar;
enviar = async function (texto) {
  var q = String(texto || '');
  if (!ocupado && !ADJ.length && /\bv[ií]deos?\b/i.test(q)) {
    var cats = VCAT.filter(function (c) { return c.k.test(q); }).map(function (c) { return c.id; });
    if (!cats.length && /pocus|ecograf|ultras|ultrasound|eco\b/i.test(q)) cats = VCAT.map(function (c) { return c.id; });
    if (cats.length) { agrega('u', esc(q)); $('ch_q').value = ''; cats.forEach(function (c) { agrega('a', vidHtml(c)); }); return; }
  }
  return enviarBase(texto);
};
$('ch_f').onsubmit = function (e) { e.preventDefault(); enviar($('ch_q').value); };
$('ch_q').onkeydown = function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); enviar($('ch_q').value); } };
pintaVid();
"""
anchor = "window.chatIdioma = function () { aplicarIdioma(); pintaAdj(); accesoImg(); };"
assert s.count(anchor)==1
s = s.replace(anchor, js.strip()+"\nwindow.chatIdioma = function () { aplicarIdioma(); pintaAdj(); accesoImg(); cierraVid(); pintaVid(); };")
open('index.html','w').write(s)
print('ok', len(s))
