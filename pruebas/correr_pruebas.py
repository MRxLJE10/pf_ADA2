"""Corre todos los casos de prueba en MiniZinc y guarda los resultados.

Para cada archivo de entradas/ hace lo mismo que la GUI:
  1. lee la entrada con leer_entrada() (entrada.py),
  2. genera el .mzn completo con generar_mzn() (generador.py),
  3. lo ejecuta con la línea de comandos de MiniZinc y lee la salida.

Guarda una fila por caso en resultados.csv: posición del concierto,
distancia máxima y mínima, disparidad, valor objetivo, si MiniZinc
demostró el óptimo y los tiempos.

Requiere que el comando `minizinc` esté en el PATH.
Uso (desde la carpeta pruebas/):
    python correr_pruebas.py              # usa Gecode
    python correr_pruebas.py chuffed      # usa otro solver
    python correr_pruebas.py gecode 60    # cambia el límite de tiempo (segundos)
"""

import csv
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from entrada import leer_entrada  # noqa: E402
from generador import generar_mzn  # noqa: E402

CARPETA = os.path.dirname(os.path.abspath(__file__))
LIMITE_SEGUNDOS = 300


def correr_caso(ruta_entrada, solver, limite):
    with open(ruta_entrada, encoding="utf-8") as f:
        N, ciudades = leer_entrada(f.read())

    # El mismo código que la GUI muestra en su campo de salida.
    os.makedirs(os.path.join(CARPETA, "generados"), exist_ok=True)
    nombre = os.path.splitext(os.path.basename(ruta_entrada))[0]
    ruta_mzn = os.path.join(CARPETA, "generados", nombre + ".mzn")
    with open(ruta_mzn, "w", encoding="utf-8") as f:
        f.write(generar_mzn(N, ciudades))

    inicio = time.perf_counter()
    proceso = subprocess.run(
        ["minizinc", "--solver", solver, "--statistics",
         "--time-limit", str(limite * 1000), ruta_mzn],
        capture_output=True, text=True,
    )
    tiempo_total = time.perf_counter() - inicio
    salida = proceso.stdout

    fila = {"caso": nombre, "N": N, "M": len(ciudades), "solver": solver,
            "cx": "", "cy": "", "dmax": "", "dmin": "", "disparidad": "",
            "objetivo": "", "estado": "", "soluciones": "", "limite_s": limite,
            "tiempo_solver_s": "", "tiempo_total_s": round(tiempo_total, 3)}

    if "=====UNSATISFIABLE=====" in salida:
        fila["estado"] = "UNSAT"
    else:
        # El último bloque impreso es la mejor solución encontrada.
        posiciones = re.findall(r"Concierto en \((\d+), (\d+)\)", salida)
        distancias = re.findall(r"Distancia maxima: (\d+), minima: (\d+)", salida)
        if posiciones:
            cx, cy = map(int, posiciones[-1])
            dmax, dmin = map(int, distancias[-1])
            fila.update(cx=cx, cy=cy, dmax=dmax, dmin=dmin,
                        disparidad=dmax - dmin,
                        objetivo=2 * N * (dmax - dmin) + dmax)
            fila["estado"] = "OPTIMO" if "==========" in salida else "NO_DEMOSTRADO"
        else:
            fila["estado"] = "SIN_RESPUESTA"

    tiempo = re.findall(r"solveTime=([\d.eE+-]+)", salida)
    if tiempo:
        fila["tiempo_solver_s"] = round(float(tiempo[-1]), 4)
    soluciones = re.findall(r"%%%mzn-stat: solutions=(\d+)", salida)
    if soluciones:
        fila["soluciones"] = int(soluciones[-1])
    return fila


def main():
    solver = sys.argv[1] if len(sys.argv) > 1 else "gecode"
    limite = int(sys.argv[2]) if len(sys.argv) > 2 else LIMITE_SEGUNDOS
    carpeta_entradas = os.path.join(CARPETA, "entradas")
    filas = []
    for archivo in sorted(os.listdir(carpeta_entradas)):
        if not archivo.endswith(".txt"):
            continue
        fila = correr_caso(os.path.join(carpeta_entradas, archivo), solver, limite)
        filas.append(fila)
        print(f"{fila['caso']:28s} ({fila['cx']}, {fila['cy']})  "
              f"dmax={fila['dmax']} dmin={fila['dmin']}  {fila['estado']:13s} "
              f"solver={fila['tiempo_solver_s']}s total={fila['tiempo_total_s']}s")

    salida_csv = os.path.join(CARPETA, f"resultados_{solver}.csv")
    with open(salida_csv, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"\nResultados guardados en {salida_csv}")


if __name__ == "__main__":
    main()
