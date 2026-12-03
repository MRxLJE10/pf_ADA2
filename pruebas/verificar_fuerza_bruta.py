"""Comprueba los resultados de MiniZinc probando TODAS las posiciones del Valle.

Este script NO es parte de la aplicación (la GUI nunca muestra la solución).
Solo sirve para el análisis de pruebas:
  1. Recorre las (N+1)^2 intersecciones, descarta las que tienen ciudad y
     calcula dmax, dmin y el objetivo 2N(dmax - dmin) + dmax en cada una.
  2. Confirma que el valor que dio MiniZinc es el mínimo real.
  3. Cuenta cuántas posiciones empatan en el óptimo (por qué MiniZinc da
     un punto y no otro).
  4. Compara con otros criterios posibles de "equidad".

Usa numpy para calcular todas las posiciones de una vez (una matriz por ciudad).
Uso (desde la carpeta pruebas/, después de correr_pruebas.py):
    python verificar_fuerza_bruta.py
"""

import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from entrada import leer_entrada  # noqa: E402

CARPETA = os.path.dirname(os.path.abspath(__file__))


def evaluar_todo(N, ciudades):
    """Devuelve matrices dmax, dmin, suma y libre, de tamaño (N+1) x (N+1)."""
    eje = np.arange(N + 1, dtype=np.int32)
    gx, gy = np.meshgrid(eje, eje, indexing="ij")  # gx[i, j] = i, gy[i, j] = j
    dmax = np.zeros((N + 1, N + 1), dtype=np.int32)
    dmin = np.full((N + 1, N + 1), 2 * N + 1, dtype=np.int32)
    suma = np.zeros((N + 1, N + 1), dtype=np.int64)
    for _, x, y in ciudades:
        d = np.abs(gx - x) + np.abs(gy - y)
        np.maximum(dmax, d, out=dmax)
        np.minimum(dmin, d, out=dmin)
        suma += d
    libre = dmin >= 1  # el concierto no puede estar dentro de una ciudad
    return dmax, dmin, suma, libre


def mejor(valor, libre):
    """Mínimo de 'valor' en las posiciones libres, y cuántas lo alcanzan."""
    v = np.where(libre, valor, np.iinfo(np.int64).max)
    minimo = v.min()
    return minimo, int((v == minimo).sum()), np.argwhere(v == minimo)


def describir(pos, dmax, dmin):
    x, y = pos
    return f"({x},{y})", int(dmax[x, y]), int(dmin[x, y])


def main():
    with open(os.path.join(CARPETA, "resultados_gecode.csv"), encoding="utf-8") as f:
        minizinc = {fila["caso"]: fila for fila in csv.DictReader(f)}

    filas = []
    carpeta_entradas = os.path.join(CARPETA, "entradas")
    for archivo in sorted(os.listdir(carpeta_entradas)):
        if not archivo.endswith(".txt"):
            continue
        caso = archivo[:-4]
        with open(os.path.join(carpeta_entradas, archivo), encoding="utf-8") as f:
            N, ciudades = leer_entrada(f.read())

        dmax, dmin, suma, libre = evaluar_todo(N, ciudades)
        fila = {"caso": caso, "N": N, "M": len(ciudades)}

        if not libre.any():
            fila.update(objetivo_bf="UNSAT", coincide="SI" if minizinc[caso]["estado"] == "UNSAT" else "NO")
            filas.append(fila)
            print(f"{caso:28s} sin posiciones libres (UNSAT)  coincide={fila['coincide']}")
            continue

        objetivo = 2 * N * (dmax.astype(np.int64) - dmin) + dmax
        valor, empates, posiciones = mejor(objetivo, libre)
        fila["objetivo_bf"] = int(valor)
        fila["empates"] = empates
        fila["coincide"] = "SI" if str(valor) == minizinc[caso]["objetivo"] else "NO"

        # Criterio 1: solo minimizar dmax (el más lejano queda lo más cerca posible).
        _, _, pos = mejor(dmax.astype(np.int64), libre)
        fila["minimax_pos"], fila["minimax_dmax"], fila["minimax_dmin"] = describir(pos[0], dmax, dmin)

        # Criterio 2: solo minimizar la suma de distancias (mediana).
        _, _, pos = mejor(suma, libre)
        fila["suma_pos"], fila["suma_dmax"], fila["suma_dmin"] = describir(pos[0], dmax, dmin)

        # Criterio 3: solo disparidad, sin desempatar por dmax.
        # Se reporta el PEOR punto que este criterio aceptaría como óptimo.
        disp = (dmax - dmin).astype(np.int64)
        _, empates_disp, pos = mejor(disp, libre)
        peor = max(pos, key=lambda p: dmax[p[0], p[1]])
        fila["solo_disp_empates"] = empates_disp
        fila["solo_disp_peor_pos"], fila["solo_disp_peor_dmax"], _ = describir(peor, dmax, dmin)

        filas.append(fila)
        print(f"{caso:28s} objetivo={valor:<8d} empates={empates:<4d} coincide={fila['coincide']}  "
              f"minimax={fila['minimax_pos']} d=[{fila['minimax_dmin']},{fila['minimax_dmax']}]  "
              f"suma={fila['suma_pos']} d=[{fila['suma_dmin']},{fila['suma_dmax']}]  "
              f"solo_disp: {empates_disp} pos, peor dmax={fila['solo_disp_peor_dmax']}")

    campos = []
    for fila in filas:
        for k in fila:
            if k not in campos:
                campos.append(k)
    with open(os.path.join(CARPETA, "verificacion.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)
    print("\nVerificación guardada en verificacion.csv")


if __name__ == "__main__":
    main()
