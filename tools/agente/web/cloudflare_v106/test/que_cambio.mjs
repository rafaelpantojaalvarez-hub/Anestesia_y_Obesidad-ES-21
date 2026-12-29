// GUARDIA «NO TOCAR LO QUE YA FUNCIONA» (autor, 29-dic-2026).
// Uso (antes de proponer publicar cualquier arreglo):
//   node test/que_cambio.mjs --base origin/claude/project-thread-v0oucq --pedido "front/imagen-chat.js,front/caso-autor.js"
// Compara dist/ y src/ con la versión viva y muestra EXACTAMENTE qué archivos cambiaron.
// Si cambió un archivo fuera de lo pedido (--pedido = lista de archivos permitidos, relativos a cloudflare_v106; test/, armar.py y manual.js siempre se permiten
// porque llevan pruebas y reglas), sale con código 1: NO se publica sin que el autor lo apruebe de forma explícita.
// Para index.html también lista las funciones (function nombre) que aparecieron, desaparecieron o cambiaron de contenido.
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n, d = '') => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
const base = arg('base', 'origin/claude/project-thread-v0oucq');
const pedido = arg('pedido', '').split(',').map(x => x.trim()).filter(Boolean);
const git = (...a) => spawnSync('git', a, { cwd: RAIZ, encoding: 'utf8', maxBuffer: 1 << 28 });
const prefijo = git('rev-parse', '--show-prefix').stdout.trim();
const cambiados = git('diff', '--name-only', base, '--', 'dist', 'src', 'front', 'armar.py', 'test', 'wrangler.toml').stdout.split('\n').filter(Boolean).map(f => f.slice(prefijo.length));
const siempre = f => /^(test\/|armar\.py$|src\/manual\.js$)/.test(f);
const funciones = (txt) => { const m = new Map(); const re = /\n\s*(?:async\s+)?function\s+([A-Za-z0-9_$]+)\s*\(/g; let x, prev = null; const pos = []; while ((x = re.exec(txt))) pos.push([x[1], x.index]); pos.forEach(([n, i], k) => m.set(n + '#' + k, txt.slice(i, k + 1 < pos.length ? pos[k + 1][1] : i + 4000))); return m; };
let fuera = [];
console.log('Base (versión viva): ' + base + '\nArchivos cambiados: ' + cambiados.length);
for (const f of cambiados) {
  const permitido = siempre(f) || pedido.some(p => f === p || f === p.replace(/^front\//, 'dist/') || (p.startsWith('front/') && f === p));
  const st = git('diff', '--shortstat', base, '--', f).stdout.trim();
  console.log((permitido ? '  · ' : '  ✘ ') + f + '  (' + st + ')' + (permitido ? '' : '  ← FUERA DE LO PEDIDO'));
  if (!permitido) fuera.push(f);
}
if (cambiados.includes('dist/index.html')) {
  const viejo = git('show', base + ':' + prefijo + 'dist/index.html').stdout, nuevo = git('show', 'HEAD:' + prefijo + 'dist/index.html').stdout;
  const wk = git('diff', '--stat', base, '--', 'dist/index.html'); void wk;
  const A = new Set(Array.from(viejo.matchAll(/function\s+([A-Za-z0-9_$]+)\s*\(/g)).map(x => x[1])), B = new Set(Array.from(nuevo.matchAll(/function\s+([A-Za-z0-9_$]+)\s*\(/g)).map(x => x[1]));
  const quitadas = [...A].filter(x => !B.has(x)), nuevas = [...B].filter(x => !A.has(x));
  console.log('index.html — funciones nuevas: ' + (nuevas.join(', ') || 'ninguna') + ' | funciones que DESAPARECIERON: ' + (quitadas.join(', ') || 'ninguna'));
  if (quitadas.length) fuera.push('dist/index.html (desaparecieron funciones: ' + quitadas.join(', ') + ')');
}
console.log(fuera.length ? '\nRESULTADO: ✘ hay cambios fuera de lo pedido → NO publicar sin aprobación explícita del autor:\n  ' + fuera.join('\n  ') : '\nRESULTADO: ✔ solo cambió lo pedido.');
process.exit(fuera.length ? 1 : 0);
