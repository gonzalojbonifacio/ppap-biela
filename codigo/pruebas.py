"""Pruebas del paquete. Leen el Excel terminado, no el código que lo armó.

Tres grupos: coherencia entre documentos, cálculos y avisos de simulación.
"""
import csv
import math
import re
import unittest
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy import stats

import estadistica as e
import simular

BASE = Path(__file__).resolve().parent.parent
LIBRO = BASE / "PPAP-biela.xlsx"
valores = load_workbook(LIBRO, data_only=True)
formulas = load_workbook(LIBRO)


def tabla(hoja, cabecera):
    """Filas de una hoja como diccionarios, desde la fila de cabecera."""
    ws = valores[hoja]
    titulos = [x.value for x in ws[cabecera]]
    filas = []
    for fila in ws.iter_rows(min_row=cabecera + 1, values_only=True):
        if fila[0] is None:
            break
        filas.append(dict(zip(titulos, fila)))
    return filas


def lista(texto):
    return [t.strip() for t in str(texto or "").split(",") if t.strip()]


CAR = tabla("Características", 4)
AMFE = tabla("AMFE", 5)
PLAN = tabla("Plan de control", 5)


def tabla_flujo():
    ws = valores["Flujo"]
    ini = next(f for f in range(1, 60) if ws.cell(f, 1).value == "Op.")
    return {ws.cell(f, 1).value: dict(nombre=ws.cell(f, 5).value, maquina=ws.cell(f, 12).value, car=ws.cell(f, 19).value)
            for f in range(ini + 1, ini + 40) if ws.cell(f, 1).value}


def bloques_flujo():
    """Las cajas del dibujo: número, nombre y características entre corchetes."""
    cajas = {}
    for fila in valores["Flujo"].iter_rows(max_row=12, values_only=True):
        for x in fila:
            m = re.match(r"\S+(?: □)?\s+(\d+)\n(.+?)(?:\n\[(.+)\])?$", str(x or ""))
            if m:
                cajas[int(m[1])] = (m[2], m[3] or "Ninguna")
    return cajas


FLUJO = tabla_flujo()


class Coherencia(unittest.TestCase):
    def test_mismas_operaciones(self):
        self.assertEqual(set(FLUJO), {a["Op."] for a in AMFE})
        self.assertEqual(set(FLUJO), {p["Op."] for p in PLAN})
        self.assertEqual(list(FLUJO), list(range(10, 150, 10)))

    def test_mismos_nombres_y_maquinas(self):
        for x in AMFE + PLAN:
            self.assertEqual(x["Operación"], FLUJO[x["Op."]]["nombre"], x["Fila"])
        for p in PLAN:
            self.assertEqual(p["Máquina o medio"], FLUJO[p["Op."]]["maquina"], p["Fila"])

    def test_dibujo_igual_a_la_tabla(self):
        cajas = bloques_flujo()
        self.assertEqual({n: (x["nombre"], x["car"]) for n, x in FLUJO.items()}, cajas)

    def test_cada_caracteristica_nace_se_analiza_y_se_controla(self):
        planes = {p["Fila"]: p for p in PLAN}
        for x in CAR:
            n = str(x["N.º"])
            terminadas = [t.split()[0] for t in lista(FLUJO[x["Queda terminada en"]]["car"])]
            self.assertIn(n, terminadas)
            self.assertTrue(lista(x["Filas del AMFE"]), n)
            filas = lista(x["Filas del plan de control"])
            self.assertTrue(filas, n)
            # Se controla donde se termina o después, nunca solo antes.
            self.assertGreaterEqual(max(planes[f]["Op."] for f in filas), x["Queda terminada en"], n)
        self.assertEqual(sum(len(lista(f["car"])) for f in FLUJO.values() if f["car"] != "Ninguna"), len(CAR))

    def test_nombres_de_caracteristicas(self):
        oficial = {str(x["N.º"]): x["Característica"] for x in CAR}
        for x in AMFE + PLAN:
            for n, nombre in re.findall(r"^(\d+)\. (.+)$", x["Característica"], re.M):
                self.assertEqual(nombre, oficial[n], x["Fila"])

    def test_especificaciones_del_plan(self):
        esp = {str(x["N.º"]): x["Especificación"] for x in CAR}
        for p in PLAN:
            ns = lista(p["N.º"])
            if len(ns) == 1 and p["Característica"].count("\n") == 0 and ns != ["19"]:
                self.assertIn(esp[ns[0]], p["Especificación"], p["Fila"])
            for n in set(ns) & {"1", "4"}:
                self.assertIn(esp[n], p["Especificación"], p["Fila"])

    def test_amfe_y_plan_se_apuntan(self):
        ids = {p["Fila"]: p["Op."] for p in PLAN}
        usadas = set()
        for a in AMFE:
            for f in lista(a["Filas del plan"]):
                self.assertIn(f, ids, a["Fila"])
                self.assertGreaterEqual(ids[f], a["Op."], f"{a['Fila']} se controla antes de ocurrir")
                usadas.add(f)
        self.assertEqual(usadas, set(ids), "hay controles que no responden a ninguna falla")

    def test_clase_critica(self):
        clase = {str(x["N.º"]): x["Clase"] or "" for x in CAR}
        for p in PLAN:
            ns = {clase[n] for n in lista(p["N.º"])}
            self.assertEqual(p["Clase"] or "", "C" if "C" in ns else "P" if "P" in ns else "", p["Fila"])
        for a in AMFE:
            if a["S"] >= 9:
                for n in re.findall(r"^(\d+)\.", a["Característica"], re.M):
                    self.assertIn(clase[n], ("C", "P"), f"severidad {a['S']} sin marcar en {a['Fila']}")

    def test_prioridades_con_respuesta(self):
        for a in AMFE:
            if a["Prioridad"] == "Baja":
                self.assertIn("No hace falta", a["Acción o justificación"])
            else:
                self.assertTrue(a["Responsable"] and a["Estado"], a["Fila"])
                self.assertEqual(a["Estado"] == "Justificada", a["Acción o justificación"].startswith("Justificación"), a["Fila"])
            self.assertLessEqual((a["O final"], a["D final"]), (a["O"], a["D"]))
            self.assertNotEqual(a["Prioridad final"], "Alta", a["Fila"])

    def test_portada_cuenta_las_acciones(self):
        abiertas = sum(a["Estado"] == "Abierta" for a in AMFE)
        texto = " ".join(str(x) for f in valores["PSW"].iter_rows(values_only=True) for x in f if x)
        self.assertIn(f"Cerrar las {abiertas} acciones abiertas", texto)
        self.assertIn("SIN FIRMA", texto)

    def test_plano_contra_caracteristicas(self):
        """El texto del plano original contiene las especificaciones que se usan."""
        svg = BASE / "plano" / "plano-biela-ecoboost.pdf"
        try:
            import pymupdf
        except ImportError:
            self.skipTest("falta pymupdf")
        plano = "".join(p.get_text() for p in pymupdf.open(svg)).replace("\n", " ")
        for t in ("44 H6 (+0,016 / 0)", "20,015 ±0,005", "0,005", "0,05 A", "0,02 A", "0,03 A", "21 (−0,05 / −0,10)", "19 ±0,1", "7,3 ±0,1", "Ra 0,4", "42CrMo4"):
            self.assertIn(t, plano)


class Calculos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = simular.simular()

    def celda(self, hoja, rotulo, columna):
        ws = valores[hoja]
        f = next(f for f in range(7, 22) if ws.cell(f, 1).value == rotulo)
        return ws.cell(f, columna).value

    def test_datos_guardados(self):
        def leer(nombre):
            with open(BASE / "datos" / nombre, encoding="utf-8") as f:
                return [float(r["um_sobre_44mm_SIMULADO"]) for r in csv.DictReader(f)]
        np.testing.assert_allclose(leer("medicion.csv"), self.d["medicion"].ravel())
        np.testing.assert_allclose(leer("anillo-patron.csv"), self.d["anillo"])
        np.testing.assert_allclose(leer("capacidad-1.csv"), self.d["uno"].ravel())
        dos = np.stack([self.d["dos"][1], self.d["dos"][2]], axis=2)
        np.testing.assert_allclose(leer("capacidad-2.csv"), dos.ravel())

    def test_capacidad_excel_igual_a_python(self):
        casos = [("Capacidad 1", 5, self.d["uno"]), ("Capacidad 2", 5, self.d["dos"][1]), ("Capacidad 2", 7, self.d["dos"][2])]
        for hoja, col, x in casos:
            r = e.capacidad(x, 0, 16)
            for rotulo, clave in (("Media, µm", "media"), ("Desvío entre piezas seguidas", "dentro"), ("Desvío total", "total"), ("Cp", "cp"), ("Cpk", "cpk"),
                                  ("Pp", "pp"), ("Ppk", "ppk"), ("Ppk: desde (95%)", "ppk_bajo"), ("Ppk: hasta (95%)", "ppk_alto"), ("Piezas fuera de tolerancia", "fuera")):
                self.assertAlmostEqual(self.celda(hoja, rotulo, col), r[clave], 9, f"{hoja} {rotulo}")
            self.assertEqual(self.celda(hoja, "Muestras con señal", col), len(r["senales"]), hoja)

    def test_medicion_excel_igual_a_python(self):
        ws = valores["Medición"]
        sigma = min(e.capacidad(self.d["dos"][h], 0, 16)["total"] for h in (1, 2))
        r = e.medicion(self.d["medicion"], 16, sigma)
        for ref, clave in (("B13", "p_interaccion"), ("L9", "repetibilidad"), ("L10", "reproducibilidad"), ("L11", "grr"), ("L12", "pieza"),
                           ("M11", "pct_tolerancia"), ("N11", "pct_proceso"), ("L13", "categorias"), ("N13", "categorias_proceso")):
            self.assertAlmostEqual(ws[ref].value, r[clave], 8, clave)
        s = e.sesgo(self.d["anillo"], 8.0)
        f = next(f for f in range(40, 60) if ws.cell(f, 1).value == "Sesgo, µm")
        for i, clave in enumerate(("sesgo", "bajo", "alto")):
            self.assertAlmostEqual(ws.cell(f + i, 2).value, s[clave], 9, clave)

    def test_medicion_contra_otro_metodo(self):
        """El error combinado sale igual como residuo de un ajuste lineal pieza + operario."""
        x = self.d["medicion"]
        p, o, k = x.shape
        i, j, _ = np.indices(x.shape)
        X = np.column_stack([(i.ravel() == a) for a in range(p)] + [(j.ravel() == b) for b in range(1, o)]).astype(float)
        _, resto, _, _ = np.linalg.lstsq(X, x.ravel(), rcond=None)
        self.assertAlmostEqual(math.sqrt(resto[0] / (x.size - p - o + 1)), e.medicion(x, 16)["repetibilidad"], 9)

    def test_metodo_encuentra_lo_que_se_puso(self):
        """Con muchos datos, el estudio de medición recupera los desvíos verdaderos."""
        rng = np.random.default_rng(1)
        x = rng.normal(8, 2.0, (400, 1, 1)) + rng.normal(0, 0.5, (1, 200, 1)) + rng.normal(0, 0.3, (400, 200, 2))
        r = e.medicion(x, 16)
        self.assertAlmostEqual(r["repetibilidad"], 0.3, delta=0.01)
        self.assertAlmostEqual(r["reproducibilidad"], 0.5, delta=0.08)
        self.assertAlmostEqual(r["pieza"], 2.0, delta=0.2)

    def test_capacidad_a_mano(self):
        """Caso chico con cuenta a mano: medias 8, rangos 4, constantes de n = 4."""
        x = np.tile([6.0, 7.0, 9.0, 10.0], (25, 1))
        r = e.capacidad(x, 0, 16)
        self.assertAlmostEqual(r["cp"], 16 / (6 * 4 / 2.059))
        self.assertAlmostEqual(r["ppk"], 8 / (3 * math.sqrt(250 / 99)))
        self.assertAlmostEqual(r["lcs_x"], 8 + 0.729 * 4)
        self.assertEqual(r["senales"], [])

    def test_constantes_de_las_cartas(self):
        for n, k in e.CARTAS.items():
            f = lambda q: 1 - stats.norm.cdf(q) ** n - stats.norm.sf(q) ** n
            d2 = np.trapezoid(f(np.linspace(-9, 9, 20001)), dx=18 / 20000)
            self.assertAlmostEqual(k["d2"], d2, 3)
            self.assertAlmostEqual(k["A2"], 3 / (d2 * math.sqrt(n)), 3)

    def test_senales(self):
        m = np.full(12, 8.0)
        plano = np.zeros(12)
        m[3] = 12
        self.assertEqual(e.senales(m, plano, 8, 5, 11, 9), [4])
        self.assertEqual(e.senales(np.full(9, 8.5), np.zeros(9), 8, 5, 11, 9), [8, 9])
        self.assertEqual(e.senales([8.5, 7.1, 7.4, 7.7, 8.1, 8.4, 8.6], np.zeros(7), 8, 5, 11, 9), [7])

    def test_correccion_sale_del_primer_estudio(self):
        ws = valores["Capacidad 1"]
        self.assertAlmostEqual(ws["G23"].value, self.d["correccion"][1])
        self.assertAlmostEqual(ws["J23"].value, self.d["correccion"][2])

    def test_cuentas_del_cambio(self):
        self.assertAlmostEqual(0.75 * 830 * 28.9 / 1000, 18.0, 1)
        self.assertAlmostEqual(0.2 * 0.007 * 18000, 25, delta=0.5)
        self.assertAlmostEqual(55.4 / 2 - 8.5 / 2 - 44 / 2, 1.45)
        self.assertAlmostEqual(137e3 * 11.5e-6, 1.6, 1)


class Presentacion(unittest.TestCase):
    def test_todas_las_hojas_avisan(self):
        for ws in valores:
            self.assertIn("EJERCICIO DE ESTUDIO", ws["A2"].value, ws.title)
            self.assertIn("SIMULADO", ws.oddFooter.left.text, ws.title)
        for h in ("Medición", "Capacidad 1", "Capacidad 2"):
            self.assertIn("SIMULADAS", valores[h]["A3"].value)

    def test_sin_errores_de_formula(self):
        for ws in formulas:
            for fila in ws.iter_rows():
                for x in fila:
                    if isinstance(x.value, str) and x.value.startswith("="):
                        v = valores[ws.title][x.coordinate].value
                        self.assertFalse(isinstance(v, str) and v.startswith("#"), f"{ws.title}!{x.coordinate}: {v}")

    def test_caracteristicas_md_igual_al_libro(self):
        filas = re.findall(r"^\| (\d+) \| ([^|]+?) \| ([^|]+?) \| ([^|]*?) \| ([^|]+?) \|$", (BASE / "caracteristicas.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual([(int(n), a, b, k, lim) for n, a, b, k, lim in filas],
                         [(x["N.º"], x["Característica"], x["Especificación"], x["Clase"] or "", x["Límites"]) for x in CAR])


if __name__ == "__main__":
    unittest.main(verbosity=1)
