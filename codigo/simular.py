"""Genera las mediciones SIMULADAS de los estudios y las guarda en ../datos."""
import csv
from pathlib import Path

import numpy as np

import verdad as v
from contenido import CENTRO, PIEZAS_CORRIDA, segundos_por_pieza

DATOS = Path(__file__).resolve().parent.parent / "datos"
BLOQUE = 12     # cada 12 piezas se toma una muestra: 25 muestras en 300 piezas


def redondear(x):
    return np.round(np.asarray(x) / v.RESOLUCION) * v.RESOLUCION


def corrida(rng, centros, operario=0.0):
    """Diámetro medido de las 300 piezas. Impares: husillo 1. Pares: husillo 2."""
    pieza = np.arange(1, PIEZAS_CORRIDA + 1)
    husillo = np.where(pieza % 2 == 1, 1, 2)
    centro = np.where(husillo == 1, centros[1], centros[2])
    bloque = np.repeat(rng.normal(0, v.ENTRE_BLOQUES, PIEZAS_CORRIDA // BLOQUE), BLOQUE)
    real = centro + bloque + rng.normal(0, v.ENTRE_PIEZAS, PIEZAS_CORRIDA)
    return pieza, husillo, real, redondear(real + v.SESGO + operario + rng.normal(0, v.REPETIBILIDAD, PIEZAS_CORRIDA))


def simular(semilla=v.SEMILLA):
    """Devuelve todos los datos de una realización completa del ejercicio."""
    r_op, r_med, r_ses, r_1, r_2 = (np.random.default_rng(s) for s in np.random.SeedSequence(semilla).spawn(5))
    operarios = r_op.normal(0, v.ENTRE_OPERARIOS, 3)

    # Estudio 1: 25 muestras de 5 piezas seguidas.
    pieza, husillo, real, medida = corrida(r_1, v.HUSILLO, operarios[0])
    toma = lambda x, n: x.reshape(-1, BLOQUE)[:, :n]
    uno = toma(medida, 5)
    h_uno = toma(husillo, 5)

    # Medición: 10 piezas al azar de esa corrida, 3 operarios, 3 repeticiones.
    elegidas = np.sort(r_med.choice(PIEZAS_CORRIDA, 10, replace=False))
    med = redondear(real[elegidas][:, None, None] + v.SESGO + operarios[None, :, None]
                    + r_med.normal(0, v.REPETIBILIDAD, (10, 3, 3)))
    anillo = redondear(v.ANILLO + v.SESGO + operarios[0] + r_ses.normal(0, v.REPETIBILIDAD, 25))

    # La corrección sale de los datos del estudio 1, no de los valores verdaderos.
    correccion = {h: round((CENTRO - uno[h_uno == h].mean()) / v.PASO_CORRECCION) * v.PASO_CORRECCION for h in (1, 2)}
    centros = {h: v.HUSILLO[h] + correccion[h] for h in (1, 2)}

    # Estudio 2: en cada bloque, 4 piezas seguidas de cada husillo.
    _, h2, _, medida2 = corrida(r_2, centros, operarios[0])
    dos = {h: medida2[h2 == h].reshape(-1, BLOQUE // 2)[:, :4] for h in (1, 2)}
    return dict(uno=uno, h_uno=h_uno, medicion=med, piezas=elegidas + 1, anillo=anillo, correccion=correccion, dos=dos)


def guardar(d):
    DATOS.mkdir(exist_ok=True)
    seg = segundos_por_pieza()
    minuto = lambda pieza: f"{(pieza - 1) * seg / 60:.1f}"

    def escribir(nombre, cabecera, filas):
        with open(DATOS / nombre, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([cabecera, *filas])

    escribir("medicion.csv", ["pieza", "operario", "repeticion", "um_sobre_44mm_SIMULADO"],
             [(d["piezas"][i], "ABC"[j], k + 1, f"{d['medicion'][i, j, k]:.1f}")
              for i in range(10) for j in range(3) for k in range(3)])
    escribir("anillo-patron.csv", ["lectura", "um_sobre_44mm_SIMULADO"], [(i + 1, f"{x:.1f}") for i, x in enumerate(d["anillo"])])
    escribir("capacidad-1.csv", ["muestra", "pieza", "minuto", "husillo", "operario", "um_sobre_44mm_SIMULADO"],
             [(m + 1, m * BLOQUE + i + 1, minuto(m * BLOQUE + i + 1), d["h_uno"][m, i], "A", f"{d['uno'][m, i]:.1f}")
              for m in range(25) for i in range(5)])
    escribir("capacidad-2.csv", ["muestra", "pieza", "minuto", "husillo", "operario", "um_sobre_44mm_SIMULADO"],
             [(m + 1, m * BLOQUE + 2 * i + h, minuto(m * BLOQUE + 2 * i + h), h, "A", f"{d['dos'][h][m, i]:.1f}")
              for m in range(25) for i in range(4) for h in (1, 2)])


if __name__ == "__main__":
    guardar(simular())
    print("Datos simulados en", DATOS)
