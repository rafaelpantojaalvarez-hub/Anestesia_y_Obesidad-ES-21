import json,re
d=json.load(open('/tmp/sub/out/cues_app.json'))
REP=[("zona anatomía","sonoanatomía"),("totalmente anécdota","totalmente anecoico"),("válvula órtica","válvula aórtica"),("el BTI","el VTI"),
("cortofrénicos","costofrénicos"),("costos frenos","costofrénicos"),("tricúrquida","tricúspide"),("anicoicas","anecoicas"),("anicoica","anecoica"),
("isoicoicas","isoecoicas"),("cámara elástica","cámara gástrica"),("neumotora","neumotórax"),("FAS positivo","FAST positivo"),
("telentasia","atelectasia"),("incursión diafragmática","excursión diafragmática"),("imagen del ITI","imagen del E.T."),("boca del ET","boca del E.T."),
("imagen del híbrido","imagen del E.T."),("cretas guiñacas","crestas ilíacas"),("E3","L3"),("E4","L4"),("apopsia espinosa","apófisis espinosa"),
("sonda COMPLEX","sonda convex"),("neumotórax estelado","neumotórax"),("lo cual tampoco nos descarta","lo cual también nos descarta"),
("lo cual no descarta de que tenga","lo cual nos descarta que tenga"),("anacolección","una colección"),("epíglotis","epiglotis"),("traductor","transductor"),("tracheales","traqueales"),("Tanto del lado","tanto del lado"),("neumotórax o epiglotis","neumotórax o derrame"),("monitoras izquierdo",""),("suprapática","suprahepática"),("excepción transversa","sección transversa"),("fórmula de perlas","fórmula de Perlas"),("aurícula que vemos la válvula mitral","aurícula, vemos la válvula mitral")]
DROP={"v_antro_vacio_1","v_bloqueo_paragastrico","v_cardio_falla_2","v_cardio_falla_4","v_vexus_doppler_normal","v_vexus_renal_der","v_pulm_excursion_costofrenica"}
DROPCUE={"v_fast_hepato_espleno_supra":{74},"v_pulm_neumotorax_politrauma":{12,13},"v_pulm_derrame_izq":{10}}
out={};cambios=[]
for vid,cues in d.items():
    if not cues or vid in DROP: continue
    o=[]
    for i,(a,b,t) in enumerate(cues):
        if i in DROPCUE.get(vid,()): cambios.append((vid,i,t,'(eliminado: comentario no didáctico o ilegible)')); continue
        n=t
        for x,y in REP: n=n.replace(x,y)
        n=re.sub(r'\s+',' ',n).strip()
        if n and n!=t: cambios.append((vid,i,t,n))
        if n: o.append([a,b,n])
    out[vid]=o
json.dump(out,open('/tmp/sub/b/es_limpio.json','w'),ensure_ascii=False,indent=0)
json.dump(cambios,open('/tmp/sub/b/cambios.json','w'),ensure_ascii=False,indent=0)
print(len(out),sum(len(v) for v in out.values()),len(cambios))
