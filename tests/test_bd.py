"""Pruebas de la comparación de bases de datos (sin LLM ni MongoDB)."""
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "src" / "bd"), str(RAIZ / "src" / "datos")]
from almacenes import SQL, Vectorial, validar_etapas  # noqa: E402
from anonimizar import transformar  # noqa: E402
from codificadores import de_prueba  # noqa: E402
from crear_preguntas import construir  # noqa: E402
from esquema import COLUMNAS, a_sql, con_pandas, perfiles  # noqa: E402
from generar_sinteticos import generar  # noqa: E402
from evaluar import holm, resumir  # noqa: E402
from sistema import SR, a_entero, corregir  # noqa: E402


class TestBD(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.df = transformar(generar(30_000))
        cls.df.insert(0, "id_registro", [f"R{i}" for i in range(len(cls.df))])
        cls.q = construir()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_banco(self):
        self.assertEqual(Counter((q["tipo"], q["particion"]) for q in self.q),
                         {(t, p): n for t in ["filtro", "agregacion", "aproximada", "sin_respuesta"]
                          for p, n in [("desarrollo", 5), ("prueba", 10)]})
        self.assertEqual(len({q["pregunta"] for q in self.q}), 60)
        for q in self.q:
            if q["consulta"]:
                usadas = [*q["consulta"]["filtro"], *q["consulta"].get("alguno_de", [])]
                self.assertLessEqual(set(usadas), set(COLUMNAS))

    def test_sql_igual_que_pandas(self):
        s = SQL(Path(self.tmp.name) / "r.sqlite")
        s.cargar(self.df)
        s.abrir()
        self.addCleanup(s.c.close)
        comparadas = 0
        for q in self.q:
            if q["consulta"]:
                try:
                    oro = con_pandas(self.df, q["consulta"])
                except ValueError:  # empate en los datos ficticios
                    continue
                self.assertEqual(s.consultar(*a_sql(q["consulta"]))[0][0], oro, q["id"])
                comparadas += 1
        self.assertGreaterEqual(comparadas, 40)
        with self.assertRaises(Exception):
            s.consultar("DELETE FROM registros")

    def test_perfiles_conservan_el_total(self):
        self.assertEqual(perfiles(self.df).registros.sum(), len(self.df))

    def test_vectorial_encuentra_el_mismo_texto(self):
        v = Vectorial(Path(self.tmp.name) / "v", de_prueba())
        v.cargar(self.df)
        v.abrir()
        t = v.meta[123]["texto"]
        self.assertAlmostEqual(v.consultar(t, 5)[0]["puntaje"], 1.0, places=3)

    def test_mongo_solo_lectura(self):
        validar_etapas([{"$match": {"sexo": "MUJER"}}, {"$count": "n"}])
        for mal in ([{"$out": "x"}], [{"$match": {"$where": "1"}}], [{"$group": {"_id": {"$function": {}}}}], [], "x"):
            with self.assertRaises(ValueError):
                validar_etapas(mal)

    def test_corregir(self):
        cont = {"tipo": "filtro", "consulta": {"op": "contar"}}
        may = {"tipo": "agregacion", "consulta": {"op": "mayor"}}
        self.assertTrue(corregir(cont, 1234, ["1.234"]))
        self.assertTrue(corregir(cont, 1234, [1234]))
        self.assertFalse(corregir(cont, 1234, [1235]))
        self.assertFalse(corregir(cont, 1234, [1234, 99]))
        self.assertFalse(corregir(cont, 0, SR))
        self.assertTrue(corregir(may, "VALLE DEL CAUCA", ["Valle del Cauca", 10]))
        self.assertTrue(corregir(may, "60+", ["60+"]))
        self.assertFalse(corregir(may, "2000-2004", ["2000-2009"]))
        self.assertTrue(corregir({"tipo": "sin_respuesta"}, None, SR))
        self.assertFalse(corregir({"tipo": "sin_respuesta"}, None, [0]))
        self.assertEqual([a_entero("12,345"), a_entero("1 234"), a_entero("12.5"), a_entero("unos 5")], [12345, 1234, None, None])


class TestEvaluar(unittest.TestCase):
    def test_resumen(self):
        filas = [{"id": i, "tipo": "filtro", "sistema": s, "correcta": s != "vectorial" or i < 2, "segundos": 1.0, "error": None}
                 for i in range(10) for s in ["sql", "json", "vectorial"]]
        r = resumir(filas)
        self.assertEqual(r["exactitud"]["vectorial"]["media"], 0.2)
        self.assertEqual(r["por_tipo"]["filtro"], {"n": 10, "sql": 10, "json": 10, "vectorial": 2})
        c = {x["par"]: x for x in r["comparaciones"]}
        self.assertEqual((c["sql - json"]["p_holm"], c["sql - json"]["diferencia"]), (1.0, 0.0))
        self.assertAlmostEqual(c["sql - vectorial"]["p_holm"], 3 * 2 / 2**8, places=4)

    def test_holm(self):
        self.assertEqual([round(x, 3) for x in holm([0.01, 0.04, 0.03])], [0.03, 0.06, 0.06])


if __name__ == "__main__":
    unittest.main()
