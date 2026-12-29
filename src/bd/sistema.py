"""Nivel 2: la misma pregunta en español para los tres sistemas, con el mismo LLM local.

    python src/bd/sistema.py data/processed/registros_anonimizados.csv --almacen results/bd_real --particion desarrollo

Requiere haber ejecutado antes motor.py con la misma carpeta y el mismo codificador (carga los almacenes).
Escribe una línea por pregunta y sistema en respuestas_<particion>.jsonl; si se interrumpe, continúa donde quedó.
"""
import argparse
import json
import re
import time
import unicodedata
from pathlib import Path

import requests

from almacenes import SQL, JSONDoc, Vectorial
from esquema import CATEGORIAS, MARCAS, con_pandas, leer
from motor import PREGUNTAS, codificador

SR = "SIN_RESPUESTA"
OLLAMA = "http://127.0.0.1:11434/api/chat"


def ficha(df) -> str:
    lineas = [f"- {c} (texto). Valores: {', '.join(sorted(df[c].unique()))}" for c in CATEGORIAS]
    lineas += [f"- {c} (entero 0/1): {t}" for c, t in MARCAS.items()]
    return "Campos de cada registro:\n" + "\n".join(lineas)


COMUN = ("Respondes preguntas sobre registros anonimizados. Un valor SIN_DATO significa que el dato falta: no lo cuentes "
         f"como categoría ganadora. Si la pregunta pide un dato que no está en los campos, responde {SR}.\n\n")
ABSTENCION = f'Si no se puede responder con estos campos, "estado" es {SR} y "consulta" queda vacía; si no, "estado" es OK.'
# Los dos ejemplos son los mismos en SQL y JSON y no están en el banco de preguntas.
INSTR = {
    "sql": f"""Escribe UNA consulta SELECT de SQLite sobre la tabla `registros`. Usa solo estos campos y valores exactos. {ABSTENCION}

Ejemplo 1: ¿Cuántos registros de mujeres hay en Sucre?
{{"estado": "OK", "consulta": "SELECT COUNT(*) FROM registros WHERE sexo = 'MUJER' AND departamento = 'SUCRE'"}}
Ejemplo 2: ¿Qué periodo tiene más registros de hombres?
{{"estado": "OK", "consulta": "SELECT periodo, COUNT(*) FROM registros WHERE sexo = 'HOMBRE' AND periodo <> 'SIN_DATO' GROUP BY periodo ORDER BY COUNT(*) DESC LIMIT 1"}}

""",
    "json": f"""Escribe una canalización de agregación de MongoDB sobre la colección `registros`: una lista JSON con una etapa por elemento. Usa solo estos campos y valores exactos. {ABSTENCION}

Ejemplo 1: ¿Cuántos registros de mujeres hay en Sucre?
{{"estado": "OK", "consulta": "[{{\\"$match\\": {{\\"sexo\\": \\"MUJER\\", \\"departamento\\": \\"SUCRE\\"}}}}, {{\\"$count\\": \\"n\\"}}]"}}
Ejemplo 2: ¿Qué periodo tiene más registros de hombres?
{{"estado": "OK", "consulta": "[{{\\"$match\\": {{\\"sexo\\": \\"HOMBRE\\", \\"periodo\\": {{\\"$ne\\": \\"SIN_DATO\\"}}}}}}, {{\\"$group\\": {{\\"_id\\": \\"$periodo\\", \\"n\\": {{\\"$sum\\": 1}}}}}}, {{\\"$sort\\": {{\\"n\\": -1}}}}, {{\\"$limit\\": 1}}]"}}

""",
    "vectorial": f"""Responde SOLO con los perfiles recuperados. Cada perfil indica cuántos registros agrupa: para contar, suma los de los perfiles que cumplen la pregunta. En "respuesta" pon únicamente el número o la categoría. Si los perfiles no permiten responder, "estado" es {SR} y "respuesta" queda vacía; si no, "estado" es OK.

""",
}


def _formato(campo):
    return {"type": "object", "required": ["estado", campo],
            "properties": {"estado": {"type": "string", "enum": ["OK", SR]}, campo: {"type": "string"}}}


FORMATO = {"sql": _formato("consulta"), "json": _formato("consulta"), "vectorial": _formato("respuesta")}


class SalidaInvalida(ValueError):
    """El modelo respondió, pero su consulta no se pudo ejecutar. Guarda la salida para revisarla."""

    def __init__(self, causa, salida, te, ts):
        super().__init__(f"{type(causa).__name__}: {str(causa)[:200]}")
        self.salida, self.te, self.ts = salida, te, ts


def llm(modelo, sistema, usuario, formato):
    r = requests.post(OLLAMA, timeout=120, json={
        "model": modelo, "stream": False, "think": False, "format": formato,
        "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
        "options": {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 600}})
    r.raise_for_status()
    d = r.json()
    return json.loads(d["message"]["content"]), d.get("prompt_eval_count", 0), d.get("eval_count", 0)


def norm(x) -> str:
    x = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9+-]+", " ", x).strip()


def a_entero(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return int(x) if x == int(x) else None
    t = re.sub(r"(?<=\d)[.,\s](?=\d{3}\b)", "", str(x).strip())
    return int(t) if re.fullmatch(r"\d+", t) else None


def corregir(q, oro, obtenido):
    """obtenido: SR o la lista de valores de la única fila (o respuesta) devuelta."""
    if q["tipo"] == "sin_respuesta":
        return obtenido == SR
    if obtenido == SR:
        return False
    if q["consulta"]["op"] == "contar":
        nums = [n for n in map(a_entero, obtenido) if n is not None]
        return nums == [oro]
    return norm(oro) in [norm(v) for v in obtenido]


def responder(n, s, q, modelo, ficha_txt, k):
    """Devuelve (obtenido, detalle, tokens_entrada, tokens_salida)."""
    if n == "vectorial":
        rec = s.consultar(q["pregunta"], k)
        ctx = "\n".join(f"- {x['texto']} Registros: {x['registros']}." for x in rec)
        d, a, b = llm(modelo, COMUN + INSTR[n], f"Perfiles recuperados:\n{ctx}\n\nPregunta: {q['pregunta']}", FORMATO[n])
        return (SR if d["estado"] == SR else [d["respuesta"].strip()]), {"salida": d, "recuperados": rec}, a, b
    d, a, b = llm(modelo, COMUN + INSTR[n] + ficha_txt, f"Pregunta: {q['pregunta']}", FORMATO[n])
    if d["estado"] == SR:
        return SR, {"salida": d}, a, b
    try:
        filas = s.consultar(d["consulta"].strip().rstrip(";") if n == "sql" else json.loads(d["consulta"]))
    except Exception as e:
        raise SalidaInvalida(e, d, a, b) from e
    if n == "json" and not filas and "$count" in d["consulta"]:
        filas = [[0]]  # $count no devuelve nada cuando el resultado es 0; SQL sí devuelve 0
    return (filas[0] if len(filas) == 1 else ["RESULTADO_NO_UNICO"]), {"salida": d, "filas": filas[:5]}, a, b


def main():
    p = argparse.ArgumentParser()
    p.add_argument("datos", type=Path)
    p.add_argument("--almacen", type=Path, required=True)
    p.add_argument("--particion", choices=["desarrollo", "prueba"], required=True)
    p.add_argument("--modelo", default="qwen3.5:4b")
    p.add_argument("--k", type=int, default=20)
    p.add_argument("--sistemas", nargs="*", choices=["sql", "json", "vectorial"], default=["sql", "json", "vectorial"])
    p.add_argument("--ids", nargs="*", help="solo estas preguntas")
    a = p.parse_args()
    cod = json.loads((a.almacen / "motor.json").read_text(encoding="utf-8"))["codificador"]
    df = leer(a.datos)
    s = {"sql": SQL(a.almacen / "registros.sqlite"), "json": JSONDoc(f"tfm_{a.almacen.name}"),
         "vectorial": Vectorial(a.almacen / "vectorial", codificador(cod))}
    for x in s.values():
        x.abrir()
    salida = a.almacen / f"respuestas_{a.particion}.jsonl"
    hechas = set()
    if salida.exists():
        hechas = {(r["id"], r["sistema"]) for r in map(json.loads, salida.read_text(encoding="utf-8").splitlines())}
    f_txt = ficha(df)
    pregs = [q for q in json.loads(PREGUNTAS.read_text(encoding="utf-8"))
             if q["particion"] == a.particion and (not a.ids or q["id"] in a.ids)]
    llm(a.modelo, "Responde OK.", "Hola", FORMATO["vectorial"])  # carga el modelo antes de medir
    with salida.open("a", encoding="utf-8") as f:
        for q in pregs:
            oro = None if q["tipo"] == "sin_respuesta" else con_pandas(df, q["consulta"])
            for n, alm in s.items():
                if n not in a.sistemas or (q["id"], n) in hechas:
                    continue
                t, err, det, te, ts = time.perf_counter(), None, {}, 0, 0
                try:
                    obt, det, te, ts = responder(n, alm, q, a.modelo, f_txt, a.k)
                except SalidaInvalida as e:  # fallo del modelo: cuenta como error del sistema
                    obt, err, det, te, ts = ["ERROR"], str(e), {"salida": e.salida}, e.te, e.ts
                r = {"id": q["id"], "tipo": q["tipo"], "sistema": n, "modelo": a.modelo, "codificador": cod, "k": a.k,
                     "correcta": bool(corregir(q, oro, obt)), "esperado": oro if oro is not None else SR,
                     "obtenido": obt, "error": err, "segundos": round(time.perf_counter() - t, 3),
                     "tokens_entrada": te, "tokens_salida": ts, "detalle": det}
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
                f.flush()
                print(f"{q['id']} {n:9} {'OK ' if r['correcta'] else 'MAL'} {r['segundos']:6.1f}s", flush=True)


if __name__ == "__main__":
    main()
