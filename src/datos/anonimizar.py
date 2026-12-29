"""Anonimiza el registro de personas desaparecidas.

Principios:
- Lista de columnas PERMITIDAS: todo lo que no figure aquí se descarta (nombres, documentos, fechas exactas,
  municipio, etnia, relatos e identificadores de las bases de origen).
- Vocabulario cerrado: cada valor se traduce a una categoría conocida. Un valor no reconocido pasa a SIN_DATO,
  así que un nombre desplazado a otra columna no puede llegar a la salida.
- k-anonimato: se suprimen las combinaciones con menos de k registros.
- Solo se muestran recuentos; nunca valores de las filas.

Uso:
    python src/datos/anonimizar.py ENTRADA.csv SALIDA.csv --k 10

El k-anonimato reduce el riesgo de reidentificación, pero no lo elimina. La salida debe revisarla la entidad
responsable de los datos antes de usarla o compartirla.
"""
import argparse
import json
import re
import unicodedata
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

SIN_DATO = "SIN_DATO"
HECHOS = ["th_df", "th_se", "th_ru", "th_otro"]
RESPONSABLES = [
    "pres_resp_paramilitares", "pres_resp_grupos_posdesmov", "pres_resp_agentes_estatales",
    "pres_resp_guerr_farc", "pres_resp_guerr_eln", "pres_resp_guerr_otra", "pres_resp_otro",
]
ENTRADA = ["sexo", "edad", "fecha_ocur_anio", "departamento_ocurrencia_std", *HECHOS, *RESPONSABLES]
SALIDA = ["sexo", "rango_edad", "periodo", "departamento", *HECHOS, *RESPONSABLES]

DEPARTAMENTOS = {
    "AMAZONAS", "ANTIOQUIA", "ARAUCA", "ATLANTICO", "BOGOTA", "BOLIVAR", "BOYACA", "CALDAS", "CAQUETA", "CASANARE",
    "CAUCA", "CESAR", "CHOCO", "CORDOBA", "CUNDINAMARCA", "GUAINIA", "GUAVIARE", "HUILA", "LA GUAJIRA", "MAGDALENA",
    "META", "NARINO", "NORTE DE SANTANDER", "PUTUMAYO", "QUINDIO", "RISARALDA", "SAN ANDRES", "SANTANDER", "SUCRE",
    "TOLIMA", "VALLE DEL CAUCA", "VAUPES", "VICHADA",
}
ALIAS_DEPARTAMENTO = {
    "BOGOTA D C": "BOGOTA", "BOGOTA DC": "BOGOTA", "SANTAFE DE BOGOTA": "BOGOTA", "SANTAFE DE BOGOTA D C": "BOGOTA",
    "GUAJIRA": "LA GUAJIRA", "VALLE": "VALLE DEL CAUCA", "NORTE SANTANDER": "NORTE DE SANTANDER",
    "ARCHIPIELAGO DE SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "SAN ANDRES",
    "SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "SAN ANDRES", "SAN ANDRES Y PROVIDENCIA": "SAN ANDRES",
}
# "M" se omite a propósito: puede significar masculino o mujer según la codificación.
SEXO = {"HOMBRE": "HOMBRE", "MASCULINO": "HOMBRE", "H": "HOMBRE", "MUJER": "MUJER", "FEMENINO": "MUJER", "F": "MUJER"}
VACIOS = {
    "", "NAN", "NULL", "NONE", "NA", "N A", "ND", "N D", "SD", "S D", "SIN DATO", "SIN DATOS", "SIN INFORMACION",
    "SIN INFO", "SIN ESTABLECER", "SIN DETERMINAR", "NO REGISTRA", "NO REPORTA", "NO APLICA", "NO INFORMA",
    "DESCONOCIDO", "DESCONOCIDA", "NO DEFINIDO", "INDETERMINADO", "POR DEFINIR",
}
ORIGEN = {"sexo": "sexo", "rango_edad": "edad", "periodo": "fecha_ocur_anio",
          "departamento": "departamento_ocurrencia_std"}
AFIRMATIVO = {"1", "1 0", "SI", "S", "TRUE", "VERDADERO", "X"}


def normalizar(s: pd.Series) -> pd.Series:
    def f(x):
        if not isinstance(x, str):
            return ""
        x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().upper()
        return re.sub(r"[^A-Z0-9]+", " ", x).strip()

    return s.map({v: f(v) for v in s.unique()}).fillna("")


def a_numero(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.strip().str.replace(",", ".", regex=False), errors="coerce")


def rango_edad(s: pd.Series) -> pd.Series:
    n = a_numero(s)
    r = pd.cut(n, [0, 12, 18, 29, 60, 111], right=False, labels=["0-11", "12-17", "18-28", "29-59", "60+"])
    return r.astype(object).where(r.notna(), SIN_DATO)


def periodo(s: pd.Series) -> pd.Series:
    n = a_numero(s)
    n = n.where((n >= 1900) & (n <= 2026) & (n % 1 == 0))
    ini = (n // 5 * 5)
    out = ini.map(lambda a: SIN_DATO if pd.isna(a) else "ANTES_DE_1960" if a < 1960 else f"{int(a)}-{int(a) + 4}")
    return out.astype(object)


def transformar(df: pd.DataFrame) -> pd.DataFrame:
    dep = normalizar(df["departamento_ocurrencia_std"]).replace(ALIAS_DEPARTAMENTO)
    out = pd.DataFrame({
        "sexo": normalizar(df["sexo"]).map(SEXO).fillna(SIN_DATO),
        "rango_edad": rango_edad(df["edad"]),
        "periodo": periodo(df["fecha_ocur_anio"]),
        "departamento": dep.where(dep.isin(DEPARTAMENTOS), SIN_DATO),
    })
    for c in HECHOS + RESPONSABLES:  # 1 = consta; 0 = no consta (incluye vacío)
        out[c] = normalizar(df[c]).isin(AFIRMATIVO).astype("int8")
    return out[SALIDA]


def diagnostico(df: pd.DataFrame, out: pd.DataFrame) -> pd.Series:
    """Cuenta, por columna, los SIN_DATO que venían vacíos y los que no se reconocieron. No devuelve valores."""
    r = {}
    for salida, entrada in ORIGEN.items():
        n, sin = normalizar(df[entrada]), out[salida].eq(SIN_DATO)
        r[salida, "vacio"] = int((sin & n.isin(VACIOS)).sum())
        r[salida, "no_reconocido"] = int((sin & ~n.isin(VACIOS)).sum())
    r["sexo", "codigo_M"] = int(normalizar(df["sexo"]).eq("M").sum())
    return pd.Series(r)


def anonimizar(entrada: Path, k: int, filas_por_bloque: int = 100_000):
    cabecera = pd.read_csv(entrada, sep=";", nrows=0, encoding="utf-8").columns
    faltan = [c for c in ENTRADA if c not in cabecera]
    if faltan:
        raise SystemExit(f"Faltan columnas en la entrada: {faltan}")
    partes, diag = [], []
    with warnings.catch_warnings(record=True) as avisos:
        warnings.simplefilter("always")
        for b in pd.read_csv(entrada, sep=";", usecols=ENTRADA, dtype=str, encoding="utf-8", encoding_errors="replace",
                             chunksize=filas_por_bloque, on_bad_lines="warn"):
            partes.append(transformar(b))
            diag.append(diagnostico(b, partes[-1]))
    # Recuento mínimo: pandas no avisa de todas las líneas rotas; las que lee mal acaban en SIN_DATO.
    mal = sum(str(a.message).count("Skipping line") for a in avisos)
    df = pd.concat(partes, ignore_index=True)
    leidas = len(df)
    d = sum(diag)
    tam = df.groupby(SALIDA, observed=True)["sexo"].transform("size")
    df = df[tam >= k]
    # Orden e identificador aleatorios y sin semilla: no permiten enlazar con la fila original.
    df = df.iloc[np.random.default_rng().permutation(len(df))].reset_index(drop=True)
    df.insert(0, "id_registro", [f"R{i:07d}" for i in range(1, len(df) + 1)])
    grupos = df.groupby(SALIDA, observed=True).size()
    informe = {
        "k": k, "filas_leidas": leidas, "lineas_mal_formadas_omitidas": mal, "filas_publicadas": len(df),
        "filas_suprimidas": leidas - len(df),
        "porcentaje_suprimido": round(100 * (leidas - len(df)) / leidas, 2) if leidas else 0,
        "tamano_minimo_de_grupo": int(grupos.min()) if len(grupos) else None,
        "sin_dato_en_filas_leidas": {c: {m: int(v) for m, v in d[c].items()} for c in ORIGEN},
        "porcentaje_sin_dato_en_filas_publicadas": {c: round(100 * float((df[c] == SIN_DATO).mean()), 2) if len(df) else None
                                for c in ["sexo", "rango_edad", "periodo", "departamento"]},
    }
    return df, informe


def main():
    p = argparse.ArgumentParser(description="Anonimiza el registro; solo imprime recuentos.")
    p.add_argument("entrada", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--k", type=int, default=10)
    a = p.parse_args()
    if a.k < 5:
        p.error("k debe ser 5 o mayor")
    if a.salida.resolve() == a.entrada.resolve():
        p.error("la salida no puede sobrescribir la entrada")
    df, informe = anonimizar(a.entrada, a.k)
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.salida, index=False)
    a.salida.with_suffix(".informe.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
