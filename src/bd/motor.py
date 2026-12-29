"""Nivel 1: carga, tamaño y latencia de cada motor con consultas equivalentes escritas a mano.

    python src/bd/motor.py data/processed/registros_anonimizados.csv --salida results/bd_real --codificador prueba

SQL y JSON devuelven la respuesta exacta y se comprueba contra pandas. La base vectorial solo devuelve perfiles
parecidos, así que de ella se mide la latencia de búsqueda, no la exactitud.
"""
import argparse
import json
import random
import time
from pathlib import Path

import numpy as np

import codificadores
from almacenes import SQL, JSONDoc, Vectorial
from esquema import a_mongo, a_sql, con_pandas, leer

PREGUNTAS = Path(__file__).resolve().parents[2] / "data" / "preguntas" / "bd_preguntas.json"


def codificador(nombre):
    if nombre == "prueba":
        return codificadores.de_prueba()
    e5 = "e5" in nombre.lower()
    return codificadores.modelo(nombre, "query: " if e5 else "", "passage: " if e5 else "")


def primero(filas):
    return filas[0][0] if filas else 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("datos", type=Path)
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--codificador", default="prueba")
    p.add_argument("--repeticiones", type=int, default=4)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    df = leer(a.datos)
    preguntas = [q for q in json.loads(PREGUNTAS.read_text(encoding="utf-8")) if q["tipo"] != "sin_respuesta"]
    almacenes = {"sql": SQL(a.salida / "registros.sqlite"), "json": JSONDoc(f"tfm_{a.salida.name}"),
                 "vectorial": Vectorial(a.salida / "vectorial", codificador(a.codificador))}
    r = {"filas": len(df), "codificador": a.codificador, "revision": codificadores.REVISIONES.get(a.codificador), "repeticiones": a.repeticiones, "carga_s": {}, "bytes": {},
         "exactas": {}, "latencia_ms": {}}
    for n, s in almacenes.items():
        r["carga_s"][n] = round(s.cargar(df), 2)
        s.abrir()
        r["bytes"][n] = s.bytes()
    r["perfiles"] = almacenes["vectorial"].n_perfiles
    ejecutar = {
        "sql": lambda q: almacenes["sql"].consultar(*a_sql(q["consulta"])),
        "json": lambda q: almacenes["json"].consultar(a_mongo(q["consulta"])),
        "vectorial": lambda q: almacenes["vectorial"].consultar(q["pregunta"]),
    }
    for n in ("sql", "json"):
        r["exactas"][n] = sum(primero(ejecutar[n](q)) == con_pandas(df, q["consulta"]) for q in preguntas)
    r["consultas"] = len(preguntas)
    ejecutar["vectorial"](preguntas[0])  # calentamiento
    tiempos = {n: [] for n in ejecutar}
    orden = [(n, q) for n in ejecutar for q in preguntas] * a.repeticiones
    random.Random(42).shuffle(orden)
    for n, q in orden:
        t = time.perf_counter()
        ejecutar[n](q)
        tiempos[n].append(1000 * (time.perf_counter() - t))
    for n, t in tiempos.items():
        r["latencia_ms"][n] = {"p50": round(float(np.percentile(t, 50)), 2), "p95": round(float(np.percentile(t, 95)), 2)}
    (a.salida / "motor.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
