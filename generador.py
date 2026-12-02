

def _cadena_mzn(texto):
    """Escapa un texto para usarlo entre comillas dobles en MiniZinc."""
    return '"' + texto.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _lista(valores):
    return "[" + ", ".join(str(v) for v in valores) + "]"


# Cuerpo de modelo.mzn: desde la sección de ubicación del concierto hasta el output.
CUERPO_MODELO = r"""
% Ubicación del concierto
var 0..N: cx;
var 0..N: cy;

% Distancia Manhattan del concierto a cada ciudad
array[1..M] of var 0..2*N: d =
    [abs(cx - X[i]) + abs(cy - Y[i]) | i in 1..M];

% El concierto no puede estar dentro de una ciudad (distancia 0)
constraint forall(i in 1..M)(d[i] >= 1);

% Distancia mínima y máxima a las ciudades
var 0..2*N: dmax = max(d);
var 0..2*N: dmin = min(d);

% Objetivo: primero minimizar la disparidad (dmax - dmin),
% y después la distancia máxima. El factor 2*N hace que
% la disparidad siempre pese más que dmax.
solve minimize 2*N*(dmax - dmin) + dmax;

output ["Concierto en (", show(cx), ", ", show(cy), ")\n",
        "Distancia maxima: ", show(dmax),
        ", minima: ", show(dmin), "\n"]
    ++ [nombres[i] ++ ": " ++ show(d[i]) ++ "\n" | i in 1..M];
"""


def generar_mzn(N, ciudades):
    """Devuelve el texto completo de un archivo .mzn.

    N: tamaño del cuadrado del Valle.
    ciudades: lista de tuplas (nombre, x, y), como la que devuelve leer_entrada.
    """
    M = len(ciudades)
    nombres = [c[0] for c in ciudades]
    X = [c[1] for c in ciudades]
    Y = [c[2] for c in ciudades]

    cabecera = (
        "% Generado a partir de la entrada del concierto de Benito-Bad.\n"
        f"int: N = {N};\n"
        f"int: M = {M};\n"
        f"array[1..M] of int: X = {_lista(X)};\n"
        f"array[1..M] of int: Y = {_lista(Y)};\n"
        f"array[1..M] of string: nombres = "
        f"[{', '.join(_cadena_mzn(n) for n in nombres)}];\n"
    )
    return cabecera + CUERPO_MODELO