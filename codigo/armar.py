"""Rehace todo: datos simulados, figura, libro de Excel, PDF y pruebas.

Uso:  python armar.py      (necesita Excel instalado y el libro cerrado)
"""
import subprocess
import sys
from pathlib import Path

import figura
import libro
import simular

AQUI = Path(__file__).resolve().parent


def main():
    d = simular.simular()
    simular.guardar(d)
    figura.dibujar()
    try:
        ruta = libro.crear(d)
    except PermissionError:
        sys.exit("Cierra PPAP-biela.xlsx en Excel y vuelve a correr armar.py.")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(AQUI / "recalcular.ps1"),
                    "-Libro", str(ruta), "-Pdf", str(ruta.with_suffix(".pdf"))], check=True)
    sys.exit(subprocess.run([sys.executable, str(AQUI / "pruebas.py")]).returncode)


if __name__ == "__main__":
    main()
