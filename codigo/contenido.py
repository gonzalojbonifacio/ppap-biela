"""Fuente única del PPAP: características, operaciones, AMFE y plan de control.

Todos los documentos del libro se arman desde aquí. Si cambias un número de
operación o una especificación, cámbialo solo en este archivo y corre armar.py.

Nada de esto describe una planta real: es un ejercicio de estudio.
"""

AVISO = "EJERCICIO DE ESTUDIO: planta, cliente y mediciones ficticios. No es un PPAP real ni un plano de Ford."
PIEZA = "Biela, motor de 3 cilindros y 1,0 L"
NUMERO = "EST-BIELA-01 (inventado)"
REVISION = "Plano rev. A + cambio propuesto SCI-001"
FECHA = "22/12/2026"

# Producción supuesta. 600 motores por día es un ejemplo.
MOTORES_DIA, BIELAS_MOTOR, TURNOS, HORAS_TURNO = 600, 3, 2, 7.5
PIEZAS_CORRIDA = 300

# Agujero grande, en µm por encima de 44,000 mm.
LEI, LES, CENTRO = 0.0, 16.0, 8.0

# --------------------------------------------------------------- Características
# clase: C = crítica (plano o SCI-001), P = propuesta como crítica al cliente.
# origen: operación donde la característica queda terminada.
CARACTERISTICAS = [
    # n, nombre, especificación, límites, clase, operación, de dónde sale
    (1, "Diámetro del agujero grande", "Ø44 H6 (+0,016 / 0)", "44,000 a 44,016 mm", "C", 110, "Plano"),
    (2, "Cilindricidad del agujero grande", "0,005", "0 a 0,005 mm", "C", 110, "Plano; crítica por SCI-001"),
    (3, "Rugosidad del agujero grande", "Ra 0,4", "máx. 0,4 µm", "", 110, "Plano"),
    (4, "Diámetro del agujero chico", "Ø20,015 ±0,005", "20,010 a 20,020 mm", "C", 100, "Plano"),
    (5, "Posición del agujero chico, a 137 del grande", "Ø0,05 respecto de A", "0 a 0,05 mm", "C", 100, "Plano"),
    (6, "Paralelismo del agujero chico", "Ø0,02 respecto de A", "0 a 0,02 mm", "C", 100, "Plano"),
    (7, "Rugosidad del agujero chico", "Ra 0,4", "máx. 0,4 µm", "", 100, "Plano"),
    (8, "Ancho del extremo grande (referencia B)", "21 (−0,05 / −0,10)", "20,90 a 20,95 mm", "", 90, "Plano"),
    (9, "Perpendicularidad de la cara lateral", "0,03 respecto de A", "0 a 0,03 mm", "", 100, "Plano"),
    (10, "Ancho del extremo chico", "19 ±0,1", "18,9 a 19,1 mm", "", 90, "Plano"),
    (11, "Diámetro de los 2 agujeros de bulón", "Ø7,3 ±0,1", "7,2 a 7,4 mm", "", 60, "Plano"),
    (12, "Posición de los agujeros de bulón, a 55,4 entre sí", "Ø0,1 respecto de A, B y C", "0 a 0,1 mm", "", 100,
     "Plano; referencia C por SCI-001"),
    (13, "Sección del cuerpo, de forja", "21,9 × 13, alma de 3,6", "±0,5 mm", "", 10, "Plano"),
    (14, "Radios exteriores, de forja", "R28 y R15,5", "±0,5 mm", "", 10, "Plano"),
    (15, "Superficie de forja", "Sin pliegues ni fisuras", "Ninguno", "P", 10, "Plano"),
    (16, "Aristas", "0,2 a 0,5", "0,2 a 0,5 mm", "", 120, "Plano"),
    (17, "Material", "42CrMo4", "Según certificado", "P", 10, "Plano"),
    (18, "Dureza después de templar y revenir", "28 a 34 HRC", "28 a 34 HRC", "P", 10, "Valor por SCI-001"),
    (19, "Cuerpo y tapa emparejados", "Mismo código en las dos partes", "Código igual", "", 40, "Plano, nota 1"),
    (20, "Alojamiento de los bujes guía", "Ø8,5 H6 (+0,009 / 0)", "8,500 a 8,509 mm", "P", 60, "SCI-001"),
    (21, "Planitud de las caras de unión", "0,01", "0 a 0,01 mm", "P", 50, "SCI-001"),
    (22, "Par de apriete de los bulones", "25 ±1 N·m", "24 a 26 N·m", "P", 70, "SCI-001"),
]

# ------------------------------------------------------------ Cambio de ingeniería
CAMBIO = [
    # hueco, qué falta, qué se propone, cuenta o razón
    ("H1", "La nota 5 dice “agujero grande” sin aclarar si incluye la forma y la rugosidad.",
     "La cilindricidad (2) pasa a ser crítica. Las rugosidades (3 y 7) se controlan, sin estudio de capacidad.",
     "El cojinete copia la forma del agujero: un diámetro bueno con mala forma falla igual."),
    ("H2", "Templado y revenido no tiene valor de dureza.",
     "Dureza de 28 a 34 HRC (18).",
     "Valor supuesto para poder aceptar o rechazar un lote. Lo tiene que fijar quien diseñó la pieza."),
    ("H3", "Nada ubica la tapa contra el cuerpo.",
     "Dos bujes guía de Ø8,5 m5 (+0,012 / +0,006) en alojamientos de Ø8,5 H6 (20), y caras de unión con "
     "planitud de 0,01 (21).",
     "Con bulones de 7,0 en agujeros de 7,3, la tapa puede correrse hasta 0,3 mm de su lugar. Con los bujes, el "
     "juego máximo es 0,009 − 0,006 = 0,003 mm. Quedan 1,45 mm de pared hasta el agujero grande: "
     "hay que validarlo con el diseñador."),
    ("H4", "El plano no define bulón, tuerca ni par de apriete, pero pide medir con los bulones apretados.",
     "Bulón M7 clase 10.9 con tuerca, a 25 ±1 N·m (22).",
     "Precarga de 75% de la carga de prueba: 0,75 × 830 × 28,9 = 18,0 kN. Par = 0,2 × 0,007 × 18.000 = 25 N·m. "
     "El coeficiente 0,2 supone rosca seca."),
    ("H5", "Las referencias A y B permiten que los agujeros de bulón giren alrededor de A.",
     "El eje del agujero chico pasa a ser la referencia C, y la posición (12) se mide respecto de A, B y C.",
     "Con C, el giro queda controlado."),
]

# -------------------------------------------------------------------- Operaciones
# tipo: O operación, I inspección, OI operación con inspección, A almacén
OPERACIONES = [
    # n, tipo, nombre, máquina o medio, qué pasa si no cumple
    (10, "I", "Recibir la forja tratada", "Durómetro, espectrómetro, plantillas", "Se retiene el lote y se reclama al proveedor"),
    (20, "O", "Rectificar las caras en desbaste", "Rectificadora de doble disco", "Se vuelve a pasar si queda material"),
    (30, "O", "Mandrinar el agujero chico en semiacabado", "Centro de mecanizado", "Se descarta"),
    (40, "O", "Grabar el código y cortar la tapa", "Láser y sierra circular", "Se descartan las dos partes juntas"),
    (50, "O", "Rectificar las caras de unión", "Rectificadora plana", "Se vuelve a pasar si queda material"),
    (60, "O", "Agujerear para bulones y bujes guía", "Centro de mecanizado", "Se descartan las dos partes juntas"),
    (70, "O", "Colocar los bujes, montar la tapa y apretar", "Atornilladora eléctrica con registro", "Se desarma y se repite una vez"),
    (80, "O", "Mandrinar el agujero grande en semiacabado", "Centro de mecanizado", "Se descarta si quedó grande"),
    (90, "O", "Rectificar las caras a medida final", "Rectificadora de doble disco", "Se vuelve a pasar si quedó ancha"),
    (100, "O", "Mandrinar los dos agujeros en acabado", "Mandrinadora de dos husillos, una sola sujeción", "Se descarta"),
    (110, "OI", "Bruñir el agujero grande", "Bruñidora vertical de 2 husillos", "Chico: se bruñe otra vez. Grande: se descarta"),
    (120, "O", "Redondear aristas, lavar y secar", "Cepilladora y lavadora", "Se repite"),
    (130, "I", "Medición final", "Calibre neumático y máquina de coordenadas", "Caja roja con llave; decide Calidad"),
    (140, "A", "Aceitar, embalar y etiquetar", "Puesto manual con lector de código", "Se rehace la etiqueta o el embalaje"),
]

# ---------------------------------------------------------------- Plan de control
# id, operación, características, característica de proceso, especificación,
# técnica de medición, muestra en lanzamiento seguro, muestra en producción,
# método de control, reacción, responsable
PLAN = [
    ("10-1", 10, [17], "", "42CrMo4", "Espectrómetro y certificado de colada", "1 pieza por lote", "1 pieza por lote",
     "Registro de recepción", "Retener el lote", "Calidad de proveedores"),
    ("10-2", 10, [18], "", "28 a 34 HRC", "Durómetro Rockwell C", "10 piezas por lote", "5 piezas por lote",
     "Registro de recepción", "Retener el lote y medir 20 más", "Calidad de proveedores"),
    ("10-3", 10, [15], "", "Sin pliegues ni fisuras", "Informe de partículas magnéticas del proveedor (100%) y revisión visual",
     "50 piezas por lote", "20 piezas por lote", "Registro de recepción", "Retener el lote", "Calidad de proveedores"),
    ("10-4", 10, [13, 14], "", "21,9 × 13, alma de 3,6; R28 y R15,5; ±0,5 mm", "Plantilla y calibre", "5 piezas por lote",
     "5 piezas por lote", "Registro de recepción", "Retener el lote", "Calidad de proveedores"),
    ("20-1", 20, [], "Ancho en desbaste", "21,30 ±0,05 mm", "Micrómetro", "5 piezas por hora", "2 piezas por hora",
     "Planilla", "Limpiar el apoyo, corregir y medir 5 más", "Operario"),
    ("30-1", 30, [], "Agujero chico en semiacabado", "Ø19,80 (+0,05 / 0) mm", "Tapón pasa / no pasa", "5 piezas por hora",
     "2 piezas por hora", "Planilla", "Cambiar el inserto y separar desde la última buena", "Operario"),
    ("40-1", 40, [19], "", "Mismo código en las dos partes, grabado antes de cortar", "Lector de código", "100%", "100%",
     "La máquina no corta sin las dos lecturas", "Descartar las dos partes", "Operario"),
    ("40-2", 40, [], "Material que queda para rectificar", "0,30 ±0,10 mm", "Comparador", "5 piezas por hora",
     "2 piezas por hora", "Planilla", "Cambiar la sierra", "Operario"),
    ("50-1", 50, [21], "", "0,01", "Palpador sobre mesa de granito", "5 piezas por hora", "2 piezas por hora",
     "Planilla", "Limpiar la mesa, reavivar la muela y separar desde la última buena", "Operario"),
    ("60-1", 60, [20], "", "Ø8,5 H6 (+0,009 / 0)", "Tapón neumático", "5 piezas por hora", "2 piezas por hora",
     "Carta X̄-R", "Cambiar el escariador y separar desde la última buena", "Operario"),
    ("60-2", 60, [11], "", "Ø7,3 ±0,1", "Tapón pasa / no pasa", "5 piezas por hora", "2 piezas por hora",
     "Planilla", "Cambiar la broca", "Operario"),
    ("60-3", 60, [], "Distancia entre agujeros de bulón", "55,40 ±0,03 mm", "Máquina de coordenadas", "3 piezas por turno",
     "1 pieza por turno", "Planilla", "Parar y revisar la sujeción", "Calidad"),
    ("70-1", 70, [22], "", "25 ±1 N·m", "Registro de par y ángulo de la atornilladora", "100%", "100%",
     "La estación no suelta la pieza si falta un bulón o el par", "Desarmar y repetir una vez", "Operario"),
    ("70-2", 70, [22], "Par comprobado con otro instrumento", "25 ±1 N·m", "Transductor de par independiente", "Inicio de turno y cada 4 h",
     "Inicio de turno", "Planilla", "Cambiar la atornilladora y separar el turno", "Mantenimiento"),
    ("70-3", 70, [19], "Bujes presentes y códigos iguales", "2 bujes; código igual", "Sensor y lector de código", "100%", "100%",
     "La estación no aprieta si falta un buje o el código no coincide", "Corregir antes de apretar", "Operario"),
    ("80-1", 80, [], "Agujero grande en semiacabado", "Ø43,70 ±0,05 mm", "Comparador de interiores", "5 piezas por hora",
     "2 piezas por hora", "Planilla", "Cambiar el inserto y separar desde la última buena", "Operario"),
    ("90-1", 90, [8], "", "21 (−0,05 / −0,10)", "Medición en la máquina y micrómetro", "100% en máquina; 5 por hora a mano",
     "100% en máquina; 2 por hora a mano", "La máquina se detiene fuera de medida", "Corregir y separar desde la última buena", "Operario"),
    ("90-2", 90, [10], "", "19 ±0,1", "Micrómetro", "5 piezas por hora", "2 piezas por hora", "Planilla",
     "Corregir y medir 5 más", "Operario"),
    ("100-1", 100, [4], "", "Ø20,015 ±0,005", "Calibre neumático con aviso luminoso", "5 piezas por hora", "2 piezas por hora",
     "Carta X̄-R", "Cambiar el inserto y separar desde la última buena", "Operario"),
    ("100-2", 100, [5, 6, 9], "", "Ø0,05; Ø0,02; 0,03 (todas respecto de A)", "Máquina de coordenadas",
     "3 piezas por turno", "1 pieza por turno", "Planilla con tendencia", "Parar, revisar la sujeción y separar el turno", "Calidad"),
    ("100-3", 100, [], "Agujero grande antes de bruñir", "Ø43,960 ±0,010 mm", "Calibre neumático", "5 piezas por hora",
     "2 piezas por hora", "Planilla", "Corregir la herramienta", "Operario"),
    ("100-4", 100, [7], "", "Ra 0,4", "Rugosímetro", "2 piezas por turno", "1 pieza por turno", "Planilla", "Cambiar el inserto", "Calidad"),
    ("100-5", 100, [], "Asiento de la pieza en la sujeción", "Presión de aire de asiento dentro de rango", "Sensor de aire", "100%", "100%",
     "La máquina no arranca sin asiento", "Limpiar los apoyos", "Operario"),
    ("100-6", 100, [], "Temperatura del refrigerante", "20 ±1 °C", "Termómetro con alarma", "Continua", "Continua",
     "Alarma", "Esperar a que se estabilice", "Mantenimiento"),
    ("110-1", 110, [1], "", "Ø44 H6 (+0,016 / 0)", "Calibre neumático con aviso luminoso", "4 piezas seguidas por husillo cada 30 min",
     "4 piezas seguidas por husillo cada hora", "Carta X̄-R separada por husillo",
     "Parar ese husillo, corregir con el anillo patrón y separar desde la última buena", "Operario"),
    ("110-2", 110, [2], "", "0,005", "Calibre neumático a 3 alturas y medidor de forma", "Misma muestra; 1 por turno en medidor de forma",
     "Misma muestra; 1 por turno en medidor de forma", "Planilla con tendencia", "Corregir la carrera de las piedras", "Operario"),
    ("110-3", 110, [3], "", "Ra 0,4", "Rugosímetro", "2 piezas por husillo por turno", "1 pieza por husillo por turno", "Planilla",
     "Cambiar las piedras", "Calidad"),
    ("110-4", 110, [], "Corrección de cada husillo", "Centro en 44,008 ±0,0005 mm", "Anillo patrón de 44,008 y calibre neumático",
     "Inicio de turno y cada cambio de piedras, los 2 husillos", "Inicio de turno y cada cambio de piedras, los 2 husillos",
     "Lista de arranque firmada", "No arrancar ese husillo", "Preparador"),
    ("110-5", 110, [], "Diferencia de temperatura entre pieza y patrón", "máx. 0,5 °C", "Termómetro de contacto", "Cada muestra", "Cada muestra",
     "Planilla", "Esperar y volver a medir", "Operario"),
    ("120-1", 120, [16], "", "0,2 a 0,5", "Comparador óptico", "5 piezas por turno", "2 piezas por turno", "Planilla", "Cambiar el cepillo", "Operario"),
    ("120-2", 120, [], "Limpieza", "Sin viruta visible; presión de lavado de 4 a 6 bar", "Revisión visual y manómetro", "5 piezas por hora",
     "2 piezas por hora", "Planilla", "Limpiar el filtro y lavar otra vez", "Operario"),
    ("130-1", 130, [1, 4], "", "Ø44 H6 (+0,016 / 0); Ø20,015 ±0,005", "Calibre neumático", "100%", "1 de cada 12 piezas",
     "Registro por código de pieza", "Caja roja con llave y volver a 100%", "Calidad"),
    ("130-2", 130, [5, 6, 8, 9, 12], "", "Las 5 del plano; la 12, respecto de A, B y C", "Máquina de coordenadas", "3 piezas por turno",
     "1 pieza por turno", "Planilla con tendencia", "Retener el turno", "Calidad"),
    ("130-3", 130, [1, 2], "Agujero grande después de desarmar y volver a apretar", "Ø44 H6 (+0,016 / 0); 0,005", "Calibre neumático",
     "2 piezas por turno", "1 pieza por turno", "Planilla con tendencia", "Retener el turno y revisar los bujes", "Calidad"),
    ("130-4", 130, [], "Calibre neumático en cero", "Anillos patrón de 44,000 y 44,016 mm", "Anillos patrón; 1 pieza por turno comparada en la máquina de coordenadas", "Inicio de turno y cada 2 h",
     "Inicio de turno y cada 2 h", "Lista firmada", "Poner en cero y volver a medir desde el último control", "Calidad"),
    ("140-1", 140, [19], "", "Biela montada, con código legible", "Lector de código", "100%", "100%", "La etiqueta sale solo con la lectura",
     "Volver a la operación 130", "Embalaje"),
    ("140-2", 140, [], "Aceite protector", "Toda la superficie cubierta", "Revisión visual", "1 caja por hora", "1 caja por turno", "Planilla",
     "Aceitar otra vez", "Embalaje"),
]

# ------------------------------------------------------------------ AMFE de proceso
# id, operación, 4M, característica(s), modo de falla, efecto, S, causa,
# prevención, O, detección, D, filas del plan, acción o justificación,
# responsable, estado, O nueva, D nueva
A, J, C = "Abierta", "Justificada", "Cerrada (simulada)"
NO = "No hace falta: prioridad baja."
ROTURA = "Usuario: se rompe la biela o un bulón y el motor se detiene de golpe."
FUNDE = "Usuario: el cojinete gira o se funde y el motor deja de andar."

AMFE = [
    ("10-a", 10, "Material", [17], "Acero equivocado", ROTURA, 10, "El proveedor mezcla coladas",
     "Certificado por colada e identificación de cada lote", 2, "Espectrómetro, 1 pieza por lote", 5, ["10-1"],
     "Justificación: el certificado y el espectrómetro son dos controles independientes.", "Calidad de proveedores", J, 2, 5),
    ("10-b", 10, "Material", [18], "Dureza fuera de 28 a 34 HRC", ROTURA, 10, "Tratamiento térmico del proveedor fuera de parámetros",
     "Proveedor con su propio PPAP y registro del horno", 3, "Durómetro por muestreo en recepción", 5, ["10-2"],
     "Pedir al proveedor clasificación automática al 100% por corrientes inducidas.", "Calidad de proveedores", A, 3, 4),
    ("10-c", 10, "Material", [15], "Pliegue o fisura de forja", ROTURA, 10, "Matriz de forja gastada",
     "Vida de matriz controlada por el proveedor", 3, "Partículas magnéticas al 100% en el proveedor y revisión visual", 6, ["10-3"],
     "Justificación: se revisa el 100% antes de enviar y otra vez por muestreo.", "Calidad de proveedores", J, 3, 6),
    ("10-d", 10, "Material", [13, 14], "Medida de forja fuera de ±0,5 mm", "Planta: la pieza no asienta bien en las sujeciones.", 5,
     "Matriz de forja gastada", "Vida de matriz controlada por el proveedor", 3, "Plantilla, 5 piezas por lote", 6, ["10-4"], NO, "", "", 3, 6),
    ("20-a", 20, "Máquina", [], "Caras sin paralelismo", "Planta: la pieza asienta torcida en las operaciones siguientes.", 5,
     "Viruta bajo la pieza", "Soplado automático del apoyo", 4, "Micrómetro por muestreo", 6, ["20-1"], NO, "", "", 4, 6),
    ("30-a", 30, "Máquina", [], "Agujero chico fuera de medida de semiacabado", "Planta: queda juego en las sujeciones que lo usan de apoyo.", 5,
     "Inserto gastado", "Cambio de inserto por cantidad de piezas", 4, "Tapón pasa / no pasa por muestreo", 6, ["30-1"], NO, "", "", 4, 6),
    ("40-a", 40, "Método", [19], "Se mezclan cuerpo y tapa de bielas distintas", FUNDE, 8, "Falta el código en una de las dos partes",
     "Código en las dos partes antes de cortar", 3, "La máquina no corta sin las dos lecturas", 3, ["40-1", "70-3"], NO, "", "", 3, 3),
    ("40-b", 40, "Máquina", [], "Corte desviado, falta material para rectificar", "Planta: se descarta la pieza.", 7, "Sierra desgastada",
     "Cambio de sierra por cantidad de cortes", 4, "Comparador por muestreo", 6, ["40-2"],
     "Justificación: el defecto aparece en la operación 50 y no llega al cliente.", "Ingeniería de proceso", J, 4, 6),
    ("50-a", 50, "Máquina", [21], "Cara de unión sin planitud", ROTURA + " La tapa apoya mal y los bulones pierden apriete.", 10,
     "Viruta en la mesa magnética", "Limpieza en cada ciclo", 3, "Palpador por muestreo", 5, ["50-1"],
     "Palpador dentro de la máquina, al 100%, que detiene el ciclo.", "Ingeniería de proceso", A, 3, 3),
    ("60-a", 60, "Máquina", [20], "Alojamiento del buje guía grande", FUNDE + " La tapa se corre al volver a montarla.", 8,
     "Escariador gastado", "Cambio de escariador por cantidad de piezas", 4, "Tapón neumático por muestreo", 6, ["60-1", "130-3"],
     "Sonda dentro de la máquina, al 100%, con compensación de desgaste.", "Ingeniería de proceso", A, 3, 3),
    ("60-b", 60, "Máquina", [11], "Agujeros de bulón fuera de medida o de distancia", "Planta: los bujes no entran y se descarta la pieza.", 7,
     "Sujeción desgastada", "Mantenimiento mensual de la sujeción", 3, "Tapón y máquina de coordenadas por muestreo", 6, ["60-2", "60-3"],
     "Justificación: si la distancia está mal, la tapa no cierra en la operación 70.", "Ingeniería de proceso", J, 3, 6),
    ("70-a", 70, "Mano de obra", [22], "Bulón flojo o sin apretar", ROTURA, 10, "Se saltea un bulón",
     "Secuencia guiada en pantalla", 3, "La estación no suelta la pieza sin los dos registros", 3, ["70-1"], NO, "", "", 3, 3),
    ("70-b", 70, "Máquina", [22], "Par distinto del registrado", ROTURA, 10, "Atornilladora descalibrada",
     "Calibración mensual", 3, "Transductor independiente al inicio de turno", 6, ["70-2"],
     "Atornilladora con dos transductores que se comparan en cada apriete.", "Mantenimiento", A, 3, 3),
    ("70-c", 70, "Mano de obra", [19], "Falta un buje o la tapa va al revés", FUNDE, 8, "Se saltea un paso del montaje",
     "Bandeja con los dos bujes contados", 3, "Sensor de bujes y lector de código al 100%", 3, ["70-3"], NO, "", "", 3, 3),
    ("80-a", 80, "Máquina", [], "Agujero grande en semiacabado fuera de medida", "Planta: el bruñido no puede corregir la forma y se descarta la pieza.", 7,
     "Inserto gastado", "Cambio de inserto por cantidad de piezas", 4, "Comparador por muestreo", 6, ["80-1", "100-3"],
     "Medición automática a la salida, con corrección de la herramienta.", "Ingeniería de proceso", A, 3, 4),
    ("90-a", 90, "Máquina", [8], "Ancho del extremo grande fuera de medida", "Usuario: roce contra el cigüeñal, calor y ruido.", 7,
     "La máquina se dilata al calentarse", "Ciclo de calentamiento al arrancar", 3, "Medición en la máquina al 100%, con parada", 3, ["90-1"], NO, "", "", 3, 3),
    ("90-b", 90, "Máquina", [10], "Ancho del extremo chico fuera de medida", "Cliente: roce contra el pistón.", 5, "Topes mal ajustados",
     "Hoja de ajuste por pieza", 2, "Micrómetro por muestreo", 6, ["90-2"], NO, "", "", 2, 6),
    ("100-a", 100, "Máquina", [4], "Diámetro del agujero chico fuera de medida", "Usuario: el perno se traba o golpea.", 8, "Inserto gastado",
     "Cambio de inserto por cantidad de piezas", 4, "Calibre neumático con aviso luminoso, por muestreo", 5, ["100-1", "130-1"],
     "Medición al 100% en la estación, con corrección automática.", "Ingeniería de proceso", A, 3, 3),
    ("100-b", 100, "Método", [6, 9], "Agujeros no paralelos o cara no perpendicular", "Usuario: el pistón trabaja torcido y gasta el cilindro.", 7,
     "Viruta bajo la cara de apoyo", "Soplado automático de los apoyos", 3, "Sensor de asiento: la máquina no arranca", 3, ["100-2", "100-5"], NO, "", "", 3, 3),
    ("100-c", 100, "Medio", [5, 12], "Posición del agujero chico o de los bulones fuera de medida", "Usuario: cambia la compresión y el pistón trabaja torcido.", 7,
     "El refrigerante se calienta y cambia la distancia entre husillos", "Refrigerante a 20 ±1 °C", 3, "Máquina de coordenadas por muestreo", 5,
     ["100-2", "100-6", "130-2"],
     "Justificación: 1 °C mueve 1,6 µm en 137 mm, contra 50 µm de tolerancia.", "Ingeniería de proceso", J, 3, 5),
    ("100-d", 100, "Máquina", [7], "Agujero chico rugoso", "Usuario: desgaste temprano del perno.", 6, "Inserto astillado",
     "Cambio de inserto por cantidad de piezas", 4, "Rugosímetro por muestreo", 5, ["100-4"], NO, "", "", 4, 5),
    ("110-a", 110, "Máquina", [1], "Diámetro del agujero grande fuera de medida", FUNDE, 8, "Los dos husillos trabajan con correcciones distintas",
     "Una sola corrección para los dos husillos", 6, "Una sola carta para los dos husillos, que no muestra la diferencia", 6, ["110-1", "110-4", "130-1"],
     "Corregir y arrancar cada husillo por separado con el anillo patrón, y llevar una carta por husillo. Queda en media: la inspección al 100% sigue hasta cerrar el lanzamiento seguro.",
     "Ingeniería de proceso", C, 3, 5),
    ("110-b", 110, "Máquina", [1], "Diámetro del agujero grande fuera de medida", FUNDE, 8, "Las piedras se gastan y el diámetro se corre",
     "Compensación por cantidad de piezas", 4, "Calibre neumático con aviso luminoso y carta por husillo", 5, ["110-1"],
     "Justificación: la carta por husillo muestra la deriva antes de llegar al límite.", "Ingeniería de proceso", J, 4, 5),
    ("110-c", 110, "Método", [2], "Agujero grande cónico o abarrilado", FUNDE, 8, "Carrera de las piedras mal ajustada",
     "Hoja de ajuste por pieza", 4, "Calibre neumático a 3 alturas y medidor de forma", 5, ["110-2", "130-3"],
     "Cargar el ajuste con el código de pieza y hacer el estudio de capacidad de la cilindricidad.", "Ingeniería de proceso", A, 3, 5),
    ("110-d", 110, "Material", [3], "Agujero grande rugoso", "Usuario: el cojinete asienta mal y se calienta.", 7, "Piedras embotadas",
     "Cambio de piedras por cantidad de piezas", 3, "Rugosímetro por muestreo", 5, ["110-3"],
     "Justificación: la rugosidad cambia despacio y se mide en los dos husillos cada turno.", "Calidad", J, 3, 5),
    ("110-e", 110, "Medición", [1], "Se acepta una pieza mala o se rechaza una buena", FUNDE, 8, "Se mide la pieza caliente: 1 °C cambia 0,5 µm",
     "Pieza y patrón esperan juntos antes de medir", 4, "Termómetro de contacto en cada muestra", 6, ["110-5"],
     "Sensor de temperatura en el calibre, que bloquea la lectura.", "Calidad", A, 3, 3),
    ("120-a", 120, "Máquina", [16], "Queda viruta, rebaba o una arista viva", "Usuario: la partícula raya el cojinete y el motor falla.", 8, "Boquilla o filtro tapados",
     "Cambio de filtro semanal", 4, "Revisión visual y manómetro por muestreo", 6, ["120-1", "120-2"],
     "Sensor de presión que detiene la lavadora.", "Mantenimiento", A, 3, 3),
    ("130-a", 130, "Medición", [1, 4], "Se acepta una pieza mala", FUNDE, 8, "Calibre neumático fuera de cero",
     "Anillos patrón al inicio y cada 2 h", 3, "Una pieza por turno comparada en la máquina de coordenadas", 5, ["130-1", "130-4"],
     "Justificación: el estudio de medición cumple y el cero se controla cada 2 h.", "Calidad", J, 3, 5),
    ("130-b", 130, "Método", [], "Una pieza rechazada vuelve al flujo", FUNDE, 8, "Se mezcla con las buenas",
     "Caja roja con llave", 3, "Conteo de rechazadas al cierre del turno", 8, ["130-1", "140-1"],
     "Que la etiqueta salga solo si ese código tiene medición aprobada.", "Calidad", A, 3, 3),
    ("140-a", 140, "Método", [], "La pieza llega oxidada", "Cliente: hay que limpiarla antes de montar.", 5, "Falta aceite protector",
     "Instrucción con foto en el puesto", 3, "Revisión visual por muestreo", 8, ["140-2"], NO, "", "", 3, 8),
    ("140-b", 140, "Mano de obra", [19], "Se envía una biela sin código legible", "Cliente: se pierde la trazabilidad.", 6, "Código tapado o dañado",
     "Código en zona protegida", 2, "La etiqueta sale solo con la lectura", 3, ["140-1"], NO, "", "", 2, 3),
]

# --------------------------------------------------------------- Prioridad de acción
# Filas: ocurrencia 1, 2-3, 4-5, 6-7, 8-10. Letras: detección 1, 2-4, 5-6, 7-10.
CORTES_S, CORTES_O, CORTES_D = (1, 2, 4, 7, 9), (1, 2, 4, 6, 8), (1, 2, 5, 7)
TABLA_AP = {
    1: ("LLLL", "LLLL", "LLLL", "LLLL", "LLLL"),
    2: ("LLLL", "LLLL", "LLLL", "LLLL", "LLMM"),
    4: ("LLLL", "LLLL", "LLLM", "LMMM", "MMHH"),
    7: ("LLLL", "LLMM", "MMMH", "MHHH", "HHHH"),
    9: ("LLLL", "LLMH", "MHHH", "HHHH", "HHHH"),
}
NOMBRE_AP = {"H": "Alta", "M": "Media", "L": "Baja"}


def prioridad(s, o, d):
    """Prioridad de acción AIAG-VDA: Alta, Media o Baja."""
    fs = max(c for c in CORTES_S if c <= s)
    fo = max(i for i, c in enumerate(CORTES_O) if c <= o)
    fd = max(i for i, c in enumerate(CORTES_D) if c <= d)
    return NOMBRE_AP[TABLA_AP[fs][fo][fd]]


ESCALAS = [
    # nivel, severidad, ocurrencia, detección (solo los niveles usados, en palabras propias)
    ("10", "Puede afectar la seguridad de quien maneja", "No usado", "No usado"),
    ("8", "Se pierde la función principal: el motor deja de andar", "No usado", "Método sin eficacia demostrada"),
    ("7", "La función principal empeora, o se descarta parte de la producción", "No usado", "No usado"),
    ("6", "Falla una función secundaria, o se retrabaja fuera de línea", "Alta: la prevención funciona a medias", "Control manual o visual que funciona"),
    ("5", "Molestia, o retrabajo parcial", "No usado", "Equipo de medición, o aviso semiautomático"),
    ("4", "No usado", "Moderada: la prevención funciona", "Detección automática en una operación posterior"),
    ("3", "No usado", "Baja: la prevención es muy buena", "Detección automática en la misma estación"),
    ("2", "No usado", "Muy baja: la prevención es muy buena", "No usado"),
]

# --------------------------------------------------------------- Los 18 elementos
ELEMENTOS = [
    (1, "Registro de diseño", "Incluido", "Carpeta plano: plano rev. A y modelo STEP"),
    (2, "Cambios de ingeniería", "Propuesto", "Hoja Cambio (SCI-001), sin aprobar"),
    (3, "Aprobación de ingeniería del cliente", "Falta", "No hay cliente: SCI-001 está sin aprobar"),
    (4, "AMFE de diseño", "Falta", "Lo haría el cliente, dueño del diseño"),
    (5, "Diagrama de flujo", "Incluido", "Hoja Flujo"),
    (6, "AMFE de proceso", "Incluido", "Hoja AMFE"),
    (7, "Plan de control", "Incluido", "Hoja Plan de control"),
    (8, "Estudio del sistema de medición", "Parcial", "Hoja Medición: solo el calibre del agujero grande"),
    (9, "Resultados dimensionales", "Falta", "No hay piezas físicas"),
    (10, "Ensayos de material y desempeño", "Falta", "No hay piezas físicas"),
    (11, "Estudios iniciales de proceso", "Parcial", "Hojas Capacidad 1 y 2: solo el diámetro del agujero grande"),
    (12, "Documentación del laboratorio", "Falta", "No hay laboratorio"),
    (13, "Aprobación de apariencia", "No aplica", "La biela no tiene requisitos de apariencia"),
    (14, "Piezas de muestra", "Falta", "No hay piezas físicas"),
    (15, "Muestra patrón", "Falta", "No hay piezas físicas"),
    (16, "Medios de control", "Falta", "Los calibres son supuestos"),
    (17, "Requisitos específicos del cliente", "No aplica", "No hay cliente"),
    (18, "Portada PSW", "Incluido", "Hoja PSW, sin firma"),
]

# ------------------------------------------- Lo que falta para presentarlo de verdad
PENDIENTES = [
    "Aprobación del cliente para el cambio SCI-001.",
    "Investigar la señal de la carta del husillo 1 en el segundo estudio y confirmar con otra corrida.",
    "Estudios de capacidad de las otras características críticas (2, 4, 5 y 6) y de las propuestas que se miden (20 y 22).",
    "Estudios de medición del resto de los instrumentos.",
    "Piezas físicas: resultados dimensionales, ensayos de material y muestras.",
]

# ---------------------------------------------------------------------- Supuestos
SUPUESTOS = [
    # tema, supuesto, por qué, qué lo cambiaría
    ("Plano", "Todas las medidas menos dos: solo la distancia de 137 mm y el perno de 20 mm tienen fuente",
     "El plano es una propuesta de estudio", "Un plano real"),
    ("Cambio", "SCI-001 se usa como si estuviera aprobado", "Sin él, la tapa no tiene cómo ubicarse", "La respuesta del cliente"),
    ("Cambio", "28 a 34 HRC, bujes de Ø8,5, planitud de 0,01 y par de 25 N·m", "Hacen falta valores para poder controlar; las cuentas están en la hoja Cambio",
     "Cálculo de fatiga y ensayo de la unión"),
    ("Planta", "Compra la forja ya tratada y hace todo el mecanizado", "El estudio se centra en el agujero grande", "Una planta que forje"),
    ("Planta", "600 motores por día, 3 bielas por motor, 2 turnos de 7,5 h útiles", "Es una producción de ejemplo", "La demanda real"),
    ("Planta", "Máquinas, secuencia y medidas intermedias", "Siguen el proceso tradicional de tapa cortada: cortar, rectificar la unión, montar, mandrinar y bruñir",
     "La hoja de ruta de un fabricante"),
    ("AMFE", "Puntajes de severidad, ocurrencia y detección", "Criterio propio con las escalas AIAG-VDA; lo normal es que los acuerde un equipo", "Historial de fallas"),
    ("Medición", "Error del calibre neumático: 0,15 µm de repetibilidad, 0,08 µm entre operarios y 0,1 µm de sesgo",
     "Valores de trabajo para un calibre de alta resolución", "Un estudio con el calibre real"),
    ("Capacidad", "Variación del bruñido: 1,2 µm entre piezas seguidas y 0,35 µm entre muestras", "Da un proceso que puede cumplir si está bien ajustado",
     "Datos de una bruñidora real"),
    ("Capacidad", "Las medidas siguen una distribución normal", "Es la elección más simple; un agujero real puede dar otra forma", "Datos reales"),
    ("Criterios", "1,67 y 1,33 para capacidad; 10% y 30% para medición; 5 categorías",
     "Salen de fuentes secundarias: los manuales AIAG son pagos y no se consultaron", "Los manuales o el requisito del cliente"),
]


def caracteristica(n):
    return next(c for c in CARACTERISTICAS if c[0] == n)


def operacion(n):
    return next(o for o in OPERACIONES if o[0] == n)


def segundos_por_pieza():
    return TURNOS * HORAS_TURNO * 3600 / (MOTORES_DIA * BIELAS_MOTOR)
