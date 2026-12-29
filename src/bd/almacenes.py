"""Los tres almacenes: SQL (SQLite), JSON (MongoDB) y vectorial (FAISS)."""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

import faiss
import numpy as np
import pymongo

from esquema import CATEGORIAS, COLUMNAS, MARCAS, perfiles

MONGO_URI = "mongodb://127.0.0.1:27017"
ETAPAS_PERMITIDAS = {"$match", "$group", "$sort", "$limit", "$count", "$project", "$addFields", "$unwind"}
OPERADORES_PROHIBIDOS = {"$where", "$function", "$accumulator", "$out", "$merge", "$lookup", "$unionWith"}


class SQL:
    nombre = "sql"

    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)

    def cargar(self, df):
        self.ruta.unlink(missing_ok=True)
        t = time.perf_counter()
        with sqlite3.connect(self.ruta) as c:
            tipos = [f"{x} TEXT NOT NULL" for x in CATEGORIAS] + [f"{x} INTEGER NOT NULL" for x in MARCAS]
            c.execute(f"CREATE TABLE registros (id_registro TEXT PRIMARY KEY, {', '.join(tipos)})")
            marcas = ",".join("?" * (len(COLUMNAS) + 1))
            c.executemany(f"INSERT INTO registros VALUES ({marcas})",
                          df[["id_registro", *COLUMNAS]].astype(object).itertuples(index=False, name=None))
            for x in CATEGORIAS:
                c.execute(f"CREATE INDEX i_{x} ON registros({x})")
            c.execute("ANALYZE")
        c.close()
        return time.perf_counter() - t

    def abrir(self):
        self.c = sqlite3.connect(f"file:{self.ruta}?mode=ro", uri=True)
        self.c.execute("PRAGMA query_only = 1")

    def consultar(self, sql, par=(), limite_s=20):
        fin = time.monotonic() + limite_s
        self.c.set_progress_handler(lambda: time.monotonic() > fin, 100_000)
        try:
            return [list(r) for r in self.c.execute(sql, par).fetchmany(50)]
        finally:
            self.c.set_progress_handler(None, 0)

    def bytes(self):
        return self.ruta.stat().st_size


class JSONDoc:
    nombre = "json"

    def __init__(self, base: str):
        self.cli = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        self.base, self.col = self.cli[base], self.cli[base]["registros"]

    def cargar(self, df):
        self.col.drop()
        t = time.perf_counter()
        d = df[["id_registro", *COLUMNAS]].rename(columns={"id_registro": "_id"}).astype(object)
        for i in range(0, len(d), 20_000):
            self.col.insert_many(d.iloc[i:i + 20_000].to_dict("records"), ordered=False)
        for x in CATEGORIAS:
            self.col.create_index(x)
        return time.perf_counter() - t

    def abrir(self):
        self.cli.admin.command("ping")

    def consultar(self, etapas, limite_s=20):
        validar_etapas(etapas)
        cur = self.col.aggregate(etapas, maxTimeMS=limite_s * 1000)
        return [list(d.values()) for _, d in zip(range(50), cur)]

    def bytes(self):
        self.cli.admin.command("fsync")
        s = self.base.command("collStats", "registros")
        return s["storageSize"] + s["totalIndexSize"]


def validar_etapas(etapas):
    if not isinstance(etapas, list) or not etapas:
        raise ValueError("se esperaba una lista de etapas")
    for e in etapas:
        if not isinstance(e, dict) or len(e) != 1 or next(iter(e)) not in ETAPAS_PERMITIDAS:
            raise ValueError("etapa no permitida")

    def revisar(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in OPERADORES_PROHIBIDOS:
                    raise ValueError("operador no permitido")
                revisar(v)
        elif isinstance(x, list):
            for v in x:
                revisar(v)

    revisar(etapas)


class Vectorial:
    nombre = "vectorial"

    def __init__(self, carpeta: Path, codificar):
        """codificar(textos, es_consulta) -> matriz float32 normalizada."""
        self.carpeta, self.codificar = Path(carpeta), codificar

    def cargar(self, df):
        self.carpeta.mkdir(parents=True, exist_ok=True)
        t = time.perf_counter()
        p = perfiles(df)
        v = np.asarray(self.codificar(p["texto"].tolist(), False), dtype="float32")
        ind = faiss.IndexFlatIP(v.shape[1])
        ind.add(v)
        faiss.write_index(ind, str(self.carpeta / "perfiles.faiss"))
        meta = [{"texto": a, "registros": int(b)} for a, b in zip(p["texto"], p["registros"])]
        (self.carpeta / "perfiles.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        self.n_perfiles = len(p)
        return time.perf_counter() - t

    def abrir(self):
        self.ind = faiss.read_index(str(self.carpeta / "perfiles.faiss"))
        self.meta = json.loads((self.carpeta / "perfiles.json").read_text(encoding="utf-8"))

    def consultar(self, pregunta: str, k: int = 20):
        s, i = self.ind.search(np.asarray(self.codificar([pregunta], True), dtype="float32"), k)
        return [{**self.meta[j], "puntaje": round(float(x), 4)} for x, j in zip(s[0], i[0]) if j >= 0]

    def bytes(self):
        return sum((self.carpeta / f).stat().st_size for f in ("perfiles.faiss", "perfiles.json"))
