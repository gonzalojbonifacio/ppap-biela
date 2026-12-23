# Reto: ¿por qué no cumple el agujero grande?

**Hazlo antes de abrir** `PPAP-biela.xlsx`, el PDF, el `README.md`, `solucion.md` o la carpeta `codigo`: todos muestran la respuesta.

## La situación

La planta fabricó 300 bielas seguidas en 2,5 horas. Cada 12 piezas se tomaron 5 consecutivas y se midió el agujero grande: 25 muestras, 125 piezas. El calibre ya se estudió y sirve.

El agujero tiene que medir entre 44,000 y 44,016 mm. Para aceptar el proceso, el índice Ppk tiene que ser de 1,67 o más. **No llega.** Encuentra por qué y di qué harías.

Los datos están en `datos/capacidad-1.csv`. La medida está en µm por encima de 44 mm, así que los límites son 0 y 16. Son datos simulados, con un problema escondido.

## Qué hacer

Con Excel alcanza. Anota cada respuesta antes de pasar a la siguiente.

1. Calcula la media y el desvío de las 125 medidas. ¿Cuánto da Ppk?
   `Ppk = menor distancia entre la media y un límite ÷ (3 × desvío)`
2. ¿Hay alguna pieza fuera de tolerancia? ¿Qué te dice eso?
3. Calcula Pp: `16 ÷ (6 × desvío)`. Si solo centraras el proceso, ¿alcanzaría?
4. Haz la carta de medias y la de rangos. Para muestras de 5: límites de la media = promedio ± 0,577 × rango medio; límite del rango = 2,114 × rango medio. ¿El proceso parece estable?
5. Haz un histograma con tramos de 1 µm. ¿Tiene la forma que esperabas?
6. Encuentra la causa. ¿Qué corrección harías, y de cuántos µm?

**Listo cuando:** puedes decir la causa, la corrección y por qué la carta no la mostró.

## Pistas

Ábrelas de a una.

<details><summary>Pista 1</summary>

El archivo trae más columnas que la medida. ¿Alguna separa los datos en grupos?

</details>

<details><summary>Pista 2</summary>

Mira cómo se arma cada muestra. ¿Las 5 piezas salieron todas del mismo lugar?

</details>

<details><summary>Pista 3</summary>

Los límites de la carta salen del rango dentro de cada muestra. ¿Qué pasa si la diferencia que buscas está justo ahí adentro?

</details>

Cuando termines, compara con [solucion.md](solucion.md).
