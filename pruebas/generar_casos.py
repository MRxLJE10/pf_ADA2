"""Genera los casos de prueba del concierto de Benito-Bad.

Por cada caso escribe dos archivos:
  - entradas/<nombre>.txt : la entrada en el formato del enunciado (para pegar en la GUI).
  - casos/<nombre>.dzn    : los datos para MiniZinc (se usan con ../modelo.mzn).

Los casos se pasan por leer_entrada() de entrada.py, así que también se
comprueba que todos cumplan el formato. Los casos aleatorios usan una
semilla fija para que siempre salgan iguales.

Uso (desde la carpeta pruebas/):
    python generar_casos.py
"""

import os
import random
import sys

# Para poder usar entrada.py, que está en la carpeta de arriba.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from entrada import a_dzn, leer_entrada  # noqa: E402

CARPETA = os.path.dirname(os.path.abspath(__file__))
SEMILLA = 2026


# ----------------------------------------------------------------------
# Funciones pequeñas para armar ciudades
# ----------------------------------------------------------------------
def con_nombres(posiciones, prefijo="Ciudad"):
    """Convierte [(x, y), ...] en [(nombre, x, y), ...]."""
    return [(f"{prefijo}{i + 1}", x, y) for i, (x, y) in enumerate(posiciones)]


def aleatorias(N, M, rng):
    """M posiciones distintas al azar dentro del Valle de N x N."""
    todas = set()
    while len(todas) < M:
        todas.add((rng.randint(0, N), rng.randint(0, N)))
    return sorted(todas)


def grupo(cx, cy, radio, M, N, rng):
    """M posiciones distintas cerca del punto (cx, cy)."""
    puntos = set()
    while len(puntos) < M:
        x = min(N, max(0, cx + rng.randint(-radio, radio)))
        y = min(N, max(0, cy + rng.randint(-radio, radio)))
        puntos.add((x, y))
    return sorted(puntos)


# ----------------------------------------------------------------------
# Definición de los casos: (nombre, descripción, N, ciudades)
# ----------------------------------------------------------------------
def construir_casos():
    rng = random.Random(SEMILLA)
    casos = []

    def agregar(nombre, descripcion, N, ciudades):
        casos.append((nombre, descripcion, N, ciudades))

    # --- A. Casos del enunciado ---------------------------------------
    agregar("A1_enunciado_entrada", "Entrada de ejemplo del enunciado", 12, [
        ("Palmira", 2, 3), ("Cali", 10, 2), ("Buga", 11, 0),
        ("Tulua", 0, 3), ("RioFrio", 1, 2)])
    agregar("A2_enunciado_tabla", "Cuadro 1 del enunciado", 10, [
        ("La Union", 1, 9), ("Cali", 3, 9), ("Tulua", 2, 7), ("San Pedro", 1, 4)])

    # --- B. Pocas ciudades ---------------------------------------------
    agregar("B1_una_ciudad", "Una sola ciudad en el centro", 10, [("Cali", 5, 5)])
    agregar("B2_dos_ciudades", "Dos ciudades en diagonal", 10, [
        ("Cali", 2, 2), ("Buga", 8, 8)])
    agregar("B3_cuatro_esquinas", "Una ciudad en cada esquina", 20, [
        ("SO", 0, 0), ("SE", 20, 0), ("NO", 0, 20), ("NE", 20, 20)])

    # --- C. Ciudades alineadas -----------------------------------------
    agregar("C1_alineadas_horizontal", "5 ciudades en la fila y = 10", 20,
            con_nombres([(2, 10), (6, 10), (10, 10), (14, 10), (18, 10)]))
    agregar("C2_alineadas_vertical_par", "4 ciudades en la columna x = 0", 20,
            con_nombres([(0, 2), (0, 8), (0, 12), (0, 18)]))
    agregar("C3_alineadas_diagonal", "5 ciudades en la diagonal", 20,
            con_nombres([(2, 2), (5, 5), (8, 8), (11, 11), (14, 14)]))

    # --- D. Ciudades muy cercanas --------------------------------------
    agregar("D1_cercanas_centro", "9 ciudades en un bloque de 3x3 en el centro", 30,
            con_nombres([(x, y) for x in (14, 15, 16) for y in (14, 15, 16)]))
    agregar("D2_cercanas_esquina", "4 ciudades pegadas en la esquina (0,0)", 30,
            con_nombres([(0, 0), (1, 0), (0, 1), (1, 1)]))

    # --- E. Casos raros ------------------------------------------------
    agregar("E1_centro_ocupado", "Simetría en cruz con una ciudad en el centro", 10,
            con_nombres([(5, 0), (0, 5), (10, 5), (5, 10), (5, 5)]))
    agregar("E2_un_solo_hueco", "N = 2: 8 ciudades y un único punto libre", 2,
            con_nombres([(x, y) for x in range(3) for y in range(3) if (x, y) != (0, 2)]))
    agregar("E3_sin_solucion", "N = 1 con las 4 posiciones ocupadas", 1,
            con_nombres([(0, 0), (0, 1), (1, 0), (1, 1)]))
    agregar("E4_ciudad_aislada", "10 ciudades agrupadas y una muy lejana", 40,
            con_nombres(grupo(5, 5, 3, 10, 40, rng) + [(40, 40)]))
    agregar("E5_dos_grupos", "Dos grupos en esquinas opuestas", 40,
            con_nombres(grupo(4, 4, 3, 6, 40, rng) + grupo(36, 36, 3, 6, 40, rng)))

    # Los casos aleatorios de escalabilidad se repiten 3 veces (r1, r2, r3)
    # con datos distintos, porque el tiempo depende también de los datos.
    # Cada uno tiene su propia semilla, así no cambian si se agregan casos.
    def rng_de(nombre):
        return random.Random(f"{SEMILLA}-{nombre}")

    # --- F. Escalabilidad: crece M con N fijo (N = 200) ----------------
    for M in (5, 20, 80, 160, 320):
        for r in (1, 2, 3):
            nombre = f"F_N200_M{M:03d}_r{r}"
            agregar(nombre, f"{M} ciudades al azar, N = 200", 200,
                    con_nombres(aleatorias(200, M, rng_de(nombre))))

    # --- G. Escalabilidad: crece N con M fijo (M = 30) -----------------
    for N in (20, 100, 500, 1000, 2000):
        for r in (1, 2, 3):
            nombre = f"G_N{N:04d}_M30_r{r}"
            agregar(nombre, f"30 ciudades al azar, N = {N}", N,
                    con_nombres(aleatorias(N, 30, rng_de(nombre))))

    # --- H. Caso límite ------------------------------------------------
    nombre = "H1_limite_N5000_M500"
    agregar(nombre, "500 ciudades al azar, N = 5000", 5000,
            con_nombres(aleatorias(5000, 500, rng_de(nombre))))

    return casos


def a_texto(N, ciudades):
    """Texto de entrada en el formato del enunciado."""
    lineas = [str(N), str(len(ciudades))]
    lineas += [f"{nombre} {x} {y}" for nombre, x, y in ciudades]
    return "\n".join(lineas) + "\n"


def main():
    os.makedirs(os.path.join(CARPETA, "entradas"), exist_ok=True)
    os.makedirs(os.path.join(CARPETA, "casos"), exist_ok=True)

    indice = ["nombre;N;M;descripcion"]
    for nombre, descripcion, N, ciudades in construir_casos():
        texto = a_texto(N, ciudades)
        # Se valida con el mismo lector que usa la GUI.
        N_leido, ciudades_leidas = leer_entrada(texto)

        with open(os.path.join(CARPETA, "entradas", nombre + ".txt"), "w", encoding="utf-8") as f:
            f.write(texto)
        with open(os.path.join(CARPETA, "casos", nombre + ".dzn"), "w", encoding="utf-8") as f:
            f.write(a_dzn(N_leido, ciudades_leidas))

        indice.append(f"{nombre};{N};{len(ciudades)};{descripcion}")
        print(f"{nombre:28s} N={N:<5d} M={len(ciudades):<4d} {descripcion}")

    with open(os.path.join(CARPETA, "casos.csv"), "w", encoding="utf-8") as f:
        f.write("\n".join(indice) + "\n")
    print(f"\n{len(indice) - 1} casos generados en entradas/ y casos/")


if __name__ == "__main__":
    main()
