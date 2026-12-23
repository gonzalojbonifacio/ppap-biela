# Solución del reto

**La causa:** la bruñidora tiene dos husillos y el 2 trabaja 4,3 µm más grande que el 1. Son dos procesos mezclados.

| | Las 125 juntas | Husillo 1 | Husillo 2 |
|---|---|---|---|
| Piezas | 125 | 75 | 50 |
| Media, µm | 9,98 | 8,26 | 12,56 |
| Desvío total, µm | 2,48 | 1,37 | 1,19 |
| Pp | 1,07 | 1,94 | 2,25 |
| **Ppk** | **0,81** | **1,88** | **0,97** |

## Respuestas

1. **Ppk = 0,81.** (16 − 9,98) ÷ (3 × 2,48).
2. **Ninguna fuera.** Una muestra sin piezas malas no demuestra que el proceso sea capaz: con el husillo 2 donde está, saldría alrededor de 1 mala cada 500 de las suyas.
3. **No alcanza.** Pp es 1,07, y centrar solo puede llevar Ppk hasta Pp. Correr todo 2 µm hacia abajo es la trampa: mejora el número y deja el problema.
4. **La carta no da ninguna señal**, y engaña. Cada muestra tiene 3 piezas del husillo 1 y 2 del husillo 2. La diferencia entre husillos queda *dentro* de la muestra: agranda el rango (6,1 µm) y abre los límites. El error no está en la carta sino en cómo se armaron las muestras. Eso se llama **subgrupo racional**: dentro de una muestra solo debería haber variación normal del proceso.
5. **Dos grupos**, uno cerca de 8 y otro cerca de 12. La prueba de normalidad también lo ve (p = 0,002).
6. **Corregir cada husillo por separado:** −0,5 µm el 1 y −4,5 µm el 2, en pasos de 0,5 µm. Y desde ahí, **una carta por husillo**.

## Qué pasó después

Con la corrección, los dos husillos superan 1,67: **1,83 y 1,87**. Pero la muestra 8 del husillo 1 pasa el límite de su carta (10,6 contra 9,9 µm).

En una planta habría que buscar la causa. En la simulación no hay ninguna causa especial escondida: el proceso tiene una pequeña variación entre muestras (0,35 µm) que los límites de la carta no contemplan. Al repetir el ejercicio 2.000 veces, aparece alguna señal en el 56% de los casos.

Por eso el paquete no se presenta como aprobado: el índice cumple, la estabilidad todavía no está demostrada.
