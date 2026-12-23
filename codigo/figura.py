"""Dibuja imagenes/antes-y-despues.png con los datos simulados de los dos estudios."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import estadistica as e
from contenido import LEI, LES
from simular import simular

SALIDA = Path(__file__).resolve().parent.parent / "imagenes" / "antes-y-despues.png"
AZUL, NARANJA, TINTA, GRIS = "#257de0", "#f47230", "#191919", "#666666"


def dibujar():
    d = simular()
    uno = {h: d["uno"][d["h_uno"] == h] for h in (1, 2)}
    dos = {h: d["dos"][h].ravel() for h in (1, 2)}
    plt.rcParams.update({"font.family": "Arial", "font.size": 11, "axes.edgecolor": "#c2c2c2", "xtick.color": GRIS, "ytick.color": GRIS})
    fig, ejes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=150)
    ppk = lambda x: f"{min(LES - x.mean(), x.mean() - LEI) / (3 * x.std(ddof=1)):.2f}".replace(".", ",")
    titulos = (f"Primer estudio: Ppk {ppk(np.concatenate(list(uno.values())))}, no cumple",
               f"Segundo estudio: Ppk {ppk(dos[1])} y {ppk(dos[2])}, cumple el índice")
    for ax, datos, titulo in zip(ejes, (uno, dos), titulos):
        cajas = np.arange(LEI, LES + 2)
        ax.hist([datos[1], datos[2]], bins=cajas, stacked=True, color=[AZUL, NARANJA], edgecolor="white", linewidth=1.5,
                label=["Husillo 1", "Husillo 2"], zorder=2)
        techo = ax.get_ylim()[1] * 1.12
        for x, t, lado in ((LEI, "Mínimo", "left"), (LES, "Máximo", "right")):
            ax.axvline(x, color=TINTA, lw=1.5, ls="--", zorder=3)
            ax.text(x + (0.2 if lado == "left" else -0.2), techo * 0.97, t, ha=lado, va="top", color=GRIS, fontsize=10)
        ax.set_ylim(0, techo), ax.set_xlim(-1, 17), ax.set_xticks(range(0, 17, 2))
        ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold", color=TINTA, pad=10)
        ax.set_xlabel("Diámetro, µm por encima de 44 mm", color=GRIS), ax.set_ylabel("Piezas", color=GRIS)
        ax.grid(axis="y", color="#e7e7e7", lw=0.8, zorder=0), ax.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            ax.spines[lado].set_visible(False)
        ax.tick_params(length=0)
        ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, labelcolor=GRIS)
    fig.text(0.995, 0.01, "Datos simulados", ha="right", color=GRIS, fontsize=10)
    fig.tight_layout(w_pad=3)
    SALIDA.parent.mkdir(exist_ok=True)
    fig.savefig(SALIDA, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    dibujar()
