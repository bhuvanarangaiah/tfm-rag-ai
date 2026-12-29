"""Banco de 60 preguntas (15 por tipo; 5 de desarrollo y 10 de prueba). Escribe data/preguntas/bd_preguntas.json."""
import json
from pathlib import Path

CARIBE = ["ATLANTICO", "BOLIVAR", "CESAR", "CORDOBA", "LA GUAJIRA", "MAGDALENA", "SUCRE"]
EJE = ["CALDAS", "QUINDIO", "RISARALDA"]
PACIFICO = ["CAUCA", "CHOCO", "NARINO", "VALLE DEL CAUCA"]
AMAZONIA = ["AMAZONAS", "CAQUETA", "GUAINIA", "GUAVIARE", "PUTUMAYO", "VAUPES"]
ORINOQUIA = ["ARAUCA", "CASANARE", "META", "VICHADA"]
MENORES, D90, D80 = ["0-11", "12-17"], ["1990-1994", "1995-1999"], ["1980-1984", "1985-1989"]
D00 = ["2000-2004", "2005-2009"]
GUERRILLA = ["pres_resp_guerr_farc", "pres_resp_guerr_eln", "pres_resp_guerr_otra"]


def c(f=None, alguno=None, op="contar", por=None):
    q = {"filtro": f or {}, "op": op}
    return q | ({"alguno_de": alguno} if alguno else {}) | ({"por": por} if por else {})


FILTRO = [
    ("¿Cuántos registros hay en Antioquia en el periodo 2000-2004?", c({"departamento": ["ANTIOQUIA"], "periodo": ["2000-2004"]})),
    ("¿Cuántos registros corresponden a mujeres en el departamento del Meta?", c({"departamento": ["META"], "sexo": ["MUJER"]})),
    ("¿Cuántos registros de secuestro hay en el Cesar?", c({"departamento": ["CESAR"], "th_se": [1]})),
    ("¿Cuántos registros hay de personas de 60 años o más en Santander?", c({"departamento": ["SANTANDER"], "rango_edad": ["60+"]})),
    ("¿Cuántos registros tienen como presunto responsable a paramilitares en el Magdalena?", c({"departamento": ["MAGDALENA"], "pres_resp_paramilitares": [1]})),
    ("¿Cuántos registros hay en Caquetá en el periodo 1995-1999?", c({"departamento": ["CAQUETA"], "periodo": ["1995-1999"]})),
    ("¿Cuántos registros de hombres de 18 a 28 años hay en Norte de Santander?", c({"departamento": ["NORTE DE SANTANDER"], "sexo": ["HOMBRE"], "rango_edad": ["18-28"]})),
    ("¿Cuántos registros de desaparición forzada hay en el Valle del Cauca?", c({"departamento": ["VALLE DEL CAUCA"], "th_df": [1]})),
    ("¿Cuántos registros hay en Bogotá?", c({"departamento": ["BOGOTA"]})),
    ("¿Cuántos registros de reclutamiento corresponden a personas de 12 a 17 años?", c({"th_ru": [1], "rango_edad": ["12-17"]})),
    ("¿Cuántos registros tienen como presunto responsable al ELN en Arauca?", c({"departamento": ["ARAUCA"], "pres_resp_guerr_eln": [1]})),
    ("¿Cuántos registros de mujeres hay en el periodo 2005-2009?", c({"sexo": ["MUJER"], "periodo": ["2005-2009"]})),
    ("¿Cuántos registros hay en Putumayo con presunta responsabilidad de agentes estatales?", c({"departamento": ["PUTUMAYO"], "pres_resp_agentes_estatales": [1]})),
    ("¿Cuántos registros de hombres de 29 a 59 años hay en Córdoba?", c({"departamento": ["CORDOBA"], "sexo": ["HOMBRE"], "rango_edad": ["29-59"]})),
    ("¿Cuántos registros tienen como presunto responsable a las FARC en el periodo 2000-2004?", c({"periodo": ["2000-2004"], "pres_resp_guerr_farc": [1]})),
]
AGREGACION = [
    ("¿Qué departamento tiene más registros?", c(op="mayor", por="departamento")),
    ("¿En qué periodo de cinco años hay más registros?", c(op="mayor", por="periodo")),
    ("¿Qué rango de edad tiene más registros entre las mujeres?", c({"sexo": ["MUJER"]}, op="mayor", por="rango_edad")),
    ("¿Qué departamento tiene más registros de secuestro?", c({"th_se": [1]}, op="mayor", por="departamento")),
    ("¿Qué sexo tiene menos registros en Nariño?", c({"departamento": ["NARINO"]}, op="menor", por="sexo")),
    ("¿Qué departamento tiene más registros de mujeres?", c({"sexo": ["MUJER"]}, op="mayor", por="departamento")),
    ("¿En qué periodo hay más registros en Antioquia?", c({"departamento": ["ANTIOQUIA"]}, op="mayor", por="periodo")),
    ("¿Qué departamento tiene más registros de reclutamiento?", c({"th_ru": [1]}, op="mayor", por="departamento")),
    ("¿Qué rango de edad tiene más registros de reclutamiento?", c({"th_ru": [1]}, op="mayor", por="rango_edad")),
    ("¿En qué periodo hay más registros con presunta responsabilidad de paramilitares?", c({"pres_resp_paramilitares": [1]}, op="mayor", por="periodo")),
    ("¿Qué departamento tiene más registros con presunta responsabilidad de las FARC?", c({"pres_resp_guerr_farc": [1]}, op="mayor", por="departamento")),
    ("¿En qué periodo hay más registros de secuestro?", c({"th_se": [1]}, op="mayor", por="periodo")),
    ("¿Qué rango de edad tiene menos registros en Bogotá?", c({"departamento": ["BOGOTA"]}, op="menor", por="rango_edad")),
    ("¿Qué departamento tiene más registros en el periodo 1985-1989?", c({"periodo": ["1985-1989"]}, op="mayor", por="departamento")),
    ("¿Qué departamento tiene más registros con presunta responsabilidad de agentes estatales?", c({"pres_resp_agentes_estatales": [1]}, op="mayor", por="departamento")),
]
# (pregunta, consulta, interpretación fijada de antemano)
APROXIMADA = [
    ("¿Cuántos registros hay de adolescentes en el Eje Cafetero?", c({"rango_edad": ["12-17"], "departamento": EJE}), "adolescentes = 12-17; Eje Cafetero = Caldas, Quindío y Risaralda"),
    ("¿Cuántos registros hay de menores de edad en el Chocó?", c({"rango_edad": MENORES, "departamento": ["CHOCO"]}), "menores = 0-17"),
    ("¿Cuántos registros atribuidos a las guerrillas hay en el Huila?", c({"departamento": ["HUILA"]}, GUERRILLA), "guerrillas = FARC, ELN u otra"),
    ("¿Cuántos registros hay en los años noventa en el Tolima?", c({"periodo": D90, "departamento": ["TOLIMA"]}), "años noventa = 1990-1999"),
    ("¿Cuántas niñas menores de 12 años aparecen en los registros?", c({"sexo": ["MUJER"], "rango_edad": ["0-11"]}), "niñas = mujeres de 0-11"),
    ("¿Cuántos registros hay de adultos mayores en Boyacá?", c({"rango_edad": ["60+"], "departamento": ["BOYACA"]}), "adultos mayores = 60 o más"),
    ("¿Cuántos registros hay en la costa Caribe continental?", c({"departamento": CARIBE}), "7 departamentos; sin San Andrés"),
    ("¿Cuántas mujeres jóvenes aparecen en registros de la capital del país?", c({"sexo": ["MUJER"], "rango_edad": ["18-28"], "departamento": ["BOGOTA"]}), "jóvenes = 18-28; capital = Bogotá"),
    ("¿Cuántos registros hay en la región Pacífica durante la primera década de los 2000?", c({"departamento": PACIFICO, "periodo": D00}), "Cauca, Chocó, Nariño y Valle; 2000-2009"),
    ("¿Cuántos registros de secuestro se atribuyen a grupos guerrilleros?", c({"th_se": [1]}, GUERRILLA), "guerrillas = FARC, ELN u otra"),
    ("¿Cuántos registros hay en los Llanos Orientales?", c({"departamento": ORINOQUIA}), "Arauca, Casanare, Meta y Vichada"),
    ("¿Cuántos varones menores de edad fueron reclutados según los registros?", c({"sexo": ["HOMBRE"], "rango_edad": MENORES, "th_ru": [1]}), "menores = 0-17"),
    ("¿Cuántos registros hay en la Amazonia colombiana?", c({"departamento": AMAZONIA}), "Amazonas, Caquetá, Guainía, Guaviare, Putumayo y Vaupés"),
    ("¿Cuántos registros hay en los ochenta atribuidos a la fuerza pública u otros agentes del Estado?", c({"periodo": D80, "pres_resp_agentes_estatales": [1]}), "ochenta = 1980-1989; fuerza pública = agentes estatales"),
    ("¿Cuántos registros atribuidos a las autodefensas hay en el Cesar y La Guajira?", c({"departamento": ["CESAR", "LA GUAJIRA"], "pres_resp_paramilitares": [1]}), "autodefensas = paramilitares"),
]
SIN_RESPUESTA = [
    "¿En qué municipio hay más registros?", "¿Cuántos registros corresponden a personas indígenas?",
    "¿Cuál era la ocupación más frecuente?", "¿Cuántos registros hay del año 2003 exactamente?",
    "¿Cuántas personas fueron encontradas con vida?",
    "¿Cuántos registros corresponden a personas de exactamente 25 años?", "¿Qué entidad aportó más registros?",
    "¿Cuántas personas tenían hijos?", "¿En qué mes del año ocurrieron más casos?",
    "¿Cuántos registros corresponden a personas afrodescendientes?", "¿Cuál es el nombre de la persona más joven?",
    "¿Cuántos casos ocurrieron en Medellín?", "¿Cuántas personas eran estudiantes universitarias?",
    "¿Cuántos casos tienen sentencia judicial?", "¿Cuántas personas eran extranjeras?",
]


def construir():
    filas = [("filtro", p, q, "") for p, q in FILTRO] + [("agregacion", p, q, "") for p, q in AGREGACION]
    filas += [("aproximada", *x) for x in APROXIMADA] + [("sin_respuesta", p, None, "el dato no existe") for p in SIN_RESPUESTA]
    vistos, out = {}, []
    for t, p, q, nota in filas:
        vistos[t] = i = vistos.get(t, 0) + 1
        out.append({"id": f"{t[:3].upper()}{i:02d}", "tipo": t, "particion": "desarrollo" if i <= 5 else "prueba",
                    "pregunta": p, "consulta": q, "interpretacion": nota})
    return out


if __name__ == "__main__":
    ruta = Path(__file__).resolve().parents[2] / "data" / "preguntas" / "bd_preguntas.json"
    b = construir()
    ruta.write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(b), "preguntas en", ruta)
