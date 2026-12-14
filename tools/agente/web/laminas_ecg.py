# -*- coding: utf-8 -*-
"""Láminas de referencia SINTÉTICAS de ECG para el analizador de imágenes de la app (few-shot visual).
Trazados generados por ondas gaussianas (dibujo propio, sin imágenes de terceros), en papel de ECG a 25 mm/s y 10 mm/mV.
Salida: ref/ecg_ritmos.png, ref/ecg_bloqueos_av.png, ref/ecg_ramas.png.  Uso: python3 -I laminas_ecg.py [carpeta_salida] [escala]"""
import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys
AQUI = os.path.dirname(os.path.abspath(__file__))
# Opcional: carpeta de salida y escala (p. ej. 'python3 -I laminas_ecg.py ../../anexo_ia/img 2.5' para imprenta)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'ref'); os.makedirs(OUT, exist_ok=True)
ESC = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
FS = 500; MM_S = 25.0; MM_MV = 10.0; PXMM = 4.2
rng = np.random.default_rng(7)

def g(t, c, a, s): return a * np.exp(-0.5 * ((t - c) / s) ** 2)

def qrs(t, t0, kind='n'):
    if kind == 'n':   # estrecho, DII
        return g(t, t0 + .012, -.08, .007) + g(t, t0 + .042, 1.25, .010) + g(t, t0 + .072, -.28, .010) + g(t, t0 + .32, .30, .045)
    if kind == 'w':   # ancho (escape ventricular / TV): QRS ~160 ms, T opuesta
        return g(t, t0 + .06, 1.0, .030) + g(t, t0 + .12, -.35, .025) + g(t, t0 + .36, -.35, .06)
    if kind == 'tv':
        return g(t, t0 + .07, 1.1, .035) + g(t, t0 + .17, -.5, .04)

def tira(dur, p_t=(), q_t=(), q_kind='n', extra=None):
    t = np.arange(0, dur, 1 / FS); y = np.zeros_like(t)
    for p in p_t: y += g(t, p + .05, .15, .022)
    for q in q_t: y += qrs(t, q, q_kind)
    if extra is not None: y += extra(t)
    return t, y + rng.normal(0, .006, t.size)

def papel(ax, w, h):
    for x in np.arange(0, w + .01, 1): ax.axvline(x, color='#f4c7c7' if x % 5 else '#e08a8a', lw=.35 if x % 5 else .8, zorder=0)
    for yv in np.arange(-h / 2, h / 2 + .01, 1): ax.axhline(yv, color='#f4c7c7' if round(yv) % 5 else '#e08a8a', lw=.35 if round(yv) % 5 else .8, zorder=0)
    ax.set_xlim(0, w); ax.set_ylim(-h / 2, h / 2); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

def lamina(nombre, titulo, filas, dur=6.0, h=30):
    w = dur * MM_S; n = len(filas)
    fig = plt.figure(figsize=(w * PXMM / 100, (n * (h + 9) + 22) * PXMM / 100), dpi=100)
    fig.text(.01, 1 - 7 / (n * (h + 9) + 22), titulo, fontsize=11, weight='bold', va='top', color='#1b2a41')
    fig.text(.01, 1 - 14 / (n * (h + 9) + 22), 'REFERENCIA SINTÉTICA · NO ES EL PACIENTE / SYNTHETIC · NOT THE PATIENT · DII 25 mm/s 10 mm/mV', fontsize=7.5, va='top', color='#b3261e')
    H = n * (h + 9) + 22
    for i, (lab, t, y, marcas) in enumerate(filas):
        top = 22 + i * (h + 9)
        fig.text(.01, 1 - (top + 1) / H, lab, fontsize=8.6, va='top', color='#1b2a41', weight='bold')
        ax = fig.add_axes([0, 1 - (top + 7 + h) / H, 1, h / H]); papel(ax, w, h)
        ax.plot(t * MM_S, y * MM_MV - 3, color='#111', lw=1.05)
        for (tm, txt, col) in marcas: ax.text(tm * MM_S + 1.2, 9.5, txt, fontsize=7, color=col, ha='center', weight='bold')
    fig.savefig(os.path.join(OUT, nombre), dpi=100 * ESC); plt.close(fig)

def fil(lab, p_t, q_t, kind='n', extra=None, bloq=(), dur=6.0, mp=True):
    t, y = tira(dur, p_t, q_t, kind, extra)
    m = [(p, 'P', '#1f5fbf') for p in p_t if p < dur - .1 and p not in bloq] if mp else []
    m += [(p, 'P✕', '#b3261e') for p in bloq]
    return (lab, t, y, m)

D = 6.0
# ---------- Lámina 1: ritmos y taquiarritmias ----------
q = np.arange(.3, D, .8); r1 = fil('1  Ritmo sinusal 75 lpm: P antes de cada QRS, PR 160 ms constante / Sinus rhythm', q - .16, q)
q = np.arange(.2, D, .5); r2 = fil('2  Taquicardia sinusal 120 lpm: P sinusal antes de cada QRS / Sinus tachycardia', q - .15, q)
rr = rng.uniform(.42, 1.05, 20); q = .25 + np.concatenate([[0], np.cumsum(rr)]); q = q[q < D - .3]
fwav = lambda t: .045 * np.sin(2 * np.pi * 6.1 * t) + .03 * np.sin(2 * np.pi * 7.7 * t + 1) + .02 * np.sin(2 * np.pi * 4.9 * t + 2)
r3 = fil('3  Fibrilación auricular: RR irregularmente irregulares, sin ondas P (ondas f) / Atrial fibrillation', [], q, extra=fwav)
saw = lambda t: -.34 * (((t * 5.0) % 1.0) * (((t * 5.0) % 1.0) < .8) / .8 + (1 - ((t * 5.0) % 1.0 - .8) / .2) * (((t * 5.0) % 1.0) >= .8)) + .17
q = np.arange(.33, D, .4); r4 = fil('4  Flutter auricular 2:1: ondas F en sierra 300/min, QRS regular 150 lpm / Atrial flutter 2:1', [], q, extra=saw)
q = np.arange(.2, D, 1 / 3.); r5 = fil('5  TSV por reentrada (TRNAV) 180 lpm: QRS estrecho regular, P no visible / Narrow-complex SVT', [], q)
q = np.arange(.25, D, .35); r6 = fil('6  QRS ancho regular 170 lpm: considerar TV / Wide-QRS tachycardia (VT until proven otherwise)', [], q, 'tv')
lamina('ecg_ritmos.png', 'ECG · Ritmos y taquiarritmias supraventriculares / Rhythms and SVT', [r1, r2, r3, r4, r5, r6])
# ---------- Lámina 2: bloqueos AV ----------
q = np.arange(.4, D, .85); b1 = fil('1  BAV de 1.er grado: PR 320 ms constante, todas las P conducen / First-degree AV block', q - .32, q)
P = np.arange(.2, D, .75); PR = [.16, .25, .31, None] * 3; qq = [p + pr for p, pr in zip(P, PR) if pr]; bl = [p for p, pr in zip(P, PR) if not pr]
b2 = fil('2  BAV 2.º grado Mobitz I (Wenckebach): PR se alarga hasta una P bloqueada / Mobitz I', P, qq, bloq=bl)
P = np.arange(.2, D, .75); qq = [p + .18 for i, p in enumerate(P) if i % 4 != 3]; bl = [p for i, p in enumerate(P) if i % 4 == 3]
b3 = fil('3  BAV 2.º grado Mobitz II: PR fijo y P bloqueada súbita / Mobitz II', P, qq, bloq=bl)
P = np.arange(.15, D, .6); qq = [p + .18 for i, p in enumerate(P) if i % 2 == 0]; bl = [p for i, p in enumerate(P) if i % 2 == 1]
b4 = fil('4  BAV 2:1: una P conduce y otra no; mecanismo (I o II) indeterminado / 2:1 AV block', P, qq, bloq=bl)
P = np.arange(.1, D, .7); qq = np.arange(.55, D, 1.6)
b5 = fil('5  BAV 3.er grado (completo): P y QRS disociados, escape ancho 37 lpm / Complete (third-degree) AV block', P, qq, 'w')
lamina('ecg_bloqueos_av.png', 'ECG · Bloqueos auriculoventriculares / AV blocks', [b1, b2, b3, b4, b5])

# ---------- Lámina 3: bloqueos de rama y fasciculares (un latido por derivación) ----------
def lat(comp, tw):
    t = np.arange(0, .62, 1 / FS); y = sum(g(t, .12 + c, a, s) for c, a, s in comp) + g(t, .12 + tw[0], tw[1], .055)
    return t, y
N = {'DI': ([(.01, -.08, .007), (.04, .85, .011), (.07, -.15, .01)], (.30, .25)), 'aVF': ([(.04, .7, .011), (.07, -.2, .01)], (.30, .22)),
     'V1': ([(.02, .25, .01), (.055, -1.0, .014)], (.30, .12)), 'V6': ([(.01, -.1, .007), (.04, 1.3, .011), (.07, -.15, .01)], (.30, .3))}
LB = {'DI': ([(.05, .75, .022), (.105, .85, .02)], (.33, -.28)), 'aVF': ([(.06, .35, .03), (.11, -.15, .02)], (.33, -.05)),
      'V1': ([(.015, .1, .008), (.08, -1.5, .035)], (.34, .35)), 'V6': ([(.05, .95, .022), (.11, 1.0, .022)], (.33, -.32))}
RB = {'DI': ([(.01, -.06, .007), (.04, .8, .011), (.10, -.35, .022)], (.32, .2)), 'aVF': ([(.04, .65, .011), (.10, -.25, .022)], (.32, .2)),
      'V1': ([(.02, .3, .01), (.05, -.45, .011), (.105, .85, .022)], (.34, -.25)), 'V6': ([(.01, -.1, .007), (.04, 1.1, .011), (.10, -.4, .024)], (.32, .28))}
HA = {'DI': ([(.012, -.12, .007), (.045, .9, .012)], (.30, .25)), 'aVF': ([(.015, .22, .008), (.05, -.95, .013)], (.30, .05)),
      'V1': N['V1'][0] and N['V1'], 'V6': ([(.04, 1.0, .011), (.07, -.4, .012)], (.30, .25))}
HP = {'DI': ([(.015, .2, .008), (.05, -.7, .013)], (.30, .1)), 'aVF': ([(.012, -.12, .007), (.045, 1.1, .012)], (.30, .25)),
      'V1': N['V1'], 'V6': N['V6']}
BF = {'DI': ([(.012, -.12, .007), (.045, .85, .012), (.10, -.35, .022)], (.32, .2)), 'aVF': ([(.015, .2, .008), (.05, -.9, .013), (.10, -.2, .02)], (.32, .05)),
      'V1': RB['V1'], 'V6': RB['V6']}
cols = [('Normal', N, 'QRS 90 ms\neje normal'), ('BRIHH / LBBB', LB, 'QRS ≥120 ms; V1 QS/rS\nR ancha con muesca DI-V6\nsin q; ST-T discordante'),
        ('BRDHH / RBBB', RB, "QRS ≥120 ms; rsR' (M) V1\nS ancha DI y V6"), ('HAI / LAFB', HA, 'eje −45° a −90°\nqR DI-aVL; rS DII-DIII-aVF\nQRS <120 ms'),
        ('HPI / LPFB', HP, 'eje +90° a +180°\nrS DI-aVL; qR DIII-aVF\nQRS <120 ms'), ('Bifascicular', BF, 'BRDHH + HAI')]
leads = ['DI', 'aVF', 'V1', 'V6']; cw, chh = 34, 30
W = 18 + cw * len(cols); Hh = 30 + chh * len(leads) + 20
fig = plt.figure(figsize=(W * PXMM / 100, Hh * PXMM / 100), dpi=100)
fig.text(.01, 1 - 6 / Hh, 'ECG · Bloqueos de rama y fasciculares / Bundle-branch and fascicular blocks', fontsize=11, weight='bold', va='top', color='#1b2a41')
fig.text(.01, 1 - 12 / Hh, 'LÁMINA DE REFERENCIA SINTÉTICA · NO ES EL PACIENTE · SYNTHETIC REFERENCE PLATE · NOT THE PATIENT  (25 mm/s, 10 mm/mV)', fontsize=7.5, va='top', color='#b3261e')
for j, (nm, M, crit) in enumerate(cols):
    fig.text((18 + j * cw + cw / 2) / W, 1 - 19 / Hh, nm, fontsize=8.6, ha='center', va='top', weight='bold', color='#1b2a41')
    fig.text((18 + j * cw + cw / 2) / W, 1 - (30 + chh * 4 + 2) / Hh, crit, fontsize=6.6, ha='center', va='top', color='#1b2a41')
    for i, ld in enumerate(leads):
        ax = fig.add_axes([(18 + j * cw) / W, 1 - (30 + (i + 1) * chh) / Hh, cw / W, chh / Hh]); papel(ax, cw, chh)
        comp, tw = M[ld]; t, y = lat(comp, tw); ax.plot(t * MM_S + 1.5, y * MM_MV - 2, color='#111', lw=1.05)
for i, ld in enumerate(leads): fig.text(.01, 1 - (30 + i * chh + chh / 2) / Hh, ld, fontsize=9, weight='bold', va='center', color='#1b2a41')
fig.savefig(os.path.join(OUT, 'ecg_ramas.png'), dpi=100 * ESC); plt.close(fig)
print('ok', sorted(os.listdir(OUT)))
