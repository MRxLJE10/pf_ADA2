# Pruebas

Scripts cortos para generar los casos, correrlos en MiniZinc y analizar los resultados. Ninguno es parte de la aplicación: la GUI sigue sin mostrar la solución.

| Archivo | Qué hace |
|---|---|
| `generar_casos.py` | Crea los 46 casos en `entradas/` (formato de la GUI) y `casos/` (`.dzn`). Los valida con `leer_entrada`. Semillas fijas: siempre salen iguales. |
| `correr_pruebas.py` | Por cada entrada genera el `.mzn` con `generar_mzn` (igual que la GUI), lo corre con `minizinc` y guarda `resultados_<solver>.csv`. |
| `verificar_fuerza_bruta.py` | Revisa todas las posiciones del Valle para confirmar el óptimo, contar empates y comparar otros criterios. Guarda `verificacion.csv`. |
| `analizar.py` | Calcula las medianas de tiempo y dibuja `figuras/escalabilidad.pdf`. |
| `casos.csv` | Lista de casos con N, M y descripción. |

## Cómo correr todo

Desde esta carpeta, con `minizinc` en el PATH:

```bash
python generar_casos.py
python correr_pruebas.py gecode       # unos 2 minutos (el caso H1 tarda ~100 s)
python correr_pruebas.py chuffed      # unos 7 minutos (H1 llega al límite de 300 s)
python verificar_fuerza_bruta.py      # necesita numpy, unos 2 minutos
python analizar.py                    # necesita matplotlib
```

Para correr un caso a mano en el IDE: abre `../modelo.mzn` y elige como datos un archivo de `casos/`, o pega en la GUI el contenido de un archivo de `entradas/`.

## Grupos de casos

| Grupo | Qué prueba |
|---|---|
| A1–A2 | Ejemplos del enunciado |
| B1–B3 | Pocas ciudades: una, dos en diagonal, cuatro esquinas |
| C1–C3 | Ciudades alineadas: fila, columna (cantidad par), diagonal |
| D1–D2 | Ciudades muy cercanas: bloque 3x3 en el centro, grupo en una esquina |
| E1–E5 | Casos raros: centro ocupado, un solo hueco, sin solución, ciudad aislada, dos grupos opuestos |
| F | Crece M (5 a 320) con N = 200, 3 réplicas por tamaño |
| G | Crece N (20 a 2000) con M = 30, 3 réplicas por tamaño |
| H1 | Caso límite: N = 5000, M = 500 |

Los tiempos cambian según el computador; las ubicaciones y los valores óptimos no.
