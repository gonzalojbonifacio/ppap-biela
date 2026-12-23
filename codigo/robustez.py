"""¿Las conclusiones dependen de la suerte de una semilla?

Repite el ejercicio completo 2.000 veces con otras semillas y cuenta cuántas
veces se llega a la misma conclusión.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import estadistica as e
from contenido import LEI, LES
from simular import simular

VECES = 2000


def tramo(semillas):
    filas = []
    for s in semillas:
        d = simular(s)
        uno = e.capacidad(d["uno"], LEI, LES)
        dos = [e.capacidad(d["dos"][h], LEI, LES) for h in (1, 2)]
        juntas = np.concatenate([d["dos"][h].ravel() for h in (1, 2)])
        ppk_juntas = min(LES - juntas.mean(), juntas.mean() - LEI) / (3 * juntas.std(ddof=1))
        filas.append((e.medicion(d["medicion"], LES - LEI)["pct_tolerancia"], uno["ppk"], uno["pp"], not uno["senales"],
                      min(x["ppk"] for x in dos), ppk_juntas, min(x["ppk_bajo"] for x in dos),
                      not any(x["senales"] for x in dos)))
    return np.array(filas, dtype=float)


def repetir(veces=VECES):
    """Reparte las semillas entre varios procesos, sin ocupar toda la computadora."""
    procesos = min(4, max(1, (os.cpu_count() or 2) // 2))
    partes = [range(i + 1, veces + 1, procesos) for i in range(procesos)]
    with ProcessPoolExecutor(procesos) as grupo:
        return np.vstack(list(grupo.map(tramo, partes)))


def resumen(f):
    pct = lambda c: f"{100 * np.mean(c):.1f}%"
    return {
        "Medición por debajo de 10% de la tolerancia": pct(f[:, 0] < 0.10),
        "Estudio 1 por debajo de 1,33": pct(f[:, 1] < 1.33),
        "Estudio 1 no llega a 1,33 ni centrado (Pp)": pct(f[:, 2] < 1.33),
        "Estudio 1 sin ninguna señal en la carta": pct(f[:, 3]),
        "Estudio 2: los dos husillos en 1,67 o más": pct(f[:, 4] >= 1.67),
        "Estudio 2: los husillos juntos en 1,67 o más": pct(f[:, 5] >= 1.67),
        "Estudio 2: límite inferior de los dos husillos en 1,67 o más": pct(f[:, 6] >= 1.67),
        "Estudio 2 sin ninguna señal en las dos cartas": pct(f[:, 7]),
    }


if __name__ == "__main__":
    for k, x in resumen(repetir()).items():
        print(f"{x:>7}  {k}")
