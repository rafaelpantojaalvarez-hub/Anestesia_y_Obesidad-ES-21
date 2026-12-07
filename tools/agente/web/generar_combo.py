# -*- coding: utf-8 -*-
"""Genera assets_privados/combo_artifact.html: «IA de Anestesia y Obesidad · Chat y Calculadora Médica».
Toma la calculadora de ensayo ya generada (assets_privados/calculadora_ensayo_artifact.html, NO la modifica) y le agrega una barra lateral con el chat.
Uso: python3 -I generar_web.py && python3 -I generar_chat.py && python3 -I generar_combo.py"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..')); import buscador as B
base = open(os.path.join(AQUI, 'assets_privados', 'calculadora_ensayo_artifact.html'), encoding='utf-8').read()
chat = open(os.path.join(AQUI, 'chat.js'), encoding='utf-8').read()
def sust(s, a, b, n=1):
    assert s.count(a) >= 1, 'no encontrado: ' + a[:60]
    return s.replace(a, b)
# --- adaptar chat.js a la barra lateral ---
chat = re.sub(r"try \{ var gl = localStorage.getItem\(KEY\).*?\n", "", chat)
chat = sust(chat, "var IDIOMA = 'es', KEY = 'ia_anestesia_obesidad_idioma';", "var S = { get IDIOMA() { return window.LANG === 'en' ? 'en' : 'es'; } };")
chat = re.sub(r"\bIDIOMA\b", "S.IDIOMA", chat); chat = chat.replace("S.S.IDIOMA", "S.IDIOMA").replace("var S = { get S.IDIOMA()", "var S = { get IDIOMA()")
chat = re.sub(r"document\.querySelectorAll\('\.lang button'\)\.forEach\(function \(b\) \{ b\.onclick.*?\n", "", chat)
chat = sust(chat, "  document.querySelectorAll('.lang button').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-lang') === S.IDIOMA ? 'true' : 'false'); });\n", "")
chat = sust(chat, "  $('aviso').textContent = T('aviso');", "  $('ch_aviso').textContent = T('aviso'); $('ch_tog').textContent = '💬 ' + T('abrir');")
chat = sust(chat, "document.querySelectorAll('[data-t]').forEach(function (e) { e.textContent = T(e.getAttribute('data-t')); });", "document.querySelectorAll('[data-ct]').forEach(function (e) { e.textContent = T(e.getAttribute('data-ct')); });")
chat = sust(chat, "document.querySelectorAll('[data-ph]').forEach(function (e) { e.placeholder = T(e.getAttribute('data-ph')); });", "document.querySelectorAll('[data-cph]').forEach(function (e) { e.placeholder = T(e.getAttribute('data-cph')); });")
for i in ('chat', 'ej', 'q', 'go', 'stop', 'f'): chat = chat.replace("$('%s')" % i, "$('ch_%s')" % i)
chat = sust(chat, "function $(id) { return document.getElementById(id); }", "function $(id) { return document.getElementById(id); }\nvar GI = function (i) { var e = document.getElementById(i); return e ? e.value : ''; };")
# textos propios de la barra lateral
chat = sust(chat, "es: { h1: 'IA de Anestesia y Obesidad · Chat',", "es: { titulo: 'Chat del libro', ocultar: 'Ocultar', abrir: 'Chat',")
chat = sust(chat, "en: { h1: 'AI for Anesthesia and Obesity · Chat',", "en: { titulo: 'Book chat', ocultar: 'Hide', abrir: 'Chat',")
# datos del paciente tomados de la calculadora
chat = sust(chat, "var TOOLS = [", """function paciente() { return { sexo: GI('sexo'), edad: GI('edad'), peso_kg: GI('peso'), talla_cm: GI('talla'), embarazo: !!(document.getElementById('emb') || {}).checked }; }
function conPac(inp) { var p = paciente(); ['sexo', 'peso_kg', 'talla_cm'].forEach(function (k) { if (inp[k] === undefined || inp[k] === null || inp[k] === '') inp[k] = p[k]; }); if (inp.embarazo === undefined) inp.embarazo = p.embarazo; return inp; }
var TOOLS = [
  { name: 'leer_paciente', description: 'Lee los datos del paciente que el operador ya ingresó en la calculadora de esta página (sexo M/F, edad, peso kg, talla cm; vacío si no los ha ingresado). Úsala antes de pedir esos datos al usuario.',
    execute: function () { return paciente(); } },""")
chat = sust(chat, "execute: function (i) { return tool_dosis(i); }", "execute: function (i) { return tool_dosis(conPac(i)); }")
chat = sust(chat, "execute: function (i) { return tool_externo(i); }", "execute: function (i) { return tool_externo(conPac(i)); }")
chat = sust(chat, "(necesita sexo, peso kg y talla cm; pídelos si faltan)", "(necesita sexo, peso kg y talla cm: llama primero a leer_paciente, que trae los datos ya ingresados en la calculadora; si faltan, pídelos)")
chat = sust(chat, "aplicarIdioma();\n", "aplicarIdioma();\nwindow.chatIdioma = aplicarIdioma;\n" + """var KO = 'ia_anestesia_obesidad_chat_abierto';
function abre(v) { document.body.classList.toggle('ch-open', v); try { localStorage.setItem(KO, v ? '1' : '0'); } catch (e) {} }
var ini = window.innerWidth >= 1100; try { var ko = localStorage.getItem(KO); if (ko === '1' || ko === '0') ini = ko === '1'; } catch (e) {}
abre(ini); $('ch_tog').onclick = function () { abre(true); $('ch_q').focus(); }; $('ch_hide').onclick = function () { abre(false); };
""") if False else chat
chat = chat.rstrip() + """
window.chatIdioma = aplicarIdioma;
var KO = 'ia_anestesia_obesidad_chat_abierto';
function abre(v) { document.body.classList.toggle('ch-open', v); try { localStorage.setItem(KO, v ? '1' : '0'); } catch (e) {} }
var ini = window.innerWidth >= 1100; try { var ko = localStorage.getItem(KO); if (ko === '1' || ko === '0') ini = ko === '1'; } catch (e) {}
abre(ini); $('ch_tog').onclick = function () { abre(true); $('ch_q').focus(); }; $('ch_hide').onclick = function () { abre(false); };
"""
chat = chat.replace("noconn: 'Para usar el chat debe iniciar sesión en claude.ai (la consulta usa su propia cuenta) y aceptar el permiso la primera vez.'", "noconn: 'El chat funciona solo al abrir la herramienta desde su enlace de claude.ai (usa su propia cuenta; inicie sesión y acepte el permiso la primera vez). La calculadora sí funciona sin conexión.'").replace("noconn: 'To use the chat you must sign in to claude.ai (the query uses your own account) and accept the permission the first time.'", "noconn: 'The chat only works when you open the tool from its claude.ai link (it uses your own account; sign in and accept the permission the first time). The calculator works offline.'")
# --- corpus ---
corpus = []
for l in ('es', 'en'):
    for ln in open(os.path.join(B.CORPUS, 'corpus_%s.jsonl' % l), encoding='utf-8'):
        c = json.loads(ln)
        if c['tipo'] == 'indice': continue
        h = dict(lang=l, capitulo=c['capitulo'], seccion=c['seccion'], titulo=c['titulo_seccion'], subseccion=c['subseccion'], pdf_pags=json.dumps(c['pdf_pags']), impr=json.dumps(c['pags_impresas']), tipo=c['tipo'])
        corpus.append([c['id'], l, B.cita(h), c['tipo'], c['texto']])
side = open(os.path.join(AQUI, 'combo_side.html'), encoding='utf-8').read()
bloque = '/* ===== Chat lateral ===== */\n(function () {\nvar CORPUS = ' + json.dumps(corpus, ensure_ascii=False, separators=(',', ':')) + ';\n' + chat + '\n})();\n'
# --- integrar en la calculadora ---
NOM = 'IA de Anestesia y Obesidad - Chat y Calculadora Médica'
def integrar(base, titulo_viejo, titulo_nuevo):
    out = sust(base, titulo_viejo, titulo_nuevo)
    out = sust(out, 'Calculadora IA de Anestesia y Obesidad</h1>', NOM + '</h1>')
    out = sust(out, 'construirChips(); if (window.ensIdioma) ensIdioma(); render();', 'construirChips(); if (window.ensIdioma) ensIdioma(); render(); if (window.chatIdioma) chatIdioma();')
    k = out.rindex('aplicarIdioma();\n</script>')
    out = out[:k] + bloque + out[k:]
    j = out.index('<script>')
    return out[:j] + side + '\n' + out[j:]
out = integrar(base, '<title>Calculadora IA Anestesia y Obesidad</title>', '<title>Chat y Calculadora Médica</title>')
open(os.path.join(AQUI, 'assets_privados', 'combo_artifact.html'), 'w', encoding='utf-8').write(out)
print('combo_artifact.html: %d KB' % (len(out) // 1024))
# versión descargable (documento completo, con iconos y metadatos de app para iPhone/Mac)
full = open(os.path.join(AQUI, 'Calculadora_IA_Anestesia_y_Obesidad.html'), encoding='utf-8').read()
full = integrar(full, '<title>Calculadora IA de Anestesia y Obesidad</title>', '<title>Chat y Calculadora Médica</title>')
full = full.replace('content="Calc. Anestesia"', 'content="Chat y Calc. Anestesia"')
open(os.path.join(AQUI, 'assets_privados', 'Chat_y_Calculadora_Medica_IA_Anestesia_y_Obesidad.html'), 'w', encoding='utf-8').write(full)
print('descargable: %d KB' % (len(full) // 1024))
