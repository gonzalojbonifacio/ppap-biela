"""Cálculos de los estudios de medición y de capacidad.

Las fórmulas son las habituales (ANOVA cruzado, X̄-R, Cpk y Ppk). El libro de
Excel las repite con fórmulas propias y pruebas.py compara los dos resultados.
"""
import math

import numpy as np
from scipy import stats

# Constantes de las cartas X̄-R según el tamaño de la muestra.
CARTAS = {
    4: dict(d2=2.059, A2=0.729, D3=0.0, D4=2.282),
    5: dict(d2=2.326, A2=0.577, D3=0.0, D4=2.114),
}


def medicion(x, tolerancia, sigma_proceso=None):
    """Repetibilidad y reproducibilidad por ANOVA. x[pieza, operario, repetición].

    Si la interacción pieza × operario no es significativa (p > 0,25) se suma a
    la repetibilidad.
    """
    p, o, r = x.shape
    media = x.mean()
    ss_pieza = o * r * ((x.mean(axis=(1, 2)) - media) ** 2).sum()
    ss_oper = p * r * ((x.mean(axis=(0, 2)) - media) ** 2).sum()
    ss_celda = r * ((x.mean(axis=2) - media) ** 2).sum()
    ss_total = ((x - media) ** 2).sum()
    ss_inter = ss_celda - ss_pieza - ss_oper
    ss_rep = ss_total - ss_celda
    gl_i, gl_r = (p - 1) * (o - 1), p * o * (r - 1)
    ms_p, ms_o, ms_i, ms_r = ss_pieza / (p - 1), ss_oper / (o - 1), ss_inter / gl_i, ss_rep / gl_r
    p_inter = float(stats.f.sf(ms_i / ms_r, gl_i, gl_r))
    if p_inter > 0.25:
        ms_e = (ss_inter + ss_rep) / (gl_i + gl_r)
        v_rep, v_inter = ms_e, 0.0
        v_oper = max(0.0, (ms_o - ms_e) / (p * r))
        v_pieza = max(0.0, (ms_p - ms_e) / (o * r))
    else:
        v_rep = ms_r
        v_inter = max(0.0, (ms_i - ms_r) / r)
        v_oper = max(0.0, (ms_o - ms_i) / (p * r))
        v_pieza = max(0.0, (ms_p - ms_i) / (o * r))
    grr = math.sqrt(v_rep + v_oper + v_inter)
    pieza = math.sqrt(v_pieza)
    res = dict(p_interaccion=p_inter, repetibilidad=math.sqrt(v_rep), reproducibilidad=math.sqrt(v_oper + v_inter),
               grr=grr, pieza=pieza, pct_tolerancia=6 * grr / tolerancia, pct_estudio=grr / math.hypot(grr, pieza),
               categorias=int(math.sqrt(2) * pieza / grr))
    if sigma_proceso:
        # La variación del proceso ya incluye el error de medición.
        real = math.sqrt(max(0.0, sigma_proceso ** 2 - grr ** 2))
        res.update(pct_proceso=grr / sigma_proceso, categorias_proceso=int(math.sqrt(2) * real / grr))
    return res


def sesgo(lecturas, referencia):
    """Diferencia media contra el patrón, con su intervalo de 95%."""
    x = np.asarray(lecturas)
    b, ee = x.mean() - referencia, x.std(ddof=1) / math.sqrt(len(x))
    t = stats.t.ppf(0.975, len(x) - 1)
    return dict(sesgo=b, bajo=b - t * ee, alto=b + t * ee, p=float(2 * stats.t.sf(abs(b / ee), len(x) - 1)))


def intervalo(ppk, n, confianza=0.95):
    """Intervalo aproximado de un índice de capacidad (Bissell)."""
    z = stats.norm.ppf(0.5 + confianza / 2)
    e = z * math.sqrt(1 / (9 * n) + ppk ** 2 / (2 * (n - 1)))
    return ppk - e, ppk + e


def capacidad(x, lei, les):
    """Índices de un estudio X̄-R. x[muestra, pieza]."""
    n = x.shape[1]
    k = CARTAS[n]
    medias, rangos = x.mean(axis=1), x.max(axis=1) - x.min(axis=1)
    media, rmedio = x.mean(), rangos.mean()
    dentro, total = rmedio / k["d2"], x.std(ddof=1)
    indice = lambda s: min(les - media, media - lei) / (3 * s)
    ppk = indice(total)
    bajo, alto = intervalo(ppk, x.size)
    return dict(n=x.size, media=media, rmedio=rmedio, dentro=dentro, total=total,
                cp=(les - lei) / (6 * dentro), cpk=indice(dentro), pp=(les - lei) / (6 * total), ppk=ppk,
                ppk_bajo=bajo, ppk_alto=alto,
                lcs_x=media + k["A2"] * rmedio, lci_x=media - k["A2"] * rmedio, lcs_r=k["D4"] * rmedio, lci_r=k["D3"] * rmedio,
                senales=senales(medias, rangos, media, media - k["A2"] * rmedio, media + k["A2"] * rmedio, k["D4"] * rmedio),
                fuera=int(((x < lei) | (x > les)).sum()))


def normalidad(x):
    """p de Shapiro-Wilk. Por debajo de 0,05 los datos no parecen normales."""
    return float(stats.shapiro(np.ravel(x)).pvalue)


def senales(medias, rangos, centro, bajo, alto, alto_r):
    """Muestras con señal: punto fuera de límites, 8 de un lado o 6 en tendencia.

    Las rachas se marcan en su último punto. Devuelve los números de muestra.
    """
    m, r = np.asarray(medias), np.asarray(rangos)
    lado, sube = np.sign(m - centro), np.sign(np.diff(m))
    marcadas = []
    for i in range(len(m)):
        fuera = m[i] > alto or m[i] < bajo or r[i] > alto_r
        racha = i >= 7 and abs(lado[i - 7:i + 1].sum()) == 8
        tendencia = i >= 5 and abs(sube[i - 5:i].sum()) == 5
        if fuera or racha or tendencia:
            marcadas.append(i + 1)
    return marcadas
