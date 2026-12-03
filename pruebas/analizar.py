"""Resume los resultados de las pruebas y dibuja la gráfica de escalabilidad.

Lee resultados_gecode.csv (y resultados_chuffed.csv si existe), calcula la
mediana del tiempo del solver para cada tamaño de las series F (crece M) y
G (crece N), y guarda la figura en figuras/escalabilidad.pdf y .png.

Uso (desde la carpeta pruebas/, después de correr_pruebas.py):
    python analizar.py
"""

import csv
import os
import re
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CARPETA = os.path.dirname(os.path.abspath(__file__))
COLORES = {"gecode": "#257de0", "chuffed": "#f47230"}
NOMBRES = {"gecode": "Gecode", "chuffed": "Chuffed"}


def leer(solver):
    ruta = os.path.join(CARPETA, f"resultados_{solver}.csv")
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def serie(filas, prefijo, campo):
    """Agrupa los casos de una serie por tamaño: {tamaño: [tiempos]}."""
    grupos = {}
    for fila in filas:
        if not fila["caso"].startswith(prefijo) or not fila["tiempo_solver_s"]:
            continue
        tamano = int(fila[campo])
        grupos.setdefault(tamano, []).append(max(float(fila["tiempo_solver_s"]), 1e-4))
    return dict(sorted(grupos.items()))


def main():
    datos = {s: leer(s) for s in ("gecode", "chuffed")}
    datos = {s: filas for s, filas in datos.items() if filas}

    # --- Resumen en texto ---------------------------------------------
    for solver, filas in datos.items():
        print(f"=== {NOMBRES[solver]} ===")
        for prefijo, campo, texto in (("G_", "N", "N (M = 30)"), ("F_", "M", "M (N = 200)")):
            print(f"  Tiempo mediano según {texto}:")
            for tamano, tiempos in serie(filas, prefijo, campo).items():
                print(f"    {tamano:>5d}: mediana {median(tiempos):8.4f} s  "
                      f"(mín {min(tiempos):.4f}, máx {max(tiempos):.4f})")
        otros = [f for f in filas if not re.match(r"[FG]_", f["caso"])]
        print("  Otros casos:")
        for f in otros:
            print(f"    {f['caso']:28s} {f['estado']:13s} {f['tiempo_solver_s']} s")

    # --- Figura -------------------------------------------------------
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, ejes = plt.subplots(1, 2, figsize=(7.0, 2.6))
    paneles = (("G_", "N", "N (lado del Valle), M = 30"),
               ("F_", "M", "M (número de ciudades), N = 200"))

    for eje, (prefijo, campo, etiqueta) in zip(ejes, paneles):
        for solver, filas in datos.items():
            grupos = serie(filas, prefijo, campo)
            if not grupos:
                continue
            xs = list(grupos)
            # Puntos: cada réplica. Línea: la mediana.
            for x, tiempos in grupos.items():
                eje.scatter([x] * len(tiempos), tiempos, s=12, color=COLORES[solver],
                            alpha=0.35, linewidths=0)
            eje.plot(xs, [median(t) for t in grupos.values()], marker="o", markersize=4,
                     linewidth=2, color=COLORES[solver], label=NOMBRES[solver])
        eje.set_xscale("log")
        eje.set_yscale("log")
        eje.set_xlabel(etiqueta)
        eje.set_ylabel("Tiempo del solver (s)")
        eje.grid(True, which="major", color="#e5e5e5", linewidth=0.6)
        eje.tick_params(colors="#444444")

    ejes[0].legend(frameon=False, loc="upper left")
    fig.tight_layout()
    os.makedirs(os.path.join(CARPETA, "figuras"), exist_ok=True)
    for extension in ("pdf", "png"):
        fig.savefig(os.path.join(CARPETA, "figuras", f"escalabilidad.{extension}"), dpi=200)
    print("\nFigura guardada en figuras/escalabilidad.pdf y .png")

    # El informe usa la figura en su propia carpeta.
    carpeta_informe = os.path.join(CARPETA, "..", "informe")
    if os.path.isdir(carpeta_informe):
        fig.savefig(os.path.join(carpeta_informe, "escalabilidad.pdf"))
        print("Copia guardada en informe/escalabilidad.pdf")


if __name__ == "__main__":
    main()
