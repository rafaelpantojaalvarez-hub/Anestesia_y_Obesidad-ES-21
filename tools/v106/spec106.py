# -*- coding: utf-8 -*-
"""Especificaciones v106 (§17.8.4, ES pdf 283 / EN pdf 284). old con texto None = se vacía la cadena Tj situada en (x, y)."""
ES = []
EN = []
def add(L, *a, **k): L.append((a, k))
ES_Y = (349.7, 335.5, 321.3, 307.1, 292.8, 278.6, 264.4, 250.2)
EN_Y = (630.5, 616.3, 602.1, 587.9, 573.6, 559.4, 545.2, 531.0, 516.8)
add(ES, 283, 'Tj', [(None, 84.0, y) for y in ES_Y],
    'La guía europea de 2024 no recomienda los anticoagulantes orales directos (ACOD) por la evidencia limitada y el riesgo de malabsorción, sobre todo tras el bypass gástrico [28]. La ISTH (2021) ya no limita el rivaroxabán ni el apixabán por IMC o peso, pero no los recomienda en el posoperatorio agudo. La absorción del apixabán se conserva tras la gastrectomía vertical [23] y la del rivaroxabán no cambió de forma significativa tras ella ni tras el bypass [3,28], pero faltan datos de eficacia. Criterio de esta edición [E]: ningún ACOD en las primeras 4 semanas; si se requiere profilaxis prolongada, HBPM esas 4 semanas y después rivaroxabán 10 mg al día o apixabán 2,5 mg cada 12 h (ficha técnica, peso real). Detalle y fuentes: página adicional tras el anexo A1.',
    [(84.0, 427.0, y) for y in ES_Y], size=10.9091, minsize=9.5, justify=True)
add(EN, 284, 'Tj', [(None, 84.0, y) for y in EN_Y],
    'The 2024 European guideline does not recommend direct oral anticoagulants (DOACs) because of limited evidence and the risk of malabsorption, especially after gastric bypass [28]. ISTH (2021) no longer limits rivaroxaban or apixaban by BMI or weight, but does not recommend them in the acute postoperative period. Apixaban absorption is preserved after sleeve gastrectomy [23], and rivaroxaban pharmacokinetics were not significantly altered after sleeve or bypass [3,28], but efficacy data are lacking. Criterion of this edition [E]: no DOAC during the first 4 weeks; if prolonged prophylaxis is needed, give LMWH for those 4 weeks and then rivaroxaban 10 mg daily or apixaban 2.5 mg every 12 h (prescribing information, actual weight). Details and sources: additional page after Annex A1.',
    [(84.0, 435.0, y) for y in EN_Y], size=10.9091, minsize=9.5, justify=True)
