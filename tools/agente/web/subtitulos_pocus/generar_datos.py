# Genera front/pocus-subtitulos-datos.js a partir de es_limpio.json (ES revisado) y t1..t4.py (EN/FR).
# Uso: python3 -I generar_datos.py  (ejecutar desde esta carpeta; escribe en ../cloudflare_v106/front/)
import json,os
AQUI=os.path.dirname(os.path.abspath(__file__))
es=json.load(open(os.path.join(AQUI,'es_limpio.json')))
T={}
for f in ['t1','t2','t3','t4']:
    ns={}; exec(open(os.path.join(AQUI,f+'.py'),encoding='utf-8').read(),ns); T.update(ns['T'])
out={}
for vid,cues in es.items():
    e,fr=T[vid]
    assert len(cues)==len(e)==len(fr),vid
    out[vid]={l:[[a,b,(t.replace('E.T..','E.T.') if l=='es' else t).strip()] for (a,b,_),t in zip(cues,tx) if t.strip()] for l,tx in (('es',[c[2] for c in cues]),('en',e),('fr',fr))}
js='/* Subtítulos de los videos POCUS (es/en/fr). Generado por tools/agente/web/subtitulos_pocus/generar_datos.py. Formato: id -> idioma -> [inicio s, fin s, texto]. */\nwindow.__AO_SUBS='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'
open(os.path.join(AQUI,'..','cloudflare_v106','front','pocus-subtitulos-datos.js'),'w',encoding='utf-8').write(js)
print(len(out),'videos',len(js),'bytes')
