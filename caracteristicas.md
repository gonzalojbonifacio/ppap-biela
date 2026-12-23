# Características de la biela

> **Ejercicio de estudio.** No hay piezas físicas ni cliente real, y el plano no es de Ford.

Las primeras 19 salen del plano [`plano/plano-biela-ecoboost.pdf`](plano/plano-biela-ecoboost.pdf), revisión A. Las tres últimas las agrega el cambio propuesto SCI-001. Los números se usan igual en el AMFE, el plan de control y los estudios.

**Clase C:** crítica. **Clase P:** propuesta como crítica al cliente, porque su falla tiene severidad 10 o porque ubica la tapa.

| N.º | Característica | Especificación | Clase | Límites |
|---|---|---|---|---|
| 1 | Diámetro del agujero grande | Ø44 H6 (+0,016 / 0) | C | 44,000 a 44,016 mm |
| 2 | Cilindricidad del agujero grande | 0,005 | C | 0 a 0,005 mm |
| 3 | Rugosidad del agujero grande | Ra 0,4 |  | máx. 0,4 µm |
| 4 | Diámetro del agujero chico | Ø20,015 ±0,005 | C | 20,010 a 20,020 mm |
| 5 | Posición del agujero chico, a 137 del grande | Ø0,05 respecto de A | C | 0 a 0,05 mm |
| 6 | Paralelismo del agujero chico | Ø0,02 respecto de A | C | 0 a 0,02 mm |
| 7 | Rugosidad del agujero chico | Ra 0,4 |  | máx. 0,4 µm |
| 8 | Ancho del extremo grande (referencia B) | 21 (−0,05 / −0,10) |  | 20,90 a 20,95 mm |
| 9 | Perpendicularidad de la cara lateral | 0,03 respecto de A |  | 0 a 0,03 mm |
| 10 | Ancho del extremo chico | 19 ±0,1 |  | 18,9 a 19,1 mm |
| 11 | Diámetro de los 2 agujeros de bulón | Ø7,3 ±0,1 |  | 7,2 a 7,4 mm |
| 12 | Posición de los agujeros de bulón, a 55,4 entre sí | Ø0,1 respecto de A, B y C |  | 0 a 0,1 mm |
| 13 | Sección del cuerpo, de forja | 21,9 × 13, alma de 3,6 |  | ±0,5 mm |
| 14 | Radios exteriores, de forja | R28 y R15,5 |  | ±0,5 mm |
| 15 | Superficie de forja | Sin pliegues ni fisuras | P | Ninguno |
| 16 | Aristas | 0,2 a 0,5 |  | 0,2 a 0,5 mm |
| 17 | Material | 42CrMo4 | P | Según certificado |
| 18 | Dureza después de templar y revenir | 28 a 34 HRC | P | 28 a 34 HRC |
| 19 | Cuerpo y tapa emparejados | Mismo código en las dos partes |  | Código igual |
| 20 | Alojamiento de los bujes guía | Ø8,5 H6 (+0,009 / 0) | P | 8,500 a 8,509 mm |
| 21 | Planitud de las caras de unión | 0,01 | P | 0 a 0,01 mm |
| 22 | Par de apriete de los bulones | 25 ±1 N·m | P | 24 a 26 N·m |

La distancia de 137 y la de 55,4 son cotas básicas: no llevan tolerancia propia. Las controlan las posiciones 5 y 12.

## Huecos del plano

Un proveedor real los plantearía al cliente antes de cotizar. Aquí se resuelven con el pedido de cambio **SCI-001**, que está propuesto y sin aprobar. El plano no se modificó.

| Hueco | Qué falta | Qué se propone |
|---|---|---|
| **H1** | La nota 5 dice "agujero grande", sin aclarar si incluye la forma y la rugosidad | La cilindricidad pasa a ser crítica; las rugosidades, no |
| **H2** | Templado y revenido no tiene valor de dureza | 28 a 34 HRC, a confirmar por el diseñador |
| **H3** | **Nada ubica la tapa contra el cuerpo** | Dos bujes guía y planitud en las caras de unión |
| **H4** | No define bulón, tuerca ni par de apriete, pero pide medir con los bulones apretados | Bulón M7 clase 10.9 con tuerca, a 25 ±1 N·m |
| **H5** | Las referencias A y B no impiden girar alrededor de A | El eje del agujero chico pasa a ser la referencia C |

### H3: la tapa puede correrse

El modelo usa bulones de 7,0 mm en agujeros de 7,3 mm. El juego es de 0,3 mm, casi 19 veces la tolerancia del agujero grande (0,016 mm).

El agujero se termina con la tapa montada, pero después hay que desarmarla para poner la biela en el cigüeñal. Al volver a montarla, los bulones no garantizan que quede en el mismo lugar.

Un **buje guía** es un tubito de acero que entra ajustado en el cuerpo y en la tapa, con el bulón por dentro. Con Ø8,5 m5 en un alojamiento Ø8,5 H6, el juego máximo baja a 0,003 mm.
