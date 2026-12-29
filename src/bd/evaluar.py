"""Resume un archivo de respuestas: exactitud con IC del 95 %, comparaciones pareadas y tiempos.

    python src/bd/evaluar.py results/bd_real/respuestas_prueba.jsonl
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

SISTEMAS = ["sql", "json", "vectorial"]


def ic(x, n=5000, semilla=42):
    x = np.asarray(x, float)
    m = np.random.default_rng(semilla).choice(x, (n, len(x))).mean(1)
    return [round(float(v), 3) for v in np.percentile(m, [2.5, 97.5])]


def holm(ps):
    orden, out, previo = np.argsort(ps), [0.0] * len(ps), 0.0
    for i, j in enumerate(orden):
        previo = max(previo, min(1.0, (len(ps) - i) * ps[j]))
        out[j] = previo
    return out


def resumir(filas):
    d = pd.DataFrame(filas)
    t = d.pivot(index="id", columns="sistema", values="correcta")[SISTEMAS]
    if t.isna().any().any():
        raise SystemExit("Faltan respuestas: vuelve a ejecutar sistema.py")
    t = t.astype(bool)
    r = {"preguntas": len(t), "exactitud": {}, "por_tipo": {}, "comparaciones": [], "segundos": {}, "consultas_invalidas": {}}
    tipo = d.drop_duplicates("id").set_index("id")["tipo"].reindex(t.index)
    for s in SISTEMAS:
        r["exactitud"][s] = {"media": round(float(t[s].mean()), 3), "ic95": ic(t[s])}
        seg = d.loc[d.sistema == s, "segundos"]
        r["segundos"][s] = {"p50": round(float(seg.quantile(.5)), 2), "p95": round(float(seg.quantile(.95)), 2)}
        r["consultas_invalidas"][s] = int(d.loc[d.sistema == s, "error"].notna().sum())
    for k, g in t.groupby(tipo):
        r["por_tipo"][k] = {"n": len(g), **{s: int(g[s].sum()) for s in SISTEMAS}}
    pares = list(itertools.combinations(SISTEMAS, 2))
    ps = []
    for a, b in pares:  # McNemar exacto: solo cuentan las preguntas en que difieren
        solo_a, solo_b = int((t[a] & ~t[b]).sum()), int((t[b] & ~t[a]).sum())
        ps.append(binomtest(solo_a, solo_a + solo_b).pvalue if solo_a + solo_b else 1.0)
        r["comparaciones"].append({"par": f"{a} - {b}", "solo_acierta_primero": solo_a, "solo_acierta_segundo": solo_b,
                                   "diferencia": round(float(t[a].mean() - t[b].mean()), 3),
                                   "ic95": ic(t[a].astype(int) - t[b].astype(int))})
    for c, p in zip(r["comparaciones"], holm(ps)):
        c["p_holm"] = round(p, 4)
    return r


if __name__ == "__main__":
    ruta = Path(sys.argv[1])
    r = resumir([json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines()])
    ruta.with_name(ruta.stem.replace("respuestas", "evaluacion") + ".json").write_text(
        json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=2))
