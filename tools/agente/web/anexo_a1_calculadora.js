/* v79: fármacos del Anexo IA (vademécum A1) = LIBRO v79, no fuente externa */
var AX_SIN = [['adrenalina','epinefrina','epinephrine','adrenaline'],['noradrenalina','norepinefrina','norepinephrine','noradrenaline'],['dipirona','metamizol','dipyrone','metamizole'],['paracetamol','acetaminofen','acetaminophen'],['emulsion lipidica','intralipid','lipid emulsion','lipidos','lipids'],['acido tranexamico','tranexamic acid','tranexamico','tranexamic'],['sulfato de magnesio','magnesio','magnesium sulfate','magnesium'],['dexketoprofeno','dexketoprofen'],['efedrina','ephedrine'],['etilefrina','etilefrine'],['glucagon'],['metoclopramida','metoclopramide'],['nitroglicerina','nitroglycerin','nitroglycerine','ntg'],['omeprazol','omeprazole'],['ondansetron'],['dantroleno','dantrolene'],['naloxona','naloxone'],['flumazenil','flumazenilo'],['atropina','atropine'],['fenilefrina','phenylephrine'],['nicardipino','nicardipine'],['clevidipino','clevidipine'],['hidralazina','hydralazine'],['amiodarona','amiodarone'],['adenosina','adenosine'],['vancomicina','vancomycin'],['clindamicina','clindamycin'],['gentamicina','gentamicin'],['metronidazol','metronidazole'],['complejo protrombinico','prothrombin complex','ccp','pcc'],['vitamina k','vitamin k','fitomenadiona','phytonadione'],['protamina','protamine'],['dexametasona','dexamethasone'],['amisulprida','amisulpride'],['palonosetron'],['droperidol'],['haloperidol'],['aprepitant','aprepitante'],['labetalol'],['tramadol'],['nefopam'],['esmolol'],['idarucizumab'],['sugammadex'],['dantrolene']];
function axW(s) { return ' ' + norm(String(s)).replace(/[^a-z0-9µ]+/g, ' ').trim() + ' '; }
function buscaAnexo(q) {
  var A = window.ANEXO_A1; if (!A) return null;
  var k = axW(q).trim(); if (k.length < 3) return null;
  var terms = [k];
  AX_SIN.forEach(function (g) { if (g.some(function (t) { return t === k || (k.length >= 5 && t.indexOf(k) === 0) || (t.length >= 5 && (' ' + k + ' ').indexOf(' ' + t + ' ') >= 0); })) terms = terms.concat(g); });
  function hit(r) { var w = axW(r.nombre); return terms.some(function (t) { return w.indexOf(' ' + t + ' ') >= 0 || (t.length >= 5 && w.indexOf(' ' + t) >= 0); }); }
  var r = { es: A.es.filter(hit), en: A.en.filter(hit) };
  return (r.es.length || r.en.length) ? r : null;
}
function filaAnexo(e, k) {
  var en = LANG === 'en', rs = (en ? e.data.en : e.data.es); if (!rs.length) rs = en ? e.data.es : e.data.en;
  var acc = ' <a href="#" onclick="quitarExt(' + k + ');return false">' + T('x_del') + '</a>';
  var nota = en ? 'Doses as printed in the AI Annex of the book; they are not calculated by weight automatically until their double review. Marks: [L] book, [V] verified, [PV] pending verification, [E] expert experience.' : 'Dosis tal como figuran en el Anexo IA del libro; no se calculan por peso automáticamente hasta su doble revisión. Marcas: [L] libro, [V] verificada, [PV] por verificar, [E] experiencia.';
  return rs.map(function (r, i) {
    var lbl = '<small><b>' + (en ? 'BOOK v79 · AI ANNEX · table ' : 'LIBRO v79 · ANEXO IA · tabla ') + esc(r.tabla) + (en ? ', p. ' : ', pág. ') + esc(String(r.pag)) + '</b></small><br>';
    var campos = r.campos.map(function (c) { return esc(c[0]) + ': ' + esc(c[1]); }).join('<br>');
    return '<tr>' + td('<b>' + esc(r.nombre) + '</b>', 'n') + '<td class="c" colspan="2"><div class="it">' + esc(r.dosis) + '</div></td>' + td(lbl + '<small>' + campos + '</small>' + (i === rs.length - 1 ? '<br><small>' + esc(nota) + '</small><br><small>' + acc + '</small>' : '')) + '</tr>';
  });
}
