/* Idioma francés (FR) — fase 1 (autor, 30-dic-2026): botón «Français» junto a Español/English.
   Diseño seguro: el resto del código sigue con LANG 'es'/'en'. Con francés activo LANG = 'en' (inglés como respaldo)
   y este módulo sustituye solo los textos que tienen traducción. Lo que aún no está traducido sale en inglés.
   El chat recibe la orden de responder SIEMPRE en francés (ver armar.py). Traducción: borrador, pendiente de revisión por un anestesiólogo francófono.
   No cambia dosis, cálculos ni otras funciones. */
(function () {
  'use strict';
  var KFR = 'ia_anestesia_obesidad_fr', KL = 'ia_anestesia_obesidad_idioma';

  var I18N_FR = {
    h1: 'IA Anesthésie & Obésité · Calculateur de doses',
    sub: 'D\u2019après le livre <i>Anesthésie et obésité</i> (v98). Saisissez le sexe, l\u2019âge, le poids réel et la taille.',
    h_pac: '1. Données du patient', sexo: 'Sexe', sel: 'Sélectionner…', M: 'Homme', F: 'Femme',
    edad: 'Âge (années)', peso: 'Poids réel (kg)', talla: 'Taille (cm)',
    ph_edad: 'p. ex. 45', ph_peso: 'p. ex. 120', ph_talla: 'p. ex. 165',
    h_pesos: 'Poids calculés automatiquement', th_imc: 'IMC', th_pt: 'Poids réel', th_pi: 'Poids idéal', th_pm: 'Poids maigre', th_pa: 'Poids ajusté (corrigé)',
    pesos_nota: 'Idéal : Devine · maigre : Janmahasatian · ajusté : PI + 0,4 × (PT − PI) (livre v98, tableau 7.2)',
    h_sel: '2. Quels médicaments anesthésiques allez-vous utiliser ?',
    sel_p: 'Le tableau des doses se met à jour dès que vous cochez un médicament. Si celui que vous cherchez n\u2019est ni à l\u2019écran ni dans le livre, saisissez son nom dans <b>Autres médicaments</b> : le calculateur interroge seul sa source externe et fournit le bolus et l\u2019entretien selon les poids du patient.',
    ph_libre: 'Autres médicaments : p. ex. ondansétron, dexmédétomidine, esmolol', al_libre: 'Autres médicaments', b_calc: 'Calculer',
    sum_otros: 'Autres médicaments de bloc opératoire (morphiniques, curares, antagonistes, adjuvants, prophylaxie, antibiotiques, anesthésiques locaux)',
    emb: 'Grossesse (énoxaparine uniquement)',
    c_Inductores: 'Agents d\u2019induction', c_Opioides: 'Morphiniques', 'c_Relajantes neuromusculares': 'Curares', c_Reversión: 'Antagonisation', c_Adyuvantes: 'Adjuvants', c_Profilaxis: 'Prophylaxie', c_Antibióticos: 'Antibiotiques (traitement)', 'c_Anestésicos locales': 'Anesthésiques locaux',
    man_sum: 'Saisie manuelle de la dose (seulement si la requête automatique échoue)',
    man_p: 'Secours : sans connexion à la source externe, vous pouvez saisir la dose provenant d\u2019une autre source ; le calculateur ne fait que multiplier par le poids. <b>La dose est saisie par l\u2019opérateur et cette page ne la vérifie pas.</b>',
    m_nom: 'Médicament', m_lo: 'Dose minimale', m_hi: 'Dose maximale (facultatif)', m_un: 'Unité', m_pe: 'Poids à utiliser', m_fu: 'Source de la dose (obligatoire)',
    w_PT: 'Réel', w_PI: 'Idéal', w_PM: 'Maigre', w_PA: 'Ajusté (corrigé)',
    ph_onom: 'p. ex. ondansétron', ph_ofu: 'p. ex. RCP, recommandation X 2024',
    m_add: 'Ajouter au tableau', m_q: 'Préparer une requête pour une autre IA', m_cp: 'Copiez cette requête (elle ne contient aucune donnée d\u2019identité) et collez-la dans l\u2019outil que vous utilisez :', m_copy: 'Copier',
    m_nota: 'Ces outils peuvent demander une vérification en tant que professionnel de santé. Leurs réponses ne proviennent pas du livre : confirmez la dose avec le RCP avant de la saisir.',
    m_e1: 'Saisissez le nom du médicament.', m_e2: 'Saisissez une dose minimale supérieure à 0.', m_e3: 'La dose maximale ne peut pas être inférieure à la dose minimale.', m_e4: 'Indiquez la source de la dose (RCP, recommandation, etc.) : sans source, elle n\u2019est pas ajoutée.',
    h_cuadro: '3. Tableau des doses', th_f: 'Médicament', th_b: 'Dose bolus / de charge', th_m: 'Dose d\u2019entretien', th_o: 'Remarques et source', b_print: 'Imprimer / enregistrer en PDF',
    pie: 'Doses indicatives transcrites du livre Anesthésie et obésité. Cette IA médicale dispose de connecteurs vers des plateformes telles que PUBMED, COCHRANE, CLINICALTRIALS et JAMA, pour répondre aux questions absentes des fichiers du livre ou de la mémoire de l\u2019IA. Les réponses de ces sources externes ne sont pas validées par les auteurs du livre ; les décisions cliniques finales relèvent donc du spécialiste qui utilise cet outil. Et l\u2019IA ne remplacera jamais le jugement clinique du médecin.',
    x_etq: 'SOURCE EXTERNE · ABSENTE DU LIVRE · NON VALIDÉE', x_load: 'Interrogation de la source externe…', x_retry: 'Réessayer', x_del: 'Retirer',
    x_norec: 'Aucune dose établie en anesthésie n\u2019a été trouvée pour ce médicament (ou le nom n\u2019a pas été reconnu). Aucune dose n\u2019est inventée. Vérifiez l\u2019orthographe ou consultez le RCP.',
    x_src: 'Source externe (IA), non vérifiée : ', x_nocite: 'sans citation', x_max: 'Maximum : ',
    x_msg: 'Interrogation de la source externe… cela peut prendre jusqu\u2019à une minute.', x_first: 'Saisissez d\u2019abord un sexe, un poids et une taille valides.',
    x_noconn: 'Impossible d\u2019interroger la source externe d\u2019IA (vérifiez votre connexion internet et réessayez). Sinon, utilisez la saisie manuelle ci-dessous.',
    x_nores: 'La source externe n\u2019a pas répondu pour ce médicament.',
    x_e_ng: 'Le service d\u2019IA n\u2019est pas disponible pour le moment (configuration du serveur). Réessayez plus tard.',
    x_e_rl: 'Trop de requêtes consécutives ou limite d\u2019utilisation atteinte. Patientez un instant puis réessayez.',
    x_e_se: 'La connexion a expiré : rechargez la page.',
    x_e_js: 'La source externe n\u2019a pas renvoyé de réponse exploitable. Réessayez ou utilisez la saisie manuelle.',
    x_e_ot: 'Impossible d\u2019interroger la source externe. Réessayez ou utilisez la saisie manuelle.',
    x_nocalc: 'Non calculable (données incomplètes de la source)', x_pesond: ' (non précisé)',
    b_fijo: 'dose fixe', b_noap: ' (ne s\u2019applique pas à ce poids)', b_sinkg: 'pas de calcul selon le poids (le livre ne donne pas de mg/kg)',
    b_tope: 'le résultat dépasse le maximum indiqué par le livre', b_pers: 'selon l\u2019IMC / le poids', b_pr: '(poids réel)',
    man_lbl: 'saisie par l\u2019opérateur', man_src: 'Source indiquée par l\u2019opérateur : ', man_nv: 'Non vérifiée par cette page.', man_nolib: 'ABSENT DU LIVRE',
    pac: 'Patient', v_M: 'homme', v_F: 'femme', edad_err: 'L\u2019âge doit être compris entre 18 et 110 ans (le calculateur est réservé aux adultes).',
    q_ctx: 'Patient adulte obèse'
  };
  /* Interfaz del chat (diccionario UI del chat; se aplica con un Proxy sobre UI.en desde armar.py) */
  var UI_FR = {
    titulo: 'Chat du livre', ocultar: 'Masquer', abrir: 'Chat',
    sub: 'Posez vos questions sur le livre (v98, avec l\u2019Annexe IA). Chaque réponse cite le chapitre et la page ; ce qui n\u2019est pas dans le livre est cherché dans PubMed et signalé à part.',
    ph: 'Écrivez votre question…', enviar: 'Envoyer', parar: 'Arrêter', pensando: 'Recherche dans le livre…', consultando: 'Consultation du livre…',
    pie: 'Outil d\u2019IA d\u2019aide, complémentaire du livre (v98). Il ne remplace pas le jugement clinique : toute réponse doit être supervisée par un médecin spécialiste, qui prend les décisions finales et en assume la responsabilité. Les doses du livre sont calculées par un code déterministe (jamais par le modèle) ; ce qui n\u2019est pas dans le livre est signalé à part et n\u2019est pas vérifié par les auteurs. Ne saisissez aucune donnée identifiant le patient.',
    aviso: 'Aide à la décision clinique ; toujours sous la vérification de l\u2019opérateur. Les réponses viennent d\u2019abord du livre « Anesthésie et obésité » (v98, avec l\u2019Annexe IA) ; ce qui n\u2019y figure pas est traité avec Claude/PubMed dans un bloc distinct, non vérifié par les auteurs.',
    noconn: 'Impossible de se connecter au service d\u2019IA. Vérifiez votre connexion internet et rechargez la page. Le calculateur fonctionne hors ligne.',
    err: 'La requête n\u2019a pas pu aboutir (', fuentes: 'Sources du livre consultées',
    ejemplos: ['Comment calculer la dose de propofol pour l\u2019induction chez un patient obèse ?', 'Que dit le livre sur le jeûne préopératoire avec les agonistes du GLP-1 ?', 'Dose d\u2019ondansétron pour une femme de 140 kg et 170 cm', 'Quand la prophylaxie par énoxaparine est-elle indiquée ?']
  };
  window.__UI_FR = UI_FR; window.__I18N_FR = I18N_FR;

  function fr() { return window.__FR === true; }
  function guarda(on) { try { if (on) localStorage.setItem(KFR, '1'); else localStorage.removeItem(KFR); } catch (e) {} }

  /* T de la calculadora: con francés, usa la traducción si existe; si no, el inglés de siempre */
  var T0 = window.T;
  if (typeof T0 === 'function') window.T = function (k) { if (fr() && Object.prototype.hasOwnProperty.call(I18N_FR, k)) return I18N_FR[k]; return T0.apply(this, arguments); };


  /* ---- Traductor de frases (ventanas, mensajes y avisos): inglés -> francés, solo con francés activo ---- */
  var PH = window.__FR_PHR || [], EXA = window.__FR_EXACT || {}, MAPA = {}, RX = null;
  (function () {
    PH.forEach(function (p) { MAPA[p[0]] = p[1]; });
    var claves = Object.keys(MAPA).filter(function (k) { return k.length > 1; }).sort(function (a, b) { return b.length - a.length; });
    if (claves.length) RX = new RegExp(claves.map(function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|'), 'g');
  })();
  function trTxt(t) {
    if (!RX || !t || t.length > 6000) return t;
    var e = t.trim(); if (EXA[e] !== undefined) return t.replace(e, EXA[e]); if (MAPA[e] !== undefined) return t.replace(e, MAPA[e]);
    var d1 = function (x) { return String(x).replace('.', ','); }, m;
    if ((m = /^(Male|Female) · (\d+) y · ([\d.]+) kg · (\d+) cm · BMI ([\d.]+)$/.exec(e))) return t.replace(e, (m[1] === 'Male' ? 'Homme' : 'Femme') + ' · ' + m[2] + ' a · ' + d1(m[3]) + ' kg · ' + m[4] + ' cm · IMC ' + d1(m[5]));
    if ((m = /^IBW ([\d.]+) · LBW ([\d.]+) · AdjBW ([\d.]+) kg$/.exec(e))) return t.replace(e, 'PI ' + d1(m[1]) + ' · PM ' + d1(m[2]) + ' · PA ' + d1(m[3]) + ' kg');
    if ((m = /^Patient: (male|female), (\d+) cm$/.exec(e))) return t.replace(e, 'Patient : ' + (m[1] === 'male' ? 'homme' : 'femme') + ', ' + m[2] + ' cm');
    if ((m = /^→ (.+)$/.exec(e)) && (EXA[m[1]] !== undefined || MAPA[m[1]] !== undefined)) return t.replace(e, '→ ' + (EXA[m[1]] !== undefined ? EXA[m[1]] : MAPA[m[1]]));
    if ((m = /^(.+): ([\d.]+(–[\d.]+)? ?(mg|µg|g|mL))$/.exec(e))) {
      var nom = m[1].split(': ').map(function (x) { return EXA[x] !== undefined ? EXA[x] : (MAPA[x] !== undefined ? MAPA[x] : x); }).join(' : ');
      return t.replace(e, nom + ' : ' + m[2].replace(/(\d)\.(\d)/g, '$1,$2'));
    }
    var r = t.replace(RX, function (m) { return MAPA[m]; });
    if (r !== t && (/ × (maigre|idéal|ajusté|réel) [\d.]+ kg/.test(r) || /^\s*[^:]{2,60} : [\d.]+(–[\d.]+)? (mg|µg|g|mL|U|UI)\b/.test(r))) r = r.replace(/(\d)\.(\d)/g, '$1,$2');
    return r;
  }
  var NODOS = typeof WeakMap === 'function' ? new WeakMap() : null, ATR = ['title', 'placeholder', 'aria-label', 'alt'];
  function nodo(n) {
    if (n.nodeType === 3) {
      var p = n.parentNode; if (p && /^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName)) return;
      var v = n.nodeValue; if (NODOS && NODOS.get(n) === v) return;
      var r = trTxt(v); if (r !== v) { n.nodeValue = r; } if (NODOS) NODOS.set(n, n.nodeValue);
    } else if (n.nodeType === 1) {
      if (/^(SCRIPT|STYLE)$/.test(n.nodeName)) return;
      ATR.forEach(function (a) { var v = n.getAttribute && n.getAttribute(a); if (v) { var r = trTxt(v); if (r !== v) n.setAttribute(a, r); } });
      for (var c = n.firstChild; c; c = c.nextSibling) nodo(c);
    }
  }
  var cola = [], prog = false;
  function lote() { prog = false; var l = cola; cola = []; l.forEach(function (n) { try { if (document.contains(n) || n.nodeType === 3) nodo(n); } catch (e) {} }); }
  function agenda(n) { cola.push(n); if (!prog) { prog = true; (window.requestAnimationFrame || setTimeout)(lote); } }
  var OBS = null;
  function observa(on) {
    if (on && !OBS && window.MutationObserver) {
      OBS = new MutationObserver(function (ms) {
        if (!fr()) return;
        ms.forEach(function (m) {
          if (m.type === 'childList') Array.prototype.forEach.call(m.addedNodes, agenda);
          else if (m.type === 'characterData') agenda(m.target);
          else if (m.type === 'attributes') agenda(m.target);
        });
      });
      OBS.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATR });
    }
  }
  function traduceTodo() { if (fr()) { observa(true); nodo(document.body); } }

  function pinta() {
    var q = function (s, f) { Array.prototype.forEach.call(document.querySelectorAll(s), f); };
    if (fr()) {
      document.body.setAttribute('lang', 'fr'); document.body.setAttribute('data-idioma', 'fr');
      q('[data-t]', function (el) { var k = el.getAttribute('data-t'); if (I18N_FR[k] !== undefined) el.innerHTML = I18N_FR[k]; });
      q('[data-ph]', function (el) { var k = el.getAttribute('data-ph'); if (I18N_FR[k] !== undefined) el.placeholder = I18N_FR[k]; });
      q('[data-al]', function (el) { var k = el.getAttribute('data-al'); if (I18N_FR[k] !== undefined) el.setAttribute('aria-label', I18N_FR[k]); });
    } else { document.body.removeAttribute('lang'); document.body.removeAttribute('data-idioma'); }
    if (fr()) traduceTodo();
    q('[data-lang]', function (b) { var l = b.getAttribute('data-lang'); b.setAttribute('aria-pressed', (fr() ? l === 'fr' : l === (window.LANG === 'en' ? 'en' : 'es')) ? 'true' : 'false'); });
  }

  /* envolver aplicarIdioma y chatIdioma para repintar después */
  var A0 = window.aplicarIdioma;
  if (typeof A0 === 'function') window.aplicarIdioma = function () { var r = A0.apply(this, arguments); try { pinta(); } catch (e) {} return r; };
  var C0 = window.chatIdioma;
  if (typeof C0 === 'function') window.chatIdioma = function () { var r = C0.apply(this, arguments); try { pinta(); } catch (e) {} return r; };

  /* botón «Français» */
  var grupo = document.querySelector('.lang');
  var ben = document.querySelector('[data-lang="en"]');
  if (grupo && ben) {
    var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-lang', 'fr'); b.setAttribute('aria-pressed', 'false'); b.textContent = 'Français';
    ben.parentNode.insertBefore(b, ben.nextSibling);
    b.addEventListener('click', function () {
      window.__FR = true; guarda(true); window.LANG = 'en';
      try { localStorage.setItem(KL, 'en'); } catch (e) {}
      window.aplicarIdioma();
    });
    /* al pulsar Español/English se apaga el francés ANTES de que actúe el manejador original */
    document.addEventListener('click', function (e) {
      var t = e.target && e.target.closest ? e.target.closest('[data-lang]') : null;
      if (t && t !== b && fr()) { window.__FR = false; guarda(false); }
    }, true);
    var ini = false; try { ini = localStorage.getItem(KFR) === '1' && localStorage.getItem(KL) === 'en'; } catch (e) {}
    if (ini) { window.__FR = true; window.LANG = 'en'; try { window.aplicarIdioma(); } catch (e) {} }
  }
})();
