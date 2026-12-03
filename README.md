# Concierto de Benito-Bad: ubicación óptima con MiniZinc

Proyecto 2 de Análisis y Diseño de Algoritmos (Universidad del Valle, 2026-2).

Ubica el concierto del cantante Benito-Bad en el Valle del Cauca, modelado como un cuadrado de N x N km. La distancia entre dos puntos es la distancia Manhattan. El concierto debe quedar en una posición entera, no puede coincidir con una ciudad y debe ser lo más equitativo posible para todas las ciudades.

## Contenido del proyecto

| Archivo o carpeta | Descripción |
|---|---|
| `entrada.py` | Lee y valida la entrada, y genera el bloque de datos `.dzn` para MiniZinc. |
| `generador.py` | Genera el archivo `.mzn` completo (datos y modelo) a partir de las ciudades leídas. |
| `gui.py` | Interfaz gráfica: carga la entrada y genera el código MiniZinc para copiar o guardar. No muestra el resultado del problema. |
| `modelo.mzn` | Modelo en MiniZinc: variables, restricciones y función objetivo. |
| `ejemplo.dzn` | Caso de prueba con N = 10 y 4 ciudades. |
| `modelo_formal.md` | Descripción matemática del problema, usada en el informe. |
| `casos/` | Datos `.dzn` de los casos de prueba (caso1 a caso4). |
| `entradas/` | Entradas en formato de texto (caso1 a caso4), para pegar en la GUI. |

## Formato de entrada

La entrada es texto con esta estructura:

```
N
M
nombre_ciudad X Y
...
```

- `N`: tamaño del cuadrado del Valle (entero positivo).
- `M`: número de ciudades (entero positivo).
- Cada una de las M líneas siguientes contiene el nombre de la ciudad, su posición X y su posición Y, separados por espacios.

Ejemplo:

```
12
5
Palmira 2 3
Cali 10 2
Buga 11 0
Tulua 0 3
RioFrio 1 2
```

El nombre de la ciudad no puede tener saltos de línea. Si tiene espacios, deben ir todos antes de las dos coordenadas.

## Requisitos

- Python 3.8 o superior, para `entrada.py`, `generador.py` y `gui.py`.
- Tkinter, para `gui.py`. Viene con Python en Windows y macOS. En Linux puede requerir el paquete `python3-tk`.
- MiniZinc, para ejecutar `modelo.mzn`. Puede usarse el MiniZinc IDE o la línea de comandos.

## Cómo ejecutar

### 1. Validar la entrada y generar los datos

```bash
python entrada.py
```

Imprime las ciudades leídas y el bloque de datos en formato `.dzn`. La función `leer_entrada` lanza un error si la entrada no cumple el formato, por ejemplo cuando faltan ciudades, hay coordenadas fuera del Valle o hay posiciones repetidas.

### 2. Generar el código con la interfaz gráfica

```bash
python gui.py
```

Pega la entrada en el paso 2 (o copia el contenido de un archivo de `entradas/`) y presiona **Solucionar problema**. Luego copia el código con **Copiar código** o guárdalo con **Guardar como .mzn**. La aplicación solo genera el código; la solución la obtiene MiniZinc.

### 3. Resolver con MiniZinc

Con el MiniZinc IDE: abre `modelo.mzn`, selecciona el archivo `.dzn` como archivo de datos y presiona Run (Ctrl+R).

Con la línea de comandos:

```bash
minizinc modelo.mzn ejemplo.dzn
minizinc --statistics modelo.mzn casos/caso1.dzn
```

La opción `--statistics` muestra el tiempo de resolución (`solveTime`).

### Cómo leer la salida

MiniZinc imprime cada solución que mejora la anterior, separada por `----------`. El último bloque es la solución óptima. La línea `==========` indica que el solver demostró que esa solución es óptima.

### Resultado de `ejemplo.dzn`

El valor óptimo es 64, y lo alcanzan tres posiciones: (2, 6), (1, 7) y (1, 8). MiniZinc devuelve una de ellas, así que puede aparecer cualquiera. Uno de los resultados posibles es el último bloque:

```
Concierto en (2, 6)
Distancia maxima: 4, minima: 1
La Union: 4
Cali: 4
Tulua: 1
San Pedro: 3
----------
==========
```

## Casos de prueba

| Caso | Descripción | N | M | Archivo `.dzn` |
|---|---|---|---|---|
| 1 | Ejemplo del enunciado | 12 | 5 | `casos/caso1.dzn` |
| 2 | Empate: varias posiciones óptimas | 10 | 4 | `casos/caso2.dzn` (igual que `ejemplo.dzn`) |
| 3 | Sin solución: todas las posiciones ocupadas | 1 | 4 | `casos/caso3.dzn` |
| 4 | Caso grande | 50 | 20 | `casos/caso4.dzn` |

Para el caso 3, el modelo debe responder `UNSATISFIABLE`. Para generar el archivo completo del caso 3 y pegarlo en el IDE, usa `casos/caso3_completo.mzn`.

## Modelo

Las decisiones del modelo son:

- La posición del concierto `(cx, cy)` es entera y está dentro del Valle.
- La distancia a cada ciudad es `d_i = |cx − x_i| + |cy − y_i|`.
- El concierto no puede estar en una ciudad (`d_i >= 1`).
- El objetivo es minimizar `2N · (d_max − d_min) + d_max`. Primero reduce la disparidad entre la ciudad más lejana y la más cercana (equidad) y luego la distancia máxima (cercanía).

El detalle matemático y la justificación de los supuestos están en `modelo_formal.md`.

## Limitaciones conocidas

- Si hay varias ubicaciones óptimas, el modelo devuelve solo una.
- El concierto se limita a posiciones enteras, siguiendo la forma en que se describen las ciudades.
- El criterio de equidad es una decisión de modelado y puede cambiarse en `modelo.mzn`.
- Si las ciudades ocupan todas las posiciones del Valle, el problema no tiene solución. La GUI avisa de este caso antes de generar el código.

## Autores

- Juan Sebastian Pérez 2459371
- Victor Murillo 2459569
- Mariana Rios 2459759