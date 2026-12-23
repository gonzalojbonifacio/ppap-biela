"""ALTO: aquí está la respuesta del reto. Haz primero reto/LEEME.md.

.
.
.
.
.
.
.
.
.
.

Parámetros con los que se simulan los datos, en µm por encima de 44,000 mm. Se
fijaron antes de ver ningún resultado, y la semilla no se eligió por lo que dio.
"""
SEMILLA = 2026
RESOLUCION = 0.1

# Calibre neumático
REPETIBILIDAD = 0.15
ENTRE_OPERARIOS = 0.08
SESGO = 0.10
ANILLO = 8.0            # anillo patrón de 44,008 mm

# Bruñido
ENTRE_PIEZAS = 1.20
ENTRE_BLOQUES = 0.35
HUSILLO = {1: 8.2, 2: 12.6}   # centro real de cada husillo: el 2 quedó corrido
PASO_CORRECCION = 0.5         # la bruñidora se corrige de a 0,5 µm
