"""Botón «Descargar CSV» del registro de ensayo con la capacidad «downloads» del visor de Claude
(un enlace <a download> no funciona dentro del visor). Requiere declarar la capacidad
`downloads: true` en el artifact ANTES de publicar este código.
Uso: python3 -I patch_descargas.py entrada.html salida.html"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

i = s.index("$('e_csv').addEventListener('click', function () {")
j = s.index("$('e_cp').addEventListener('click'")
viejo = s[i:j]
if viejo.count('a.download') != 1:
    raise SystemExit('no se reconoce el manejador original de e_csv')
nuevo = ("/* Descarga del CSV por la capacidad «downloads» del visor de Claude (un enlace con download no funciona dentro del visor). */\n"
         "var DLS = null; try { if (window.claude && typeof window.claude.use === 'function') window.claude.use('downloads').then(function (d) { DLS = d; }, function () {}); } catch (e) {}\n"
         "$('e_csv').addEventListener('click', function () {\n"
         "  if (!ensLeer().length) return ensMsg(T('e_m4'));\n"
         "  if (!DLS) return ensMsg(T('e_m5'));\n"
         "  DLS.save({ filename: 'ensayo_calculadora_' + new Date().toISOString().slice(0, 10) + '.csv', data: ensCSV() }).then(function (r) {\n"
         "    ensMsg(r && r.status === 'delivered' ? '' : T('e_m9'));\n"
         "  }, function (e) {\n"
         "    var c = e && e.code;\n"
         "    ensMsg(c === 'declined' ? T('e_m10') : c === 'rate_limited' ? T('e_m11') : c === 'host_unavailable' ? T('e_m12') : T('e_m5'));\n"
         "  });\n"
         "});\n")
s = s[:i] + nuevo + s[j:]

a = "e_m8: ['Registro borrado.', 'Log deleted.']"
if s.count(a) != 1:
    raise SystemExit('no se encontró e_m8')
s = s.replace(a, a + ", e_m9: ['CSV descargado.', 'CSV downloaded.'], e_m10: ['Descarga cancelada.', 'Download cancelled.'], "
              "e_m11: ['Ya hay una descarga pendiente; espere un momento y vuelva a intentarlo.', 'A download is already pending; wait a moment and try again.'], "
              "e_m12: ['Esta app no puede guardar archivos: abra la herramienta en un navegador o use «Copiar CSV».', 'This app cannot save files: open the tool in a browser or use \"Copy CSV\".']")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
