"""Esquema común, especificación de consultas y su traducción a pandas, SQL y MongoDB."""
from __future__ import annotations

import pandas as pd

SIN_DATO = "SIN_DATO"
CATEGORIAS = ["sexo", "rango_edad", "periodo", "departamento"]
MARCAS = {
    # Significado supuesto a partir del nombre de la columna: confirmar con el diccionario de datos.
    "th_df": "desaparición forzada", "th_se": "secuestro", "th_ru": "reclutamiento", "th_otro": "otro hecho",
    "pres_resp_paramilitares": "paramilitares", "pres_resp_grupos_posdesmov": "grupos posdesmovilización",
    "pres_resp_agentes_estatales": "agentes estatales", "pres_resp_guerr_farc": "FARC", "pres_resp_guerr_eln": "ELN",
    "pres_resp_guerr_otra": "otra guerrilla", "pres_resp_otro": "otro responsable",
}
COLUMNAS = CATEGORIAS + list(MARCAS)

# Una consulta es un diccionario:
#   filtro:    {columna: [valores admitidos]}
#   alguno_de: [marcas]  -> al menos una vale 1
#   op:        "contar" | "mayor" | "menor"      por: columna (para mayor/menor)


def leer(ruta) -> pd.DataFrame:
    return pd.read_csv(ruta, dtype={c: "int8" for c in MARCAS} | {c: str for c in CATEGORIAS},
                       usecols=["id_registro", *COLUMNAS], keep_default_na=False)


def _grupos(df, q):
    m = pd.Series(True, index=df.index)
    for c, v in q.get("filtro", {}).items():
        m &= df[c].isin(v)
    if q.get("alguno_de"):
        m &= df[q["alguno_de"]].eq(1).any(axis=1)
    return df[m]


def con_pandas(df: pd.DataFrame, q: dict):
    d = _grupos(df, q)
    if q["op"] == "contar":
        return int(len(d))
    n = d.loc[d[q["por"]] != SIN_DATO, q["por"]].value_counts()
    objetivo = n.max() if q["op"] == "mayor" else n.min()
    ganadores = n[n == objetivo].index.tolist()
    if len(ganadores) != 1:
        raise ValueError(f"Empate en {q}")
    return ganadores[0]


def a_sql(q: dict):
    cond, par = [], []
    for c, v in q.get("filtro", {}).items():
        cond.append(f"{c} IN ({','.join('?' * len(v))})")
        par += v
    if q.get("alguno_de"):
        cond.append("(" + " OR ".join(f"{c} = 1" for c in q["alguno_de"]) + ")")
    if q["op"] != "contar":
        cond.append(f"{q['por']} <> '{SIN_DATO}'")
    where = f" WHERE {' AND '.join(cond)}" if cond else ""
    if q["op"] == "contar":
        return f"SELECT COUNT(*) FROM registros{where}", par
    orden = "DESC" if q["op"] == "mayor" else "ASC"
    return f"SELECT {q['por']}, COUNT(*) n FROM registros{where} GROUP BY {q['por']} ORDER BY n {orden} LIMIT 1", par


def a_mongo(q: dict) -> list:
    m = {c: {"$in": v} for c, v in q.get("filtro", {}).items()}
    if q.get("alguno_de"):
        m["$or"] = [{c: 1} for c in q["alguno_de"]]
    if q["op"] == "contar":
        return [{"$match": m}, {"$count": "n"}]
    m = {"$and": [m, {q["por"]: {"$ne": SIN_DATO}}]} if m else {q["por"]: {"$ne": SIN_DATO}}
    return [{"$match": m}, {"$group": {"_id": f"${q['por']}", "n": {"$sum": 1}}},
            {"$sort": {"n": -1 if q["op"] == "mayor" else 1}}, {"$limit": 1}]


def perfiles(df: pd.DataFrame) -> pd.DataFrame:
    p = df.groupby(COLUMNAS, observed=True).size().reset_index(name="registros")
    p["texto"] = [describir(f) for f in p.to_dict("records")]
    return p


def describir(f: dict) -> str:
    v = lambda c: "sin dato" if f[c] == SIN_DATO else str(f[c]).replace("_", " ").title() if c == "departamento" else f[c]
    hechos = [t for c, t in MARCAS.items() if c.startswith("th_") and f[c]]
    resp = [t for c, t in MARCAS.items() if c.startswith("pres_") and f[c]]
    return (f"Departamento: {v('departamento')}. Periodo: {v('periodo')}. Sexo: {v('sexo').lower()}. "
            f"Edad: {v('rango_edad')}. Hecho: {', '.join(hechos) or 'no consta'}. "
            f"Presunto responsable: {', '.join(resp) or 'no consta'}.")
