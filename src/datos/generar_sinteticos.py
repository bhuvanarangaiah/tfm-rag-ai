"""Genera registros FICTICIOS con las mismas columnas relevantes que el registro original.

Sirve para probar el código sin datos reales. Las distribuciones son inventadas: no describen la realidad y no
deben usarse para sacar conclusiones sobre la desaparición en Colombia.

Uso:
    python src/datos/generar_sinteticos.py data/processed/sinteticos.csv --n 20000
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from anonimizar import DEPARTAMENTOS, HECHOS, RESPONSABLES
except ImportError:
    from src.datos.anonimizar import DEPARTAMENTOS, HECHOS, RESPONSABLES


def generar(n: int, semilla: int = 42) -> pd.DataFrame:
    r = np.random.default_rng(semilla)
    deps = sorted(DEPARTAMENTOS)
    anio, edad = r.integers(1980, 2020, n), r.integers(0, 90, n)
    df = pd.DataFrame({
        "nombre_completo": [f"FICTICIO{i} PRUEBA{i}" for i in range(n)],
        "documento": [f"99{i:08d}" for i in range(n)],
        "fecha_nacimiento": [f"{a - e}-01-15" for a, e in zip(anio, edad)],
        "sexo": r.choice(["HOMBRE", "Mujer", "masculino", "F", "M", ""], n, p=[.4, .2, .2, .1, .05, .05]),
        "edad": edad.astype(str),
        "fecha_ocur_anio": [f"{a}.0" for a in anio],
        "departamento_ocurrencia_std": r.choice(deps + ["Bogotá, D.C.", "Nariño"], n),
        "municipio_ocurrencia": [f"MUNICIPIO{i % 300}" for i in range(n)],
        "pertenencia_etnica": r.choice(["ETNIA_A", "ETNIA_B", ""], n),
        "descripcion_relato": [f"Relato ficticio; menciona a FICTICIO{i}\nen dos líneas" for i in range(n)],
    })
    hecho = r.choice(len(HECHOS), n, p=[.7, .15, .1, .05])
    resp = r.choice(len(RESPONSABLES), n)
    for j, c in enumerate(HECHOS):
        df[c] = np.where(hecho == j, "1", "0")
    for j, c in enumerate(RESPONSABLES):
        df[c] = np.where(resp == j, "1.0", "")
    return df


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("salida", type=Path)
    p.add_argument("--n", type=int, default=20_000)
    p.add_argument("--semilla", type=int, default=42)
    a = p.parse_args()
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    generar(a.n, a.semilla).to_csv(a.salida, sep=";", index=False, lineterminator="\r\n")
    print(f"{a.n} registros ficticios en {a.salida}")
