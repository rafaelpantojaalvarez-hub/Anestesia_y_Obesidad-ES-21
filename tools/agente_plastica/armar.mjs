/* Arma la app: valida el archivo de conocimiento, genera su módulo para el servidor y deja la página en dist/.
 * Uso: node armar.mjs   (no necesita dependencias ni internet) */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const NIVELES = ['completo', 'resumen', 'extracto', 'no_verificado'];

/* Devuelve la lista de errores del archivo de conocimiento (vacía si está bien). */
export function validar(kb) {
  const e = [], ids = new Set(), usadas = new Set();
  for (const c of ['version', 'fecha', 'estado', 'fuentes', 'temas', 'pendientes']) if (!kb[c]) e.push('falta «' + c + '»');
  if (e.length) return e;
  for (const [id, f] of Object.entries(kb.fuentes)) {
    if (!f.autores || !f.titulo || !f.anio) e.push(`fuente ${id}: faltan autores, título o año`);
    if (!f.pmid && !f.doi && !f.url) e.push(`fuente ${id}: sin PMID, DOI ni enlace`);
    if (f.pmid && !/^\d{5,9}$/.test(f.pmid)) e.push(`fuente ${id}: PMID no válido`);
    if (f.doi && !/^10\.\d{4,9}\/\S+$/.test(f.doi)) e.push(`fuente ${id}: DOI no válido`);
    if (f.url && !/^https:\/\//.test(f.url)) e.push(`fuente ${id}: enlace no válido`);
  }
  for (const t of kb.temas) for (const d of t.datos) {
    if (!/^[A-Z]{3}-\d{2}$/.test(d.id) || ids.has(d.id)) e.push(`dato ${d.id}: código no válido o repetido`);
    ids.add(d.id);
    if (!d.texto) e.push(`dato ${d.id}: sin texto`);
    if (!NIVELES.includes(d.nivel)) e.push(`dato ${d.id}: nivel no válido`);
    if (!d.fuentes.length && d.nivel !== 'no_verificado') e.push(`dato ${d.id}: sin fuente y sin la marca de por verificar`);
    for (const f of d.fuentes) { usadas.add(f); if (!kb.fuentes[f]) e.push(`dato ${d.id}: la fuente «${f}» no existe`); }
  }
  return e;
}
const refe = f => `${f.autores} ${f.titulo} ${f.revista ? f.revista + '. ' : ''}${f.anio}.`.replace(/\.\s*\./g, '.')
  + (f.pmid ? ` PubMed PMID [${f.pmid}](https://pubmed.ncbi.nlm.nih.gov/${f.pmid}/).` : '') + (f.doi ? ` DOI [${f.doi}](https://doi.org/${f.doi}).` : '') + (f.url ? ` [Documento](${f.url}).` : '') + (f.nota ? ` ${f.nota}` : '');
/* Versión para leer y revisar por los autores. */
export function enMarkdown(kb) {
  const L = ['# Archivo de conocimiento: cirugía plástica', '', `Versión ${kb.version} (${kb.fecha}). Estado: **${kb.estado}**. Autores: ${kb.autores.join(' y ')}.`, '',
    'Este documento se genera desde `conocimiento.json` con `node armar.mjs`. No lo edite: cambie el JSON.', '', '## Niveles de verificación', '', ...Object.values(kb.niveles).map(v => '- ' + v)];
  for (const t of kb.temas) {
    L.push('', '## ' + t.titulo);
    for (const d of t.datos) {
      L.push('', `**${d.id}.** ${d.texto}`, '', `Nivel: ${kb.niveles[d.nivel]}. Fuente: ${d.fuentes.map(f => `${kb.fuentes[f].autores} ${kb.fuentes[f].anio}`).join('; ') || 'ninguna'}.`);
      if (d.limitacion) L.push('', `Limitación: ${d.limitacion}`);
    }
  }
  L.push('', '## Pendiente de verificar', '', ...kb.pendientes.map(p => '- ' + p), '', '## Fuentes', '', ...Object.values(kb.fuentes).sort((a, b) => a.autores.localeCompare(b.autores, 'es')).map(f => '- ' + refe(f)), '');
  return L.join('\n');
}

export function armar({ dist = path.join(AQUI, 'dist'), calculadoras = path.join(AQUI, 'calculadoras') } = {}) {
  const kb = JSON.parse(fs.readFileSync(path.join(AQUI, 'conocimiento', 'conocimiento.json'), 'utf8'));
  const errores = validar(kb);
  if (errores.length) throw new Error('Archivo de conocimiento con errores:\n- ' + errores.join('\n- '));
  const js = JSON.stringify(kb).replace(/\u2028|\u2029/g, ' ');
  fs.writeFileSync(path.join(AQUI, 'src', 'conocimiento.gen.js'), '/* Generado por armar.mjs. No editar. */\nexport const CONOCIMIENTO = ' + js + ';\n');
  fs.writeFileSync(path.join(AQUI, 'conocimiento', 'CONOCIMIENTO.md'), enMarkdown(kb));

  fs.rmSync(dist, { recursive: true, force: true });
  fs.cpSync(path.join(AQUI, 'front'), dist, { recursive: true });
  fs.writeFileSync(path.join(dist, 'conocimiento.js'), 'window.CONOCIMIENTO = ' + js + ';\n');

  /* Módulo de calculadoras: lo mantiene otra carpeta y entra solo si están sus dos archivos. */
  const MOD = ['fuentes.js', 'calc_plastica.js'], hay = MOD.filter(f => fs.existsSync(path.join(calculadoras, f)));
  if (hay.length === 1) throw new Error('Módulo de calculadoras incompleto: solo está ' + hay[0]);
  if (hay.length) { fs.mkdirSync(path.join(dist, 'calculadoras')); for (const f of MOD) fs.copyFileSync(path.join(calculadoras, f), path.join(dist, 'calculadoras', f)); }

  const h = crypto.createHash('sha256');
  for (const f of fs.readdirSync(dist, { recursive: true }).map(String).sort()) { const p = path.join(dist, f); if (fs.statSync(p).isFile()) h.update(f).update(fs.readFileSync(p)); }
  const v = h.digest('hex').slice(0, 10), idx = path.join(dist, 'index.html');
  fs.writeFileSync(idx, fs.readFileSync(idx, 'utf8').replace('<!--CALCULADORAS-->', hay.length ? MOD.map(f => `<script src="/calculadoras/${f}?v=${v}"></script>`).join('\n') : '').replaceAll('__V__', v));
  for (const f of ['sw.js', 'memoria.html']) { const p = path.join(dist, f); fs.writeFileSync(p, fs.readFileSync(p, 'utf8').replaceAll('__V__', v)); }
  return { version: v, datos: kb.temas.reduce((n, t) => n + t.datos.length, 0), fuentes: Object.keys(kb.fuentes).length, calculadoras: hay.length === 2 };
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { const r = armar(); console.log(`Armado en dist/ (${r.version}): ${r.datos} datos, ${r.fuentes} fuentes, calculadoras ${r.calculadoras ? 'incluidas' : 'todavía no incluidas'}.`); }
  catch (e) { console.error('ERROR: ' + e.message); process.exit(1); }
}
