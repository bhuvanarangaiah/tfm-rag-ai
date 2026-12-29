"""Pruebas con datos ficticios. Ejecutar: python -m unittest discover -s tests"""
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "datos"))
from anonimizar import DEPARTAMENTOS, SALIDA, SIN_DATO, anonimizar, periodo, rango_edad, transformar  # noqa: E402
from generar_sinteticos import generar  # noqa: E402


class TestAnonimizar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.origen = generar(20_000)
        # Pocas combinaciones, para que unas superen k y otras no.
        cls.origen["fecha_ocur_anio"] = "2002.0"
        cls.origen["departamento_ocurrencia_std"] = ["Bogotá, D.C.", "Nariño"] * 10_000
        # Fila con los valores desplazados: datos personales en columnas permitidas.
        for c in ["sexo", "edad", "fecha_ocur_anio", "departamento_ocurrencia_std", "th_df", "pres_resp_otro"]:
            cls.origen.loc[:49, c] = "FUGA APELLIDO 9912345678"
        cls.ruta = Path(cls.tmp.name) / "e.csv"
        cls.origen.to_csv(cls.ruta, sep=";", index=False, lineterminator="\r\n")
        cls.df, cls.inf = anonimizar(cls.ruta, k=10, filas_por_bloque=3_000)
        cls.texto = cls.df.to_csv(index=False)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_solo_columnas_permitidas(self):
        self.assertEqual(list(self.df.columns), ["id_registro", *SALIDA])

    def test_sin_datos_personales(self):
        for t in ["FICTICIO", "PRUEBA", "FUGA", "APELLIDO", "9912345678", "MUNICIPIO", "ETNIA", "elato", "-01-15"]:
            self.assertNotIn(t, self.texto)

    def test_vocabulario_cerrado(self):
        self.assertLessEqual(set(self.df.sexo), {"HOMBRE", "MUJER", SIN_DATO})
        self.assertLessEqual(set(self.df.departamento), DEPARTAMENTOS | {SIN_DATO})
        for c in SALIDA[4:]:
            self.assertLessEqual(set(self.df[c]), {0, 1})

    def test_k_anonimato(self):
        original = transformar(self.origen).groupby(SALIDA).size()
        publicado = self.df.groupby(SALIDA).size()
        self.assertGreater((original < 10).sum(), 50)
        self.assertGreater(len(publicado), 50)
        self.assertGreaterEqual(publicado.min(), 10)
        self.assertEqual(publicado.sum(), original[original >= 10].sum())

    def test_recuentos(self):
        self.assertEqual(self.inf["filas_leidas"], len(self.origen))
        self.assertEqual(self.inf["filas_publicadas"] + self.inf["filas_suprimidas"], len(self.origen))

    def test_diagnostico(self):
        d, o = self.inf["sin_dato_en_filas_leidas"], self.origen
        self.assertEqual(d["sexo"]["vacio"], int((o.sexo == "").sum()))
        self.assertEqual(d["sexo"]["codigo_M"], int((o.sexo == "M").sum()))
        self.assertEqual(d["sexo"]["no_reconocido"], int((o.sexo == "M").sum()) + 50)
        self.assertEqual(d["departamento"], {"vacio": 0, "no_reconocido": 50})

    def test_limites(self):
        self.assertEqual(list(rango_edad(pd.Series(["0", "11", "12", "17", "18", "28,0", "60", "111", "-1", None]))),
                         ["0-11", "0-11", "12-17", "12-17", "18-28", "18-28", "60+", SIN_DATO, SIN_DATO, SIN_DATO])
        self.assertEqual(list(periodo(pd.Series(["2002.0", "1999", "1950", "3000", "2002.5", "", None]))),
                         ["2000-2004", "1995-1999", "ANTES_DE_1960", SIN_DATO, SIN_DATO, SIN_DATO, SIN_DATO])

    def test_acentos_y_alias(self):
        t = transformar(self.origen[self.origen.departamento_ocurrencia_std.isin(["Bogotá, D.C.", "Nariño"])])
        self.assertEqual(set(t.departamento), {"BOGOTA", "NARINO"})


if __name__ == "__main__":
    unittest.main()
