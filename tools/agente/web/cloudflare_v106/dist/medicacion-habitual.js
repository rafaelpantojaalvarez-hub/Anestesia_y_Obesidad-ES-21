/* Ventana azul «Medicación habitual del paciente y recomendaciones perioperatorias» (pedido del autor por voz, 28-dic-2026).
 * Va justo después de «Ingrese comorbilidades». Al tocar la barra salen los GRUPOS; al tocar un grupo salen enseguida sus CLASES de fármacos
 * (no medicamentos sueltos), cada una con su cuadrito: suspender / continuar / opcional / decisión individual / no verificado, el tiempo y la fuente.
 * Es texto FIJO: no consulta al modelo y NO calcula dosis (ninguna cifra en mg ni mg/kg). Decisión del autor: seguir libro v107 y guías, y marcar lo que
 * no se pudo verificar. Fuentes: libro v107 (tabla 3.5, cap. 4, cap. 5, A1.10); Stop-or-Not (JAMA 2024); consenso británico 2025 GLP-1/SGLT2 (Anaesthesia 2025,
 * doi 10.1111/anae.16541); guía multisociedad GLP-1 2024; ACCP 2022 (antitrombóticos); AHA/ACC 2024 (doi 10.1161/CIR.0000000000001285); ASRA 5.ª ed. 2025.
 * marca: L = libro v107; G = guía leída en la fuente; PV = por verificar (no confirmado por los autores). */
(function () {
  'use strict';
  var CON = { S: 'suspender', C: 'continuar', O: 'opcional', I: 'individual', N: 'noverificado' };

  var G = [
    { id: 'hta', es: 'Antihipertensivos', en: 'Antihypertensives', cl: [
      { es: 'ARA-II e IECA', en: 'ARBs and ACE inhibitors', c: 'O',
        t_es: 'Omitir la dosis de la mañana (≈ 24 h) o continuar: ambas son válidas', t_en: 'Skip the morning dose (≈ 24 h) or continue: both are acceptable',
        n_es: 'Omitir reduce la hipotensión en la inducción; continuar es razonable en insuficiencia cardíaca con fracción reducida o hipertensión de difícil control. Reiniciar cuando esté estable y euvolémico.',
        n_en: 'Skipping lowers hypotension at induction; continuing is reasonable in heart failure with reduced ejection fraction or hard-to-control hypertension. Restart once stable and euvolemic.',
        f: 'Libro v107 3.5 y 4.1; Stop-or-Not, JAMA 2024', m: 'L' },
      { es: 'Betabloqueadores', en: 'Beta-blockers', c: 'C', t_es: 'Continuar, incluida la mañana de la cirugía', t_en: 'Continue, including the morning of surgery',
        n_es: 'No iniciar uno nuevo el día previo.', n_en: 'Do not start a new one the day before.', f: 'Libro v107 3.5', m: 'L' },
      { es: 'Calcioantagonistas', en: 'Calcium channel blockers', c: 'C', t_es: 'Continuar (pueden darse)', t_en: 'Continue (may be given)',
        n_es: '', n_en: '', f: 'Libro v107 cap. 4', m: 'L' },
      { es: 'Diuréticos', en: 'Diuretics', c: 'S', t_es: 'Omitir la mañana de la cirugía', t_en: 'Skip on the morning of surgery',
        n_es: 'Controlar el potasio.', n_en: 'Check potassium.', f: 'Libro v107 3.5', m: 'L' }
    ] },
    { id: 'dm', es: 'Hipoglicemiantes e insulinas', en: 'Glucose-lowering drugs and insulins', cl: [
      { es: 'Metformina', en: 'Metformin', c: 'S', t_es: 'Omitir el día de la cirugía', t_en: 'Skip on the day of surgery',
        n_es: 'Reiniciar con tolerancia oral y función renal estable. Con insuficiencia renal o contraste, decida el especialista si anticipa la suspensión.',
        n_en: 'Restart with oral tolerance and stable kidney function. With kidney failure or contrast, the specialist decides whether to stop earlier.',
        f: 'Libro v107 3.5 y cap. 4', m: 'L' },
      { es: 'Sulfonilureas', en: 'Sulfonylureas', c: 'S', t_es: 'Omitir la mañana de la cirugía', t_en: 'Skip on the morning of surgery',
        n_es: 'Riesgo de hipoglucemia con el ayuno. Tiempo exacto sin confirmar en una guía 2022+.', n_en: 'Risk of hypoglycemia while fasting. Exact timing not confirmed in a 2022+ guideline.',
        f: 'Práctica habitual; sin guía confirmada por los autores', m: 'PV' },
      { es: 'Inhibidores de DPP-4', en: 'DPP-4 inhibitors', c: 'O', t_es: 'Pueden continuarse u omitirse el día de la cirugía', t_en: 'May be continued or skipped on the day of surgery',
        n_es: 'Bajo riesgo de hipoglucemia.', n_en: 'Low risk of hypoglycemia.', f: 'Sin guía confirmada por los autores', m: 'PV' },
      { es: 'Inhibidores de SGLT2', en: 'SGLT2 inhibitors', c: 'S', t_es: 'Suspender 3 días antes (ertugliflozina: 4 días)', t_en: 'Stop 3 days before (ertugliflozin: 4 days)',
        n_es: 'Riesgo de cetoacidosis euglucémica. El consenso británico 2025 acepta omitirlos solo el día previo y el día de la cirugía; el libro y la FDA piden 3–4 días. Con dieta de reducción hepática, desde que empieza. Reiniciar con ingesta normal.',
        n_en: 'Risk of euglycemic ketoacidosis. The 2025 UK consensus accepts omitting only the day before and the day of surgery; the book and the FDA ask for 3–4 days. With a liver-reduction diet, stop when it starts. Restart with normal intake.',
        f: 'Libro v107 3.5 y A4.1; FDA; Anaesthesia 2025 (doi 10.1111/anae.16541)', m: 'G' },
      { es: 'Agonistas GLP-1 y GIP/GLP-1 (semaglutida, tirzepatida…)', en: 'GLP-1 and GIP/GLP-1 agonists (semaglutide, tirzepatide…)', c: 'I',
        t_es: 'No se suspenden de rutina: se estratifica el riesgo de aspiración', t_en: 'Not stopped routinely: aspiration risk is stratified',
        n_es: 'Dieta líquida 24 h antes en dosis altas, ayuno estándar y ecografía gástrica si hay síntomas o sospecha de residuo. Diferir la cirugía electiva si está en escalada de dosis (4–8 semanas) o con náuseas, vómito o dolor abdominal. Decisión compartida entre anestesiólogo, cirujano y médico tratante.',
        n_en: 'Liquid diet for 24 h in high doses, standard fasting, and gastric ultrasound if symptoms or suspected residue. Defer elective surgery during dose escalation (4–8 weeks) or with nausea, vomiting or abdominal pain. Shared decision among anesthesiologist, surgeon and prescriber.',
        f: 'Libro v107 cap. 5; guía multisociedad 2024; Anaesthesia 2025', m: 'G' },
      { es: 'Insulina basal de acción prolongada', en: 'Long-acting basal insulin', c: 'I', t_es: 'Reducir la dosis de la noche previa', t_en: 'Reduce the dose of the night before',
        n_es: 'El libro propone una reducción de alrededor de 20–25 %; ajustar según el protocolo institucional.', n_en: 'The book suggests about a 20–25% reduction; adjust per institutional protocol.',
        f: 'Libro v107 3.5', m: 'L' },
      { es: 'Insulina NPH o mezclas', en: 'NPH or premixed insulin', c: 'I', t_es: 'Dar la mitad de la dosis de la mañana de la cirugía', t_en: 'Give half of the morning dose on the day of surgery',
        n_es: 'Criterio habitual de práctica; no confirmado en una guía 2022+ por los autores. Vigilar la glucemia.', n_en: 'Usual practice; not confirmed in a 2022+ guideline by the authors. Monitor glucose.',
        f: 'Práctica habitual; indicado por el autor', m: 'PV' },
      { es: 'Insulina regular, rápida o prandial', en: 'Regular, rapid-acting or prandial insulin', c: 'S', t_es: 'No aplicarla mientras esté en ayuno', t_en: 'Do not give it while fasting',
        n_es: 'Corregir la hiperglucemia en quirófano según protocolo.', n_en: 'Correct hyperglycemia in the operating room per protocol.', f: 'Libro v107 3.5', m: 'L' }
    ] },
    { id: 'ap', es: 'Antiagregantes plaquetarios', en: 'Antiplatelet drugs', cl: [
      { es: 'Aspirina', en: 'Aspirin', c: 'C', t_es: 'Continuar en cirugía no cardíaca', t_en: 'Continue in noncardiac surgery',
        n_es: 'Si se decide suspenderla, hacerlo dentro de los 7 días previos.', n_en: 'If it is stopped, do so within the 7 days before.', f: 'ACCP 2022 (resumen)', m: 'G' },
      { es: 'Inhibidores P2Y12', en: 'P2Y12 inhibitors', c: 'I', t_es: 'Clopidogrel 5 días; ticagrelor 3–5 días; prasugrel 7–10 días antes',
        t_en: 'Clopidogrel 5 days; ticagrelor 3–5 days; prasugrel 7–10 days before',
        n_es: 'Solo con aval del cardiólogo. Con stent coronario reciente (menos de 12 semanas) no suspender sin cardiología.', n_en: 'Only with cardiologist approval. With a recent coronary stent (under 12 weeks) do not stop without cardiology.',
        f: 'ACCP 2022 (resumen)', m: 'G' }
    ] },
    { id: 'ac', es: 'Anticoagulantes', en: 'Anticoagulants', cl: [
      { es: 'Anticoagulantes orales directos (apixabán, rivaroxabán, edoxabán, dabigatrán)', en: 'Direct oral anticoagulants (apixaban, rivaroxaban, edoxaban, dabigatran)', c: 'S',
        t_es: 'Suspender 24 h (riesgo de sangrado bajo o moderado) o 48 h (alto); con bloqueo neuroaxial, 72 h',
        t_en: 'Stop 24 h (low or moderate bleeding risk) or 48 h (high); with neuraxial block, 72 h',
        n_es: 'Con función renal normal y sin terapia puente. Dabigatrán con filtrado menor de 50 mL/min: 3–4 días. Reinicio: 24 h (riesgo bajo) o 48–72 h (alto). La cifra de 72 h para bloqueo neuroaxial proviene de ASRA y no se pudo confirmar en el texto completo. En el posoperatorio bariátrico agudo el libro no usa ACOD en las primeras 4 semanas (A1.10).',
        n_en: 'With normal kidney function and no bridging. Dabigatran with filtration under 50 mL/min: 3–4 days. Restart: 24 h (low risk) or 48–72 h (high). The 72 h figure for neuraxial block comes from ASRA and could not be confirmed in the full text. In the acute bariatric postoperative period the book does not use DOACs in the first 4 weeks (A1.10).',
        f: 'ACCP 2022; ASRA 2025 (72 h por confirmar); libro v107 cap. 4 y A1.10', m: 'G' },
      { es: 'Heparinas de bajo peso molecular', en: 'Low-molecular-weight heparins', c: 'S',
        t_es: 'Última dosis profiláctica ≥ 12 h antes y terapéutica ≥ 24 h antes de un bloqueo neuroaxial', t_en: 'Last prophylactic dose ≥ 12 h and therapeutic dose ≥ 24 h before a neuraxial block',
        n_es: 'Intervalos de ASRA, no confirmados en el texto completo. La enoxaparina profiláctica por IMC está en el libro (cap. 17).', n_en: 'ASRA intervals, not confirmed in the full text. Prophylactic enoxaparin by BMI is in the book (ch. 17).',
        f: 'ASRA 2025 (por confirmar); ACCP 2022', m: 'PV' },
      { es: 'Antagonistas de la vitamina K (warfarina)', en: 'Vitamin K antagonists (warfarin)', c: 'S', t_es: 'Suspender al menos 5 días antes', t_en: 'Stop at least 5 days before',
        n_es: 'Puente con heparina solo si el riesgo trombótico es alto (válvula mecánica mitral, trombosis reciente, fibrilación auricular de alto riesgo). Reiniciar a las 12–24 h si hay hemostasia.',
        n_en: 'Heparin bridging only if thrombotic risk is high (mechanical mitral valve, recent thrombosis, high-risk atrial fibrillation). Restart at 12–24 h if hemostasis is secure.',
        f: 'ACCP 2022 (resumen)', m: 'G' }
    ] },
    { id: 'br', es: 'Broncodilatadores', en: 'Bronchodilators', cl: [
      { es: 'Broncodilatadores inhalados', en: 'Inhaled bronchodilators', c: 'C', t_es: 'Continuar, incluida la mañana de la cirugía', t_en: 'Continue, including the morning of surgery',
        n_es: 'Llevar el inhalador al quirófano.', n_en: 'Bring the inhaler to the operating room.', f: 'Práctica habitual; sin guía confirmada por los autores', m: 'PV' }
    ] },
    { id: 'ot', es: 'Otros medicamentos', en: 'Other medications', cl: [
      { es: 'Estatinas', en: 'Statins', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: '', n_en: '', f: 'AHA/ACC 2024 (detalle por confirmar)', m: 'PV' },
      { es: 'Corticoides crónicos', en: 'Chronic corticosteroids', c: 'C', t_es: 'Continuar; el especialista valora dosis de estrés', t_en: 'Continue; the specialist assesses stress dosing',
        n_es: 'Depende de la dosis y del tiempo de uso.', n_en: 'Depends on dose and duration of use.', f: 'Sin guía confirmada por los autores', m: 'PV' },
      { es: 'Levotiroxina', en: 'Levothyroxine', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: '', n_en: '', f: 'Sin guía confirmada por los autores', m: 'PV' },
      { es: 'Antidepresivos y ansiolíticos', en: 'Antidepressants and anxiolytics', c: 'C', t_es: 'Continuar', t_en: 'Continue',
        n_es: 'Cuidado con la interacción de los serotoninérgicos con opioides. Los IMAO los decide el especialista.', n_en: 'Beware of serotonergic interactions with opioids. MAOIs are decided by the specialist.',
        f: 'Libro v107 3.5', m: 'L' },
      { es: 'Anticonvulsivantes', en: 'Anticonvulsants', c: 'C', t_es: 'Continuar', t_en: 'Continue', n_es: '', n_en: '', f: 'Sin guía confirmada por los autores', m: 'PV' },
      { es: 'Fármacos para bajar de peso (fentermina, topiramato)', en: 'Weight-loss drugs (phentermine, topiramate)', c: 'N',
        t_es: 'No hay evidencia verificada: decide el especialista', t_en: 'No verified evidence: the specialist decides',
        n_es: 'No se encontró guía perioperatoria publicada en PubMed. Avisar al anestesiólogo.', n_en: 'No published perioperative guideline was found in PubMed. Inform the anesthesiologist.',
        f: 'Sin fuente', m: 'PV' }
    ] }
  ];
  window.__AO_MEDHAB = { grupos: G, conductas: CON };

  var TX = {
    es: { barra: '💊 Medicación habitual del paciente y recomendaciones perioperatorias', S: 'SUSPENDER', C: 'CONTINUAR', O: 'OPCIONAL', I: 'INDIVIDUAL', N: 'NO VERIFICADO',
      L: 'Libro v107', G: 'Guía', PV: 'Por verificar', fuente: 'Fuente', aviso: 'Referencia general; no calcula dosis. La decisión final es del especialista, junto con el cirujano y el médico tratante. Lo marcado «Por verificar» no está confirmado por los autores.' },
    en: { barra: '💊 Patient’s usual medication and perioperative recommendations', S: 'STOP', C: 'CONTINUE', O: 'OPTIONAL', I: 'INDIVIDUAL', N: 'NOT VERIFIED',
      L: 'Book v107', G: 'Guideline', PV: 'To verify', fuente: 'Source', aviso: 'General reference; it does not calculate doses. The final decision belongs to the specialist, with the surgeon and the treating physician. Items marked “To verify” are not confirmed by the authors.' }
  };
  function en() { try { return document.documentElement.lang === 'en' || (window.S && window.S.IDIOMA === 'en') || (typeof LANG !== 'undefined' && LANG === 'en'); } catch (e) { return false; } }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var abiertoBarra = false, abiertoGrupo = null, idiomaPintado = null;

  function pinta() {
    var raiz = document.getElementById('ao_med'); if (!raiz) return;
    var e = en(), T = TX[e ? 'en' : 'es'], L = e ? 'en' : 'es';
    var btn = document.getElementById('ao_med_btn');
    btn.textContent = T.barra; btn.setAttribute('aria-expanded', abiertoBarra ? 'true' : 'false');
    var cuerpo = document.getElementById('ao_med_cuerpo'); cuerpo.hidden = !abiertoBarra;
    if (!abiertoBarra) { idiomaPintado = null; return; }
    var h = '<div class="aomed-grupos">';
    G.forEach(function (g) {
      var ab = abiertoGrupo === g.id;
      h += '<div class="aomed-g"><button type="button" class="aomed-gb" data-g="' + g.id + '" aria-expanded="' + ab + '">' + esc(g[L]) + '<span class="aomed-fl">' + (ab ? ' ▲' : ' ▼') + '</span></button>';
      if (ab) {
        h += '<div class="aomed-cls">';
        g.cl.forEach(function (c) {
          var nota = c['n_' + L];
          h += '<div class="aomed-c aomed-' + c.c + '"><div class="aomed-ct"><b>' + esc(c[L]) + '</b></div>' +
            '<div class="aomed-cc"><span class="aomed-pill">' + T[c.c] + '</span> ' + esc(c['t_' + L]) + '</div>' +
            (nota ? '<div class="aomed-cn">' + esc(nota) + '</div>' : '') +
            '<div class="aomed-cf">' + T.fuente + ': ' + esc(c.f) + ' · <span class="aomed-m aomed-m' + c.m + '">' + T[c.m] + '</span></div></div>';
        });
        h += '</div>';
      }
      h += '</div>';
    });
    h += '</div><div class="aomed-av">' + esc(T.aviso) + '</div>';
    cuerpo.innerHTML = h; idiomaPintado = L;
    Array.prototype.forEach.call(cuerpo.querySelectorAll('.aomed-gb'), function (b) {
      b.onclick = function () { var id = b.getAttribute('data-g'); abiertoGrupo = abiertoGrupo === id ? null : id; pinta(); };
    });
  }

  function crea() {
    if (document.getElementById('ao_med')) return true;
    var ref = document.getElementById('ao_buch_btn') || document.getElementById('ao_buch'); if (!ref || !ref.parentNode) return false;
    var d = document.createElement('div'); d.id = 'ao_med';
    var b = document.createElement('button'); b.type = 'button'; b.id = 'ao_med_btn'; b.onclick = function () { abiertoBarra = !abiertoBarra; pinta(); };
    var c = document.createElement('div'); c.id = 'ao_med_cuerpo'; c.hidden = true;
    d.appendChild(b); d.appendChild(c);
    var buch = document.getElementById('ao_buch');
    // justo después de «Ingrese comorbilidades» (y antes de la barra del algoritmo de Buchwald)
    if (buch && buch.parentNode) buch.parentNode.insertBefore(d, buch.nextSibling); else ref.parentNode.insertBefore(d, ref);
    pinta(); return true;
  }
  function vigila() {
    if (!crea()) return;
    var buch = document.getElementById('ao_buch'), med = document.getElementById('ao_med');
    if (buch && med && buch.nextSibling !== med) buch.parentNode.insertBefore(med, buch.nextSibling);
    var L = en() ? 'en' : 'es'; if (abiertoBarra && idiomaPintado !== L) pinta(); else if (!abiertoBarra) { var bt = document.getElementById('ao_med_btn'); if (bt) bt.textContent = TX[L].barra; }
  }
  var st = document.createElement('style');
  st.textContent = '#ao_med{margin:10px 0 0}' +
    '#ao_med_btn{display:block;width:100%;box-sizing:border-box;padding:11px 14px;border:0;border-radius:10px;background:var(--ac,#0b5cab);color:var(--on-ac,#fff);font:inherit;font-size:1.05rem;font-weight:700;line-height:1.3;text-align:center;cursor:pointer}' +
    '#ao_med_cuerpo{margin-top:8px}.aomed-g{margin:6px 0}' +
    '.aomed-gb{display:block;width:100%;box-sizing:border-box;text-align:left;padding:10px 12px;border:1px solid var(--hair,#c9d3e0);border-radius:10px;background:var(--card,#fff);color:var(--tx,#1b2430);font:inherit;font-weight:700;cursor:pointer}' +
    '.aomed-fl{color:#e00000}' +
    '.aomed-c{margin:6px 0 0 8px;padding:9px 11px;border:1px solid var(--hair,#c9d3e0);border-left:6px solid #888;border-radius:8px;background:var(--card,#fff);color:var(--tx,#1b2430);font-size:.92rem;line-height:1.35}' +
    '.aomed-S{border-left-color:#c62828}.aomed-C{border-left-color:#2e7d32}.aomed-O{border-left-color:#ef6c00}.aomed-I{border-left-color:#1565c0}.aomed-N{border-left-color:#6d6d6d}' +
    '.aomed-pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.75rem;font-weight:800;color:#fff;background:#6d6d6d;letter-spacing:.02em}' +
    '.aomed-S .aomed-pill{background:#c62828}.aomed-C .aomed-pill{background:#2e7d32}.aomed-O .aomed-pill{background:#b85400}.aomed-I .aomed-pill{background:#1565c0}' +
    '.aomed-cn{margin-top:4px}.aomed-cf{margin-top:4px;font-size:.78rem;opacity:.8}.aomed-mPV{font-weight:700;color:#b85400}.aomed-av{margin-top:10px;font-size:.82rem;opacity:.85}';
  document.head.appendChild(st);
  setInterval(vigila, 700); vigila();
})();
