"""Calculadora opcional (autor, 15-dic-2026): chat, POCUS y analizador funcionan sin datos del paciente.
Uso: python3 -I patch_calculadora_opcional.py vivo.html index.html
- Aviso discreto (no bloqueante) bajo el subtítulo de la página de inicio.
- Título 1 «Datos del paciente» pasa a «(opcional)».
- Contexto del chat sin datos: responde en general y aclara que sin sexo/peso/talla no calcula dosis.
- Barra «Paciente de la calculadora» vacía: texto opcional.
Las dosis siguen saliendo SOLO de calcular_dosis / calcular_externo."""
import sys
src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf8').read()

def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (a[:60], h.count(a))
    h = h.replace(a, b)

# 1) título
rep("h_pac: ['1. Datos del paciente', '1. Patient data']", "h_pac: ['1. Datos del paciente (opcional)', '1. Patient data (optional)']")

# 2) aviso discreto de inicio
rep('<div class="sub" data-t="sub"></div>',
    '<div class="sub" data-t="sub"></div>\n<div id="ia_sug" class="noprint" style="margin:0 0 8px;padding:6px 10px;border:1px dashed var(--ac);border-radius:10px;font-size:.8em;line-height:1.35;opacity:.9"></div>')

# 3) texto de la barra vacía y del aviso (se pinta junto con pintaPac)
rep("function pintaPac() {\n  var b = $('ch_pac'); if (!b) return; var o = calcEstado(), en = S.IDIOMA === 'en';",
    "function pintaSug() {\n  var s = $('ia_sug'); if (!s) return; var o = calcEstado(), en = S.IDIOMA === 'en';\n"
    "  s.style.display = o.completo ? 'none' : '';\n"
    "  s.innerHTML = '💡 ' + (en ? 'Optional: you can add the patient\\'s demographic and anthropometric data (sex, age, weight, height) below to get weight-based doses; the chat, POCUS videos and image analyzer work without them and use them if present.' : 'Opcional: puede agregar abajo los datos demográficos y antropométricos del paciente (sexo, edad, peso, talla) para calcular dosis por peso; el chat, los videos POCUS y el analizador de imágenes funcionan sin ellos y los usan si están.');\n}\n"
    "function pintaPac() {\n  try { pintaSug(); } catch (e) {}\n  var b = $('ch_pac'); if (!b) return; var o = calcEstado(), en = S.IDIOMA === 'en';")
rep("'No patient data in the calculator yet: enter sex, weight and height, or type them here and the chat will load them.' : 'Aún no hay datos del paciente en la calculadora: ingrese sexo, peso y talla, o escríbalos aquí y el chat los cargará.'",
    "'Optional: no patient data in the calculator. You can ask anything without it; for doses enter sex, weight and height (or type them here).' : 'Opcional: sin datos del paciente en la calculadora. Puede consultar sin ellos; para dosis ingrese sexo, peso y talla (o escríbalos aquí).'")

# 4) contexto del chat sin datos
rep("' Si la pregunta necesita dosis o pesos, pide esos datos o, si el usuario los escribe en el chat, cárgalos con cargar_paciente_en_calculadora.';",
    "' Los datos del paciente son OPCIONALES: responde la consulta normalmente y en general (con el libro), sin exigir datos ni mostrar error. Solo si la pregunta pide una dosis por peso o un peso calculado, aclara en una línea que sin sexo, peso y talla no se calculan dosis (no inventes cifras) e invita, sin insistir, a ingresarlos en la calculadora o a escribirlos en el chat (entonces cárgalos con cargar_paciente_en_calculadora). Si el usuario pide imágenes o videos POCUS, atiéndelo igual.';")

# 5) regla 3 del prompt
rep("cárgalos con cargar_paciente_en_calculadora; si no, pídelos).",
    "cárgalos con cargar_paciente_en_calculadora; si no hay datos, NO bloquees la consulta: responde en general y di en una línea que sin peso y talla no se calculan dosis).")

# 6) pintaSug al arrancar y al cambiar idioma/entradas ya van por pintaPac
open(dst, 'w', encoding='utf8').write(h)
print('ok')
