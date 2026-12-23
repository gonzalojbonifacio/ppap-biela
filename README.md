# ¿Puede este proceso fabricar un agujero de 44 mm con 16 µm de tolerancia?

PPAP de estudio de una biela de motor 1.0, del diagrama de flujo a la portada de presentación. Un PPAP es el paquete con el que un proveedor demuestra que puede fabricar una pieza según el plano, de forma repetible y al ritmo de producción.

**Es un ejercicio de estudio:** la planta y el cliente son ficticios, todas las mediciones son simuladas y el plano no es de Ford.

![Dos estudios de capacidad simulados: dos grupos de piezas separados antes de la corrección y uno solo después](imagenes/antes-y-despues.png)

## Resultado

**El primer estudio no cumple, aunque ninguna pieza está fuera de tolerancia.** La causa: la bruñidora tiene dos husillos que trabajan con 4,3 µm de diferencia.

| Paso | Resultado |
|---|---|
| Sistema de medición | El error del calibre usa 5,6 % de la tolerancia: sirve para aceptar o rechazar piezas |
| Primer estudio de capacidad | Ppk de 0,81 contra un mínimo de 1,67, y la carta de control no da ninguna señal |
| Diagnóstico | Cada muestra mezclaba piezas de los dos husillos, y eso escondía la diferencia |
| Segundo estudio, con los husillos corregidos | Ppk de 1,83 y 1,87. Una muestra del husillo 1 queda fuera de los límites de su carta |
| Presentación | **No se pide la aprobación total.** El índice cumple, pero la estabilidad no está demostrada y faltan elementos |

## Qué incluye

- [`PPAP-biela.pdf`](PPAP-biela.pdf) y [`PPAP-biela.xlsx`](PPAP-biela.xlsx): portada (PSW), características, pedido de cambio, diagrama de flujo, AMFE de proceso, plan de control, estudio de medición y dos estudios de capacidad. Los estudios y las prioridades del AMFE son fórmulas de Excel
- [`caracteristicas.md`](caracteristicas.md): las 22 características y los huecos que se encontraron en el plano
- `plano/`: el plano de la biela y su modelo 3D en formato STEP
- `datos/`: las mediciones simuladas, listas para Excel o Minitab
- `codigo/`: el Python que simula los datos, arma el libro y lo comprueba
- [`reto/`](reto/LEEME.md): el primer estudio como ejercicio a ciegas, por si querés encontrar la causa por tu cuenta

## Cómo se comprobó

- 24 pruebas automáticas leen el Excel terminado. Comprueban que operaciones, características, especificaciones y controles coincidan entre documentos, y que Excel y Python den lo mismo.
- Las pruebas también se probaron, con once errores puestos a propósito. Detectaron diez. El que se escapó era un dato que aparece en un solo documento, así que no hay con qué compararlo.
- El ejercicio se repitió 2.000 veces con otros datos al azar. En el 99,8 % de los casos los dos husillos superan 1,67 después de la corrección, y en el 56 % aparece al menos una señal en las cartas.

## Cómo rehacerlo

Necesita Windows, Excel y Python 3.12.

```
pip install numpy scipy openpyxl matplotlib pymupdf
cd codigo
python armar.py
python robustez.py
```

## Límites

- Solo la distancia de 137 mm entre centros y el perno de 20 mm salen de datos publicados. El resto de las medidas, las máquinas y los puntajes son supuestos, y están listados en el libro.
- Los manuales de AIAG son pagos y no se consultaron. Los límites de aceptación salen de fuentes secundarias.
- Los datos salen de un modelo: el estudio muestra el método y no dice nada de un proceso real.
