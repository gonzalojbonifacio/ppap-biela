"""Arma PPAP-biela.xlsx a partir de contenido.py y de los datos simulados.

Los estudios y la prioridad del AMFE quedan como fórmulas de Excel: si cambias
una medición o un puntaje, el libro se recalcula solo.
"""
import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import CharacterProperties, Font as FuenteGrafico, Paragraph, ParagraphProperties
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.pagebreak import Break

import contenido as c
import estadistica as e
import simular
import verdad as v

SALIDA = Path(__file__).resolve().parent.parent / "PPAP-biela.xlsx"

TINTA, GRIS, LINEA, FONDO, ACENTO = "191919", "666666", "C2C2C2", "EEF2F6", "1F3A5F"
AZUL, NARANJA, VERDE = "257DE0", "F47230", "00B894"
borde = Border(*[Side(style="thin", color=LINEA)] * 4)
relleno = lambda h: PatternFill("solid", start_color=h, end_color=h)
centro = Alignment(horizontal="center", vertical="center", wrap_text=True)
izq = Alignment(horizontal="left", vertical="center", wrap_text=True)
TIPO = {"O": "○", "I": "□", "OI": "○ □", "A": "▽"}
LEYENDA = "○ operación   □ inspección   ▽ almacén   Entre corchetes: características que quedan terminadas ahí. C = crítica, P = propuesta como crítica"


def fuente(tam=9, negrita=False, color=TINTA, **k):
    return Font(name="Arial", size=tam, bold=negrita, color=color, **k)


def poner(ws, ref, valor, tam=9, negrita=False, color=TINTA, al=izq, fondo=None, marco=False, formato=None):
    x = ws[ref] if isinstance(ref, str) else ws.cell(*ref)
    x.value, x.font, x.alignment = valor, fuente(tam, negrita, color), al
    if fondo:
        x.fill = relleno(fondo)
    if marco:
        x.border = borde
    if formato:
        x.number_format = formato
    return x


def unir(ws, f1, c1, f2, c2, valor, marco=False, **k):
    """Une celdas y les pone borde a todas."""
    if (f1, c1) != (f2, c2):
        ws.merge_cells(start_row=f1, start_column=c1, end_row=f2, end_column=c2)
    if marco:
        for f in range(f1, f2 + 1):
            for col in range(c1, c2 + 1):
                ws.cell(f, col).border = borde
    return poner(ws, (f1, c1), valor, **k)


def alto(textos_anchos, tam=8, minimo=15):
    """Alto de fila para que entre el texto: pares (texto, ancho de columna)."""
    por_unidad = 9.6 / tam          # caracteres de Arial por unidad de ancho
    lineas = 1
    for texto, ancho in textos_anchos:
        cabe = max(1, ancho * por_unidad)
        n = 0
        for parrafo in str(texto).split("\n"):
            usado, n = 0, n + 1
            for palabra in parrafo.split():
                if usado and usado + len(palabra) + 1 > cabe:
                    usado, n = 0, n + 1
                usado += len(palabra) + 1
                n += int(usado // (cabe + 1))
        lineas = max(lineas, n)
    return max(minimo, lineas * tam * 1.32 + 5)


def hoja(wb, nombre, titulo, anchos, papel=9, vertical=False, escala=None, cortes=()):
    ws = wb.create_sheet(nombre)
    ws.sheet_view.showGridLines = False
    for i, a in enumerate(anchos, 1):
        ws.column_dimensions[L(i)].width = a
    poner(ws, "A1", titulo, 14, True, ACENTO, Alignment(vertical="center"))
    poner(ws, "A2", c.AVISO, 8, True, "A33A00", Alignment(vertical="center"))
    ws.row_dimensions[1].height = 24
    ws.page_setup.orientation = "portrait" if vertical else "landscape"
    ws.page_setup.paperSize = papel     # 9 = A4, 8 = A3
    if escala:      # con escala fija, Excel respeta los cortes de página
        ws.page_setup.scale = escala
        for f in cortes:
            ws.row_breaks.append(Break(id=f))
    else:
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top, ws.page_margins.bottom = 0.5, 0.6
    ws.oddFooter.left.text, ws.oddFooter.left.size = "SIMULADO. Ejercicio de estudio, no es un PPAP real", 8
    ws.oddFooter.right.text, ws.oddFooter.right.size = f"{nombre}, página &P", 8
    return ws


def tabla(ws, fila, cabecera, filas, anchos, tam=8, centradas=(), formatos=None, negritas=()):
    """Escribe una tabla con cabecera y devuelve la primera fila libre."""
    for i, t in enumerate(cabecera, 1):
        poner(ws, (fila, i), t, tam, True, "FFFFFF", centro, ACENTO, True)
    ws.row_dimensions[fila].height = alto(list(zip(cabecera, anchos)), tam) + 4
    for datos in filas:
        fila += 1
        for i, t in enumerate(datos, 1):
            poner(ws, (fila, i), t, tam, i in negritas, al=centro if i in centradas else izq, marco=True, formato=(formatos or {}).get(i))
        ws.row_dimensions[fila].height = alto([(t, a) for t, a in zip(datos, anchos) if not str(t).startswith("=")], tam)
    return fila + 1


def con_clase(n):
    clase = c.caracteristica(n)[4]
    return f"{n} {clase}".strip()


def nombres(ns, proceso=""):
    partes = [f"{n}. {c.caracteristica(n)[1]}" for n in ns]
    return "\n".join(partes + ([proceso] if proceso else [])) or "Característica de proceso"


def clase_de(ns):
    clases = {c.caracteristica(n)[4] for n in ns}
    return "C" if "C" in clases else "P" if "P" in clases else ""


# ------------------------------------------------------------------- Documentos
def hoja_caracteristicas(wb):
    anchos = [6, 38, 27, 21, 8, 11, 20, 24, 27]
    ws = hoja(wb, "Características", "Características y dónde se controlan", anchos)
    filas = []
    for n, nombre, esp, lim, clase, op, origen in c.CARACTERISTICAS:
        filas.append((n, nombre, esp, lim, clase, op, ", ".join(p[0] for p in c.PLAN if n in p[2]),
                      ", ".join(a[0] for a in c.AMFE if n in a[3]), origen))
    f = tabla(ws, 4, ["N.º", "Característica", "Especificación", "Límites", "Clase", "Queda terminada en", "Filas del plan de control",
                      "Filas del AMFE", "De dónde sale"], filas, anchos, centradas=(1, 5, 6), negritas=(1, 5))
    unir(ws, f + 1, 1, f + 1, 9, "Clase C: crítica. Clase P: propuesta como crítica al cliente, porque su falla tiene severidad 10 o porque ubica la tapa. "
         "Las cotas básicas de 137 y 55,4 mm no llevan tolerancia propia: las controlan las posiciones 5 y 12.", tam=8, color=GRIS)
    ws.row_dimensions[f + 1].height = 26
    ws.freeze_panes, ws.print_title_rows = "C5", "4:4"


def hoja_cambio(wb):
    anchos = [8, 42, 52, 66]
    ws = hoja(wb, "Cambio", "Pedido de cambio de ingeniería SCI-001", anchos)
    poner(ws, "A3", "Estado: propuesto, sin aprobar. El resto del paquete se arma como si estuviera aprobado.", 9, True, al=Alignment(vertical="center"))
    f = tabla(ws, 5, ["Hueco", "Qué le falta al plano", "Qué se propone", "Razón o cuenta"], c.CAMBIO, anchos, tam=9, centradas=(1,), negritas=(1,))
    unir(ws, f + 1, 1, f + 1, 4, "Los números entre paréntesis son los de la hoja Características. El plano no se modificó.", tam=8, color=GRIS)


def hoja_flujo(wb):
    ws = hoja(wb, "Flujo", "Diagrama de flujo del proceso", [5.2] * 29)
    ws.page_setup.fitToHeight = 1
    seg = c.segundos_por_pieza()
    unir(ws, 3, 1, 3, 29, f"{c.PIEZA}. Producción supuesta: {f'{c.MOTORES_DIA * c.BIELAS_MOTOR:,}'.replace(',', '.')} bielas por día en {c.TURNOS} turnos, una cada {seg:.0f} segundos.", tam=9)
    # Diagrama: cada operación es un bloque de celdas; 5 por fila.
    color = {"O": "E3EEFB", "OI": "E3EEFB", "I": "FDEBDD", "A": "EDEDED"}
    fila = 5
    for i, (n, tipo, nombre, *_r) in enumerate(c.OPERACIONES):
        col = (i % 5) * 6 + 1
        propias = [con_clase(k[0]) for k in c.CARACTERISTICAS if k[5] == n]
        texto = f"{TIPO[tipo]}  {n}\n{nombre}" + (f"\n[{', '.join(propias)}]" if propias else "")
        unir(ws, fila, col, fila, col + 4, texto, marco=True, tam=9, negrita=n == 110, al=centro, fondo=color[tipo])
        if n != c.OPERACIONES[-1][0]:
            if i % 5 < 4:
                poner(ws, (fila, col + 5), "→", 12, True, ACENTO, centro)
            else:
                unir(ws, fila + 1, 1, fila + 1, 29, f"↓ sigue en la operación {c.OPERACIONES[i + 1][0]}", tam=8, color=GRIS, al=Alignment(horizontal="left", vertical="center"))
        if i % 5 == 4 or n == c.OPERACIONES[-1][0]:
            ws.row_dimensions[fila].height = 66
            ws.row_dimensions[fila + 1].height = 15
            fila += 2
    unir(ws, fila, 1, fila, 29, LEYENDA, tam=8, color=GRIS)
    ws.row_dimensions[fila].height = 15
    fila += 2
    tramos = [(1, 2, "Op."), (3, 4, "Símbolo"), (5, 11, "Operación"), (12, 18, "Máquina o medio"), (19, 22, "Características terminadas"), (23, 29, "Si no cumple")]
    for a, b, t in tramos:
        unir(ws, fila, a, fila, b, t, marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    ws.row_dimensions[fila].height = 18
    for n, tipo, nombre, maquina, reaccion in c.OPERACIONES:
        fila += 1
        propias = ", ".join(con_clase(k[0]) for k in c.CARACTERISTICAS if k[5] == n)
        for (a, b, _t), x in zip(tramos, (n, TIPO[tipo], nombre, maquina, propias or "Ninguna", reaccion)):
            unir(ws, fila, a, fila, b, x, marco=True, tam=8, negrita=a == 1, al=centro if a in (1, 3, 19) else izq)
        ws.row_dimensions[fila].height = alto([(nombre, 36), (maquina, 36), (reaccion, 36), (propias, 20)])


def formula_ap(s, o, d):
    """Busca la prioridad en la tabla de la hoja Criterios."""
    return (f"=INDEX(Criterios!$D$18:$G$42,(MATCH({s},{{1,2,4,7,9}},1)-1)*5+MATCH({o},{{1,2,4,6,8}},1),MATCH({d},{{1,2,5,7}},1))")


def color_ap(ws, rango):
    for texto, fondo in (("Alta", "F6C9C9"), ("Media", "FCE7B8"), ("Baja", "D5EFD9")):
        ws.conditional_formatting.add(rango, CellIsRule(operator="equal", formula=[f'"{texto}"'], fill=relleno(fondo)))


def hoja_amfe(wb):
    anchos = [7, 5, 17, 10, 19, 20, 27, 5, 19, 20, 5, 21, 5, 8, 10, 31, 14, 12, 5, 5, 5, 8]
    ws = hoja(wb, "AMFE", "AMFE de proceso", anchos, papel=8)
    poner(ws, "A3", "Revisión 2, posterior al primer estudio de capacidad: agrega la fila 110-a. S, O y D son puntajes supuestos; la prioridad se calcula con la tabla de la hoja Criterios.",
          9, al=Alignment(vertical="center"))
    cab = ["Fila", "Op.", "Operación", "Origen (4M)", "Característica", "Modo de falla", "Efecto", "S", "Causa", "Prevención actual", "O", "Detección actual",
           "D", "Prioridad", "Filas del plan", "Acción o justificación", "Responsable", "Estado", "S final", "O final", "D final", "Prioridad final"]
    filas = []
    for i, a in enumerate(c.AMFE):
        f = 6 + i
        filas.append((a[0], a[1], c.operacion(a[1])[2], a[2], nombres(a[3]), a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11],
                      formula_ap(f"H{f}", f"K{f}", f"M{f}"), ", ".join(a[12]), a[13], a[14], a[15], f"=H{f}", a[16], a[17],
                      formula_ap(f"S{f}", f"T{f}", f"U{f}")))
    fin = tabla(ws, 5, cab, filas, anchos, centradas=(1, 2, 8, 11, 13, 14, 15, 18, 19, 20, 21, 22), negritas=(1, 14, 22)) - 1
    color_ap(ws, f"N6:N{fin}")
    color_ap(ws, f"V6:V{fin}")
    poner(ws, (fin + 2, 1), "Resumen", 9, True)
    for i, t in enumerate(("Alta", "Media", "Baja")):
        poner(ws, (fin + 3 + i, 1), t, 9)
        poner(ws, (fin + 3 + i, 3), f'=COUNTIF(N6:N{fin},A{fin + 3 + i})&" antes, "&COUNTIF(V6:V{fin},A{fin + 3 + i})&" después"', 9)
    poner(ws, (fin + 6, 1), "Abiertas", 9)
    poner(ws, (fin + 6, 3), f'=COUNTIF(R6:R{fin},"Abierta")', 9, al=Alignment(horizontal="left"))
    ws.freeze_panes, ws.print_title_rows = "D6", "5:5"
    return f"AMFE!$C${fin + 6}"


def hoja_plan(wb):
    anchos = [8, 6, 22, 24, 8, 36, 7, 30, 30, 26, 26, 28, 32, 18]
    ws = hoja(wb, "Plan de control", "Plan de control", anchos, papel=8)
    poner(ws, "A3", "Fase: lanzamiento seguro (controles reforzados al arrancar) y producción. Se pasa a producción después de 90 días sin problemas en el cliente ni en los controles reforzados.",
          9, al=Alignment(vertical="center"))
    cab = ["Fila", "Op.", "Operación", "Máquina o medio", "N.º", "Característica", "Clase", "Especificación", "Medición", "Muestra: lanzamiento seguro",
           "Muestra: producción", "Método de control", "Reacción", "Responsable"]
    filas = []
    for ident, op, ns, proceso, esp, tec, seguro, prod, metodo, reaccion, resp in c.PLAN:
        filas.append((ident, op, c.operacion(op)[2], c.operacion(op)[3], ", ".join(map(str, ns)), nombres(ns, proceso) if ns else proceso, clase_de(ns),
                      esp, tec, seguro, prod, metodo, reaccion, resp))
    tabla(ws, 5, cab, filas, anchos, centradas=(1, 2, 5, 7), negritas=(1, 7))
    ws.freeze_panes, ws.print_title_rows = "D6", "5:5"


def hoja_criterios(wb):
    anchos = [12, 40, 34, 16, 16, 16, 16]
    ws = hoja(wb, "Criterios", "Criterios usados", anchos, vertical=True)
    poner(ws, "A4", "Escalas del AMFE: solo los niveles que se usaron, en palabras propias", 10, True, al=Alignment(vertical="center"))
    for i, t in enumerate(("Puntaje", "Severidad (S)", "Ocurrencia (O)", "Detección (D)"), 1):
        poner(ws, (5, i), t, 8, True, "FFFFFF", centro, ACENTO, True)
    ws.merge_cells("D5:G5")
    for i, (p, s, o, d) in enumerate(c.ESCALAS):
        f = 6 + i
        for j, t in enumerate((int(p), s, o), 1):
            poner(ws, (f, j), t, 8, j == 1, al=centro if j == 1 else izq, marco=True)
        unir(ws, f, 4, f, 7, d, marco=True, tam=8)
        ws.row_dimensions[f].height = alto([(s, 40), (o, 34), (d, 64)])
    poner(ws, "A15", "Prioridad de acción AIAG-VDA", 10, True, al=Alignment(vertical="center"))
    unir(ws, 16, 1, 17, 1, "Severidad", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    unir(ws, 16, 2, 17, 3, "Ocurrencia", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    unir(ws, 16, 4, 16, 7, "Detección", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    for j, t in enumerate(("1", "2 a 4", "5 a 6", "7 a 10")):
        poner(ws, (17, 4 + j), t, 8, True, "FFFFFF", centro, ACENTO, True)
    f = 18
    for s, nombre_s in ((1, "1"), (2, "2 a 3"), (4, "4 a 6"), (7, "7 a 8"), (9, "9 a 10")):
        unir(ws, f, 1, f + 4, 1, nombre_s, marco=True, tam=8, negrita=True, al=centro)
        for i, nombre_o in enumerate(("1", "2 a 3", "4 a 5", "6 a 7", "8 a 10")):
            unir(ws, f, 2, f, 3, nombre_o, marco=True, tam=8, al=centro)
            for j, x in enumerate(c.TABLA_AP[s][i]):
                poner(ws, (f, 4 + j), c.NOMBRE_AP[x], 8, al=centro, marco=True)
            f += 1
    color_ap(ws, "D18:G42")
    unir(ws, 43, 1, 43, 7, "Alta: hay que mejorar o justificar. Media: conviene mejorar o justificar. Baja: es opcional.", tam=8, color=GRIS)
    poner(ws, "A45", "Límites de los estudios (las hojas de medición y capacidad leen estas celdas)", 10, True, al=Alignment(vertical="center"))
    limites = [("Límite inferior del agujero grande, µm sobre 44 mm", c.LEI, "0.0"), ("Límite superior, µm sobre 44 mm", c.LES, "0.0"),
               ("Índice mínimo para aceptar el estudio inicial", 1.67, "0.00"), ("Índice mínimo para que lo decida el cliente", 1.33, "0.00"),
               ("Medición aceptable: hasta", 0.10, "0%"), ("Medición aceptable según el uso: hasta", 0.30, "0%"), ("Categorías distinguibles, mínimo", 5, "0")]
    for i, (t, x, fmt) in enumerate(limites):
        unir(ws, 46 + i, 1, 46 + i, 3, t, marco=True, tam=8)
        poner(ws, (46 + i, 4), x, 8, True, "0000FF", centro, marco=True, formato=fmt)
    unir(ws, 54, 1, 54, 7, "Los manuales AIAG son pagos y no se consultaron: las escalas y los límites salen de fuentes secundarias. La tabla de prioridad se contrastó con una "
         "presentación que la reproduce (98 de 100 celdas iguales) y con un artículo que publicó cuántas combinaciones al azar dan alta, media y baja "
         "(Barsalou, 2022): sus conteos coinciden con esta versión.", tam=8, color=GRIS)
    ws.row_dimensions[54].height = 40


LEI, LES, IDX, IDX_MIN, GRR_OK, GRR_MAX, NDC = (f"Criterios!$D${46 + i}" for i in range(7))


# ----------------------------------------------------------------------- Gráficos
def letra(tam=800, negrita=False, color=GRIS):
    cp = CharacterProperties(sz=tam, b=negrita, solidFill=color, latin=FuenteGrafico(typeface="Arial"))
    return RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])


def vestir(g, titulo, ancho, alto_cm, eje_x, eje_y, minimo=None, maximo=None, unidad=None):
    from openpyxl.chart.title import Title
    from openpyxl.chart.text import Text
    from openpyxl.drawing.text import RegularTextRun

    def rotulo(t, tam, negrita, color):
        cp = CharacterProperties(sz=tam, b=negrita, solidFill=color, latin=FuenteGrafico(typeface="Arial"))
        x = Title(tx=Text(rich=RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), r=[RegularTextRun(rPr=cp, t=t)])])))
        x.overlay = False
        return x

    g.title = rotulo(titulo, 1000, True, TINTA)
    g.x_axis.title, g.y_axis.title = rotulo(eje_x, 800, False, GRIS), rotulo(eje_y, 800, False, GRIS)
    g.width, g.height, g.roundedCorners = ancho, alto_cm, False
    g.legend.position, g.legend.overlay, g.legend.txPr = "b", False, letra()
    for eje in (g.x_axis, g.y_axis):
        eje.delete, eje.txPr = False, letra()
        eje.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill=LINEA, w=9525))
    g.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E7E7E7", w=6350))
    g.y_axis.number_format, g.x_axis.tickLblPos = "0", "low"
    g.y_axis.scaling.min, g.y_axis.scaling.max, g.y_axis.majorUnit = minimo, maximo, unidad


def linea(serie, color, ancho=19050, guion=None, marca=False):
    serie.graphicalProperties.line.solidFill = color
    serie.graphicalProperties.line.width = ancho
    serie.graphicalProperties.line.dashStyle = guion
    serie.smooth = False
    serie.marker.symbol = "circle" if marca else "none"
    if marca:
        serie.marker.size = 6
        serie.marker.graphicalProperties = GraphicalProperties(solidFill=color, ln=LineProperties(solidFill="FFFFFF", w=6350))


def grafico_carta(ws, donde, titulo, cab, fin, col_dato, cols_limites, color, eje_y, maximo, unidad, minimo=0):
    g = LineChart()
    g.add_data(Reference(ws, min_col=col_dato, min_row=cab, max_row=fin), titles_from_data=True)
    for col in cols_limites:
        g.add_data(Reference(ws, min_col=col, min_row=cab, max_row=fin), titles_from_data=True)
    g.set_categories(Reference(ws, min_col=1, min_row=cab + 1, max_row=fin))
    linea(g.series[0], color, marca=True)
    for s, col in zip(g.series[1:], cols_limites):
        linea(s, GRIS, 12700, None if ws.cell(cab, col).value in ("Promedio", "Rango medio") else "dash")
    vestir(g, titulo, 9.3, 7.4, "Muestra", eje_y, minimo, maximo, unidad)
    ws.add_chart(g, donde)


def grafico_histograma(ws, donde, titulo, cab, fin):
    g = BarChart()
    g.type, g.grouping, g.overlap, g.gapWidth = "col", "stacked", 100, 12
    g.add_data(Reference(ws, min_col=3, max_col=4, min_row=cab, max_row=fin), titles_from_data=True)
    g.set_categories(Reference(ws, min_col=1, min_row=cab + 1, max_row=fin))
    for s, color in zip(g.series, (AZUL, NARANJA)):
        s.graphicalProperties = GraphicalProperties(solidFill=color, ln=LineProperties(solidFill="FFFFFF", w=9525))
    vestir(g, titulo, 9.3, 7.4, "Diámetro desde…, µm sobre 44 mm", "Piezas", 0)
    ws.add_chart(g, donde)


# ------------------------------------------------------------- Estudio de medición
def hoja_medicion(wb, d, sigma):
    ws = hoja(wb, "Medición", "Estudio del sistema de medición: calibre neumático del agujero grande", [22] + [9.5] * 13, escala=90, cortes=(29,))
    unir(ws, 3, 1, 3, 14, "Medidas SIMULADAS, en µm por encima de 44,000 mm. 10 piezas de la corrida, 3 operarios y 3 repeticiones, en orden al azar. Resolución: 0,1 µm. “Del proceso” compara con la variación del segundo estudio de capacidad.", tam=9)
    ws.row_dimensions[3].height = 26
    f0, k = 32, 0       # tabla de datos
    poner(ws, (f0 - 2, 1), "Datos", 10, True, al=Alignment(vertical="center"))
    cab = ["Pieza"] + [f"{o}{r}" for o in "ABC" for r in (1, 2, 3)] + ["Media A", "Media B", "Media C", "Media pieza"]
    filas = []
    for i in range(10):
        f = f0 + i
        filas.append([f"Pieza {d['piezas'][i]}"] + [round(float(x), 1) for x in d["medicion"][i].ravel()]
                     + [f"=AVERAGE(B{f}:D{f})", f"=AVERAGE(E{f}:G{f})", f"=AVERAGE(H{f}:J{f})", f"=AVERAGE(B{f}:J{f})"])
    tabla(ws, f0 - 1, cab, filas, [20] + [9.5] * 13, centradas=range(2, 15), formatos={**{i: "0.0" for i in range(2, 11)}, **{i: "0.00" for i in range(11, 15)}})
    f1 = f0 + 9
    todo, med = f"$B${f0}:$J${f1}", lambda col: f"{col}{f0}:{col}{f1}"
    poner(ws, (f1 + 1, 1), "Media del operario", 8, True, marco=True)
    for col, ran in (("K", "B:D"), ("L", "E:G"), ("M", "H:J")):
        a, b = ran.split(":")
        poner(ws, f"{col}{f1 + 1}", f"=AVERAGE({a}{f0}:{b}{f1})", 8, True, al=centro, marco=True, formato="0.00")

    # Análisis de varianza
    poner(ws, "A7", "Análisis de varianza", 10, True, al=Alignment(vertical="center"))
    for i, t in enumerate(("Fuente", "Suma de cuadrados", "", "Grados de libertad", "", "Cuadrado medio", ""), 1):
        poner(ws, (8, i), t, 8, True, "FFFFFF", centro, ACENTO, True)
    for a, b in (("B8", "C8"), ("D8", "E8"), ("F8", "G8")):
        ws.merge_cells(f"{a}:{b}")
    anova = [("Pieza", f"=9*DEVSQ({med('N')})", 9), ("Operario", f"=30*DEVSQ(K{f1 + 1}:M{f1 + 1})", 2),
             ("Pieza × operario", f"=3*DEVSQ(K{f0}:M{f1})-B9-B10", 18), ("Repetición", f"=DEVSQ({todo})-3*DEVSQ(K{f0}:M{f1})", 60)]
    for i, (t, ss, gl) in enumerate(anova):
        f = 9 + i
        poner(ws, (f, 1), t, 8, marco=True)
        unir(ws, f, 2, f, 3, ss, marco=True, tam=8, al=centro, formato="0.000")
        unir(ws, f, 4, f, 5, gl, marco=True, tam=8, al=centro)
        unir(ws, f, 6, f, 7, f"=B{f}/D{f}", marco=True, tam=8, al=centro, formato="0.0000")
    poner(ws, "A13", "p de la interacción", 8, marco=True)
    unir(ws, 13, 2, 13, 3, "=FDIST(F11/F12,D11,D12)", marco=True, tam=8, al=centro, formato="0.00")
    unir(ws, 13, 4, 13, 7, '=IF(B13>0.25,"No influye: se suma a la repetición","Influye: se deja aparte")', marco=True, tam=8)
    poner(ws, "A14", "Error combinado", 8, marco=True)
    unir(ws, 14, 2, 14, 3, "=IF(B13>0.25,(B11+B12)/(D11+D12),F11)", marco=True, tam=8, al=centro, formato="0.0000")

    # Resultado
    poner(ws, "I7", "Resultado", 10, True, al=Alignment(vertical="center"))
    for a, b, t in ((9, 11, "Componente"), (12, 12, "Desvío, µm"), (13, 13, "% de la tolerancia"), (14, 14, "% del proceso")):
        unir(ws, 8, a, 8, b, t, marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    ws.row_dimensions[8].height = 28
    comp = [("Repetibilidad (el calibre)", "=SQRT(IF(B13>0.25,B14,F12))"),
            ("Reproducibilidad (los operarios)", "=SQRT(MAX(0,(F10-B14)/30)+IF(B13>0.25,0,MAX(0,(F11-F12)/3)))"),
            ("Error total de medición", "=SQRT(L9^2+L10^2)")]
    for i, (t, x) in enumerate(comp):
        f = 9 + i
        unir(ws, f, 9, f, 11, t, marco=True, tam=8, negrita=i == 2)
        poner(ws, (f, 12), x, 8, i == 2, al=centro, marco=True, formato="0.000")
        poner(ws, (f, 13), f"=6*L{f}/({LES}-{LEI})", 8, i == 2, al=centro, marco=True, formato="0.0%")
        poner(ws, (f, 14), f"=L{f}/{sigma}", 8, i == 2, al=centro, marco=True, formato="0.0%")
    unir(ws, 12, 9, 12, 11, "Entre las 10 piezas", marco=True, tam=8)
    poner(ws, "L12", "=SQRT(MAX(0,(F9-B14)/9))", 8, al=centro, marco=True, formato="0.000")
    unir(ws, 13, 9, 13, 11, "Categorías: en las 10 piezas / en el proceso", marco=True, tam=8)
    ws.row_dimensions[13].height = 26
    poner(ws, "L13", "=INT(SQRT(2)*L12/L11)", 8, al=centro, marco=True, formato="0")
    poner(ws, "N13", f"=INT(SQRT(2)*SQRT({sigma}^2-L11^2)/L11)", 8, al=centro, marco=True, formato="0")
    poner(ws, "M13", None, marco=True), poner(ws, "M12", None, marco=True), poner(ws, "N12", None, marco=True)
    unir(ws, 14, 9, 14, 11, "Dictamen", marco=True, tam=8, negrita=True)
    ws.row_dimensions[14].height = 26
    dictamen = lambda x: f'=IF({x}<={GRR_OK},"Cumple",IF({x}<={GRR_MAX},"Según el uso","No sirve"))'
    poner(ws, "L14", None, marco=True)
    poner(ws, "M14", dictamen("M11"), 8, True, al=centro, marco=True)
    poner(ws, "N14", dictamen("N11"), 8, True, al=centro, marco=True)

    # Sesgo
    fs = f1 + 4
    poner(ws, (fs - 1, 1), "Sesgo: 25 lecturas del anillo patrón de 44,008 mm (operario A)", 10, True, al=Alignment(vertical="center"))
    for i, x in enumerate(d["anillo"]):
        poner(ws, (fs + i // 13, 2 + i % 13), round(float(x), 1), 8, al=centro, marco=True, formato="0.0")
    ran = f"B{fs}:N{fs + 1}"
    poner(ws, (fs, 1), "Lecturas, µm", 8, marco=True)
    for i, (t, x, fmt) in enumerate((("Valor del anillo, µm", v.ANILLO, "0.0"), ("Sesgo, µm", f"=AVERAGE({ran})-B{fs + 2}", "0.00"),
                                     ("Intervalo de 95%: desde", f"=B{fs + 3}-TINV(0.05,24)*STDEV({ran})/5", "0.00"),
                                     ("hasta", f"=B{fs + 3}+TINV(0.05,24)*STDEV({ran})/5", "0.00"),
                                     ("Sesgo como % de la tolerancia", f"=ABS(B{fs + 3})/({LES}-{LEI})", "0.0%"))):
        poner(ws, (fs + 2 + i, 1), t, 8, marco=True)
        poner(ws, (fs + 2 + i, 2), x, 8, i == 1, al=centro, marco=True, formato=fmt)
    unir(ws, fs + 2, 4, fs + 6, 14, f'=IF(AND(B{fs + 4}<=0,B{fs + 5}>=0),"El sesgo no se distingue de cero.","El intervalo no incluye el cero: el sesgo existe. '
         f'Es "&ROUND(100*B{fs + 6},1)&"% de la tolerancia, así que no cambia ninguna decisión, pero conviene ajustar el cero.")', tam=9)

    unir(ws, 4, 1, 5, 14, '="El calibre "&IF(M11<=' + GRR_OK + ',"sirve para aceptar o rechazar piezas","no alcanza para aceptar o rechazar piezas")&": su error ocupa "&ROUND(100*M11,1)&"% de la tolerancia. '
         'Para seguir el proceso con cartas ocupa "&ROUND(100*N11,1)&"% de su variación"&IF(N11>' + GRR_OK + ',", un valor que se acepta según el uso.",", que también cumple.")', tam=11, negrita=True, color=ACENTO)
    g = LineChart()
    g.add_data(Reference(ws, min_col=11, max_col=13, min_row=f0 - 1, max_row=f1), titles_from_data=True)
    g.set_categories(Reference(ws, min_col=1, min_row=f0, max_row=f1))
    for s, color in zip(g.series, (AZUL, NARANJA, VERDE)):
        linea(s, color, marca=True)
    vestir(g, "Los tres operarios leen casi lo mismo en cada pieza", 25, 7, "Pieza de la corrida", "Media, µm", 0, 16, 4)
    ws.add_chart(g, "A16")
    return dict(tol="Medición!$M$11", proc="Medición!$N$11", dictamen="Medición!$M$14", sesgo=f"Medición!$B${fs + 3}", categorias="Medición!$N$13")


# ------------------------------------------------------------ Estudios de capacidad
def tabla_carta(ws, fila, titulo, minutos, x, rotulos):
    """Datos de una carta X̄-R con límites y señales. Devuelve las referencias."""
    n = x.shape[1]
    k, A, Z = e.CARTAS[n], 3, 2 + n
    m, r = Z + 1, Z + 2
    poner(ws, (fila, 1), titulo, 10, True, al=Alignment(vertical="center"))
    cab = fila + 1
    ini, fin = cab + 1, cab + 25
    M, R = L(m), L(r)
    xb, rb = f"AVERAGE(${M}${ini}:${M}${fin})", f"AVERAGE(${R}${ini}:${R}${fin})"
    cabecera = ["Muestra", "Minuto"] + rotulos + ["Media", "Rango", "Límite inferior", "Promedio", "Límite superior",
                                                    "Rango medio", "Límite sup. del rango", "Señal"]
    li, lc, ls, rm, lr = (L(r + j) for j in range(1, 6))
    filas = []
    for i in range(25):
        f = ini + i
        dato = f"{M}{f}"
        reglas = f'IF(OR({dato}>{ls}{f},{dato}<{li}{f},{R}{f}>{lr}{f}),"Fuera",'
        reglas += f'IF(ABS(SUMPRODUCT(SIGN({M}{f - 7}:{M}{f}-{lc}{f})))=8,"8 de un lado",' if i >= 7 else "("
        reglas += f'IF(ABS(SUMPRODUCT(SIGN({M}{f - 4}:{M}{f}-{M}{f - 5}:{M}{f - 1})))=5,"Tendencia","")' if i >= 5 else '""'
        filas.append([i + 1, minutos[i]] + [round(float(a), 1) for a in x[i]]
                     + [f"=AVERAGE({L(A)}{f}:{L(Z)}{f})", f"=MAX({L(A)}{f}:{L(Z)}{f})-MIN({L(A)}{f}:{L(Z)}{f})",
                        f"={xb}-{k['A2']}*{rb}", f"={xb}", f"={xb}+{k['A2']}*{rb}", f"={rb}", f"={k['D4']}*{rb}", f"={reglas}))"])
    formatos = {i: "0.0" for i in range(2, Z + 1)} | {i: "0.00" for i in range(m, r + 6)}
    ultima = r + 6
    tabla(ws, cab, cabecera, filas, [9] * ultima, centradas=range(1, ultima + 1), formatos=formatos, negritas=(ultima,))
    ws.conditional_formatting.add(f"A{ini}:{L(ultima)}{fin}", FormulaRule(formula=[f'${L(ultima)}{ini}<>""'], fill=relleno("FCE7B8")))
    return dict(cab=cab, ini=ini, fin=fin, col=lambda j: f"{L(A + j)}{ini}:{L(A + j)}{fin}", todo=f"{L(A)}{ini}:{L(Z)}{fin}",
                m=m, r=r, li=r + 1, lc=r + 2, ls=r + 3, rm=r + 4, lr=r + 5, d2=k["d2"], rmedio=rb,
                senales=f'(25-COUNTBLANK({L(ultima)}{ini}:{L(ultima)}{fin}))', senal=L(ultima))


def tabla_indices(ws, fila, columnas):
    """columnas: (rótulo, rangos, carta o None, p de normalidad)."""
    filas = ["Piezas", "Media, µm", "Desvío entre piezas seguidas", "Desvío total", "Cp", "Cpk", "Pp", "Ppk", "Ppk: desde (95%)", "Ppk: hasta (95%)",
             "Piezas fuera de tolerancia", "Muestras con señal", "Normalidad, p (Python)", "Dictamen"]
    unir(ws, fila, 1, fila, 4, "Resultado", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    for i, t in enumerate(filas, 1):
        unir(ws, fila + i, 1, fila + i, 4, t, marco=True, tam=8, negrita=t in ("Ppk", "Dictamen"))
    refs = []
    for j, (rotulo, rangos, carta, p) in enumerate(columnas):
        c1 = 5 + 2 * j
        X = L(c1)
        F = lambda t: f"{X}{fila + 1 + filas.index(t)}"
        ran = ",".join(rangos)
        dentro, media, total, ppk = F("Desvío entre piezas seguidas"), F("Media, µm"), F("Desvío total"), F("Ppk")
        fuera = "+".join(f'COUNTIF({q},">"&{LES})+COUNTIF({q},"<"&{LEI})' for q in rangos)
        valores = [f"=COUNT({ran})", f"=AVERAGE({ran})", f"={carta['rmedio']}/{carta['d2']}" if carta else "–", f"=STDEV({ran})",
                   f"=({LES}-{LEI})/(6*{dentro})" if carta else "–", f"=MIN({LES}-{media},{media}-{LEI})/(3*{dentro})" if carta else "–",
                   f"=({LES}-{LEI})/(6*{total})", f"=MIN({LES}-{media},{media}-{LEI})/(3*{total})",
                   f"={ppk}-NORMSINV(0.975)*SQRT(1/(9*{F('Piezas')})+{ppk}^2/(2*({F('Piezas')}-1)))",
                   f"={ppk}+NORMSINV(0.975)*SQRT(1/(9*{F('Piezas')})+{ppk}^2/(2*({F('Piezas')}-1)))",
                   f"={fuera}", f"={carta['senales']}" if carta else "–", round(p, 3),
                   f'=IF({ppk}>={IDX},IF(N({F("Muestras con señal")})=0,"Cumple","Índice cumple; hay señal"),IF({ppk}>={IDX_MIN},"Decide el cliente","No cumple"))']
        fmts = ["0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0", "0", "0.000", None]
        unir(ws, fila, c1, fila, c1 + 1, rotulo, marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
        for i, (x, fmt) in enumerate(zip(valores, fmts), 1):
            unir(ws, fila + i, c1, fila + i, c1 + 1, x, marco=True, tam=8, negrita=filas[i - 1] in ("Ppk", "Dictamen"), al=centro, formato=fmt)
        refs.append({t: F(t) for t in filas})
    ws.row_dimensions[fila + len(filas)].height = 26
    return refs


def tabla_histograma(ws, fila, h1, h2, titulo):
    poner(ws, (fila, 1), titulo, 10, True, al=Alignment(vertical="center"))
    cuenta = lambda rangos, f: "=" + "+".join(f'COUNTIFS({q},">="&A{f},{q},"<"&A{f}+1)' for q in rangos)
    filas = [(i, f"{i} a {i + 1}", cuenta(h1, fila + 2 + i), cuenta(h2, fila + 2 + i)) for i in range(18)]
    fin = tabla(ws, fila + 1, ["Desde, µm", "Tramo", "Husillo 1", "Husillo 2"], filas, [9] * 4, centradas=(1, 2, 3, 4)) - 1
    return fila + 1, fin


def minutos(primera):
    seg = c.segundos_por_pieza()
    return [round((m * simular.BLOQUE + primera - 1) * seg / 60, 1) for m in range(25)]


def hoja_capacidad_1(wb, d):
    ws = hoja(wb, "Capacidad 1", "Primer estudio de capacidad del agujero grande", [9.5] * 15, escala=81, cortes=(42, 71))
    unir(ws, 3, 1, 3, 15, "Medidas SIMULADAS, en µm por encima de 44,000 mm (límites: 0 y 16). Corrida de 300 piezas: 25 muestras de 5 piezas seguidas. La bruñidora alterna los husillos 1 y 2.", tam=9)
    t = tabla_carta(ws, 43, "Datos: 25 muestras de 5 piezas", minutos(1), d["uno"], ["Pieza 1 (hus. 1)", "Pieza 2 (hus. 2)", "Pieza 3 (hus. 1)", "Pieza 4 (hus. 2)", "Pieza 5 (hus. 1)"])
    h1, h2 = [t["col"](j) for j in (0, 2, 4)], [t["col"](j) for j in (1, 3)]
    p = e.normalidad
    r = tabla_indices(ws, 7, [("Todas juntas", [t["todo"]], t, p(d["uno"].ravel())), ("Solo husillo 1", h1, None, p(d["uno"][d["h_uno"] == 1])),
                              ("Solo husillo 2", h2, None, p(d["uno"][d["h_uno"] == 2]))])
    todas, uno, dos = r
    unir(ws, 4, 1, 5, 15, f'="No cumple: Ppk "&ROUND({todas["Ppk"]},2)&", aunque la carta no muestra señales y no hay ninguna pieza fuera de tolerancia. '
         f'Los dos husillos trabajan a "&ROUND({dos["Media, µm"]}-{uno["Media, µm"]},1)&" µm de distancia."', tam=11, negrita=True, color=ACENTO)
    unir(ws, 7, 12, 7, 15, "Diagnóstico", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    unir(ws, 8, 12, 21, 15, "Cada muestra mezcla piezas de los dos husillos. La diferencia entre ellos queda dentro del rango, ensancha los límites y la carta parece tranquila.\n\n"
         "Las pistas están en el histograma, con dos grupos, y en la prueba de normalidad.\n\nPp también es bajo: centrar el proceso no alcanza, hay que juntar los dos grupos.\n\n"
         "Corrección: cada husillo por separado, hasta 44,008 mm.", marco=True, tam=8, al=Alignment(horizontal="left", vertical="top", wrap_text=True))
    f = 23
    poner(ws, (f, 1), "Corrección calculada, en pasos de 0,5 µm", 9, True, al=Alignment(vertical="center"))
    for j, (nombre, x) in enumerate((("Husillo 1", uno), ("Husillo 2", dos))):
        unir(ws, f, 5 + 3 * j, f, 6 + 3 * j, nombre, marco=True, tam=8, al=centro)
        poner(ws, (f, 7 + 3 * j), f"=ROUND((({LEI}+{LES})/2-{x['Media, µm']})/0.5,0)*0.5", 8, True, al=centro, marco=True, formato='+0.0;-0.0;0.0')
    hc, hf = tabla_histograma(ws, 72, h1, h2, "Datos del histograma")
    grafico_histograma(ws, "A25", "Dos grupos, uno por husillo", hc, hf)
    grafico_carta(ws, "F25", "Carta de medias, todas juntas", t["cab"], t["fin"], t["m"], (t["li"], t["lc"], t["ls"]), AZUL, "Media, µm", 16, 4)
    grafico_carta(ws, "K25", "Carta de rangos, todas juntas", t["cab"], t["fin"], t["r"], (t["rm"], t["lr"]), AZUL, "Rango, µm", 16, 4)
    return {k: f"'Capacidad 1'!{x}" for k, x in todas.items()} | {"corr1": "'Capacidad 1'!G23", "corr2": "'Capacidad 1'!J23"}


def hoja_capacidad_2(wb, d):
    ws = hoja(wb, "Capacidad 2", "Segundo estudio de capacidad, con los husillos corregidos", [9.5] * 15, escala=81, cortes=(40, 81, 110))
    unir(ws, 3, 1, 3, 15, "Medidas SIMULADAS, en µm por encima de 44,000 mm (límites: 0 y 16). Otra corrida de 300 piezas: 25 muestras de 4 piezas seguidas por husillo, con una carta para cada uno.", tam=9)
    cartas = {h: tabla_carta(ws, 82 + 29 * (h - 1), f"Datos del husillo {h}", minutos(h), d["dos"][h], [f"Pieza {i}" for i in range(1, 5)]) for h in (1, 2)}
    p = e.normalidad
    juntas = simular.np.concatenate([d["dos"][1].ravel(), d["dos"][2].ravel()])
    r = tabla_indices(ws, 7, [(f"Husillo {h}", [cartas[h]["todo"]], cartas[h], p(d["dos"][h].ravel())) for h in (1, 2)]
                      + [("Los dos juntos", [cartas[1]["todo"], cartas[2]["todo"]], None, p(juntas))])
    uno, dos, tot = r
    s1 = cartas[1]
    unir(ws, 4, 1, 5, 15, f'="El índice cumple en los dos husillos: Ppk "&ROUND({uno["Ppk"]},2)&" y "&ROUND({dos["Ppk"]},2)&". "&'
         f'IF({uno["Muestras con señal"]}+{dos["Muestras con señal"]}=0,"Las cartas no muestran señales.","Falta demostrar estabilidad: al menos una muestra da señal en la carta.")', tam=11, negrita=True, color=ACENTO)
    unir(ws, 7, 12, 7, 15, "Lectura", marco=True, tam=8, negrita=True, color="FFFFFF", al=centro, fondo=ACENTO)
    unir(ws, 8, 12, 21, 15, f'="La muestra "&INDEX(A{s1["ini"]}:A{s1["fin"]},MATCH("Fuera",{s1["senal"]}{s1["ini"]}:{s1["senal"]}{s1["fin"]},0))&" del husillo 1 pasa el límite de la carta. Todas sus piezas están en tolerancia, '
         'pero en una planta habría que buscar la causa antes de presentar el estudio."&CHAR(10)&CHAR(10)&"Cpk se muestra solo como referencia: supone un proceso estable. El índice que decide es Ppk, con toda la variación."&CHAR(10)&CHAR(10)&'
         '"El intervalo de 95% empieza por debajo de 1,67 en los dos husillos: con 100 piezas, el resultado es bueno pero no concluyente."', marco=True, tam=8,
         al=Alignment(horizontal="left", vertical="top", wrap_text=True))
    hc, hf = tabla_histograma(ws, 60, [cartas[1]["todo"]], [cartas[2]["todo"]], "Datos del histograma")
    grafico_histograma(ws, "A23", "Un solo grupo, lejos de los límites", hc, hf)
    for h, color, arriba, abajo in ((1, AZUL, "F23", "A42"), (2, NARANJA, "K23", "F42")):
        t = cartas[h]
        grafico_carta(ws, arriba, f"Carta de medias, husillo {h}", t["cab"], t["fin"], t["m"], (t["li"], t["lc"], t["ls"]), color, "Media, µm", 16, 4)
        grafico_carta(ws, abajo, f"Carta de rangos, husillo {h}", t["cab"], t["fin"], t["r"], (t["rm"], t["lr"]), color, "Rango, µm", 16, 4)
    q = "'Capacidad 2'!"
    return {h: {k: q + x for k, x in r[h - 1].items()} for h in (1, 2)} | {"juntas": {k: q + x for k, x in tot.items()}}


# ------------------------------------------------------------------------ Portada
def hoja_psw(wb, med, c1, c2, abiertas):
    ws = hoja(wb, "PSW", "Portada de presentación de la pieza (PSW)", [30, 30, 30, 34], vertical=True)
    f = 4

    def bloque(titulo, pares, columnas=2):
        nonlocal f
        unir(ws, f, 1, f, 4, titulo, marco=True, tam=9, negrita=True, color="FFFFFF", fondo=ACENTO)
        ws.row_dimensions[f].height = 18
        f += 1
        for i in range(0, len(pares), columnas):
            for j, (a, b) in enumerate(pares[i:i + columnas]):
                poner(ws, (f, 1 + 2 * j), a, 8, color=GRIS, marco=True)
                if columnas == 2:
                    poner(ws, (f, 2 + 2 * j), b, 9, True, marco=True)
                else:
                    unir(ws, f, 2, f, 4, b, marco=True, tam=9, negrita=True)
            ws.row_dimensions[f].height = max(alto([(b, 27 if columnas == 2 else 88)], 9) if not str(b).startswith("=") else 28 for _a, b in pares[i:i + columnas])
            f += 1
        f += 1

    seg = c.segundos_por_pieza()
    bloque("Pieza", [("Nombre", c.PIEZA), ("Número", c.NUMERO), ("Nivel de ingeniería", c.REVISION), ("Masa sin bulones", "0,374 kg (del modelo CAD)"),
                     ("Proveedor", "Planta ficticia"), ("Cliente", "Cliente ficticio")])
    bloque("Presentación", [("Motivo", "Primera presentación"), ("Nivel", "3: portada con muestras y datos completos"),
                            ("Corrida de producción", f"{c.PIEZAS_CORRIDA} piezas en {str(c.PIEZAS_CORRIDA * seg / 3600).replace('.', ',')} horas (simulada)"),
                            ("Proceso", "Una línea; bruñidora con husillos 1 y 2"), ("Fecha", c.FECHA), ("Paquete", "Parcial: ver los 18 elementos en Inicio")])
    bloque("Resultados del agujero grande, Ø44 H6 (+0,016 / 0)", [
        ("Sistema de medición", f'={med["dictamen"]}&": error de "&ROUND(100*{med["tol"]},1)&"% de la tolerancia"'),
        ("Primer estudio", f'={c1["Dictamen"]}&": Ppk "&ROUND({c1["Ppk"]},2)&". Se corrigieron los husillos."'),
        ("Segundo estudio, husillo 1", f'={c2[1]["Dictamen"]}&": Ppk "&ROUND({c2[1]["Ppk"]},2)'),
        ("Segundo estudio, husillo 2", f'={c2[2]["Dictamen"]}&": Ppk "&ROUND({c2[2]["Ppk"]},2)'),
        ("Los dos husillos juntos", f'="Ppk "&ROUND({c2["juntas"]["Ppk"]},2)&", "&{c2["juntas"]["Piezas fuera de tolerancia"]}&" piezas fuera de tolerancia"')], 1)
    unir(ws, f, 1, f, 4, "¿Los resultados cumplen todos los requisitos del plano?", marco=True, tam=9, negrita=True, color="FFFFFF", fondo=ACENTO)
    unir(ws, f + 1, 1, f + 1, 4, "NO. No se pide la aprobación total.", marco=True, tam=12, negrita=True, color="A33A00", al=centro)
    ws.row_dimensions[f + 1].height = 26
    f += 2
    for i, t in enumerate(c.PENDIENTES, 1):
        unir(ws, f, 1, f, 4, f"{i}. {t}", marco=True, tam=9)
        ws.row_dimensions[f].height = alto([(t, 118)], 9, 17)
        f += 1
    unir(ws, f, 1, f, 4, f'="{len(c.PENDIENTES) + 1}. Cerrar las "&{abiertas}&" acciones abiertas del AMFE."', marco=True, tam=9)
    ws.row_dimensions[f].height = 17
    f += 2
    unir(ws, f, 1, f, 4, "Declaración y firma", marco=True, tam=9, negrita=True, color="FFFFFF", fondo=ACENTO)
    unir(ws, f + 1, 1, f + 1, 4, "SIN FIRMA. En un PPAP real, quien firma declara que las piezas salieron del proceso de producción y que los datos son verdaderos. "
         "Aquí los datos son simulados, así que esta portada no se puede firmar.", marco=True, tam=9, al=centro)
    ws.row_dimensions[f + 1].height = 44


def hoja_supuestos(wb):
    anchos = [14, 62, 58, 38]
    ws = hoja(wb, "Supuestos", "Supuestos", anchos)
    tabla(ws, 4, ["Tema", "Qué se supuso", "Por qué", "Qué lo cambiaría"], c.SUPUESTOS, anchos, tam=9, negritas=(1,))
    ws.print_title_rows = "4:4"


def hoja_inicio(ws, med, c1, c2):
    for i, a in enumerate((8, 44, 18, 62), 1):
        ws.column_dimensions[L(i)].width = a
    filas = [("¿Sirve el calibre?", f'={med["dictamen"]}', f'="Error de "&ROUND(100*{med["tol"]},1)&"% de la tolerancia"', "Medición"),
             ("¿El proceso cumplía al principio?", f'={c1["Dictamen"]}', f'="Ppk "&ROUND({c1["Ppk"]},2)&"; mínimo 1,67"', "Capacidad 1"),
             ("¿Cumple el husillo 1 después de corregir?", f'={c2[1]["Dictamen"]}', f'="Ppk "&ROUND({c2[1]["Ppk"]},2)&"; mínimo 1,67"', "Capacidad 2"),
             ("¿Cumple el husillo 2 después de corregir?", f'={c2[2]["Dictamen"]}', f'="Ppk "&ROUND({c2[2]["Ppk"]},2)&"; mínimo 1,67"', "Capacidad 2"),
             ("¿Se puede presentar como aprobado?", "No", "Los motivos están en la portada", "PSW")]
    unir(ws, 4, 1, 4, 4, "Resultado", tam=11, negrita=True)
    for i, t in enumerate(("Hoja", "Pregunta", "Respuesta", "Dato"), 1):
        poner(ws, (5, i), t, 8, True, "FFFFFF", centro, ACENTO, True)
    for i, (preg, resp, dato, donde) in enumerate(filas):
        f = 6 + i
        x = poner(ws, (f, 1), "Ver", 9, color="1757AC", al=centro, marco=True)
        x.hyperlink, x.font = f"#'{donde}'!A1", fuente(9, color="1757AC", underline="single")
        poner(ws, (f, 2), preg, 9, marco=True), poner(ws, (f, 3), resp, 9, True, al=centro, marco=True), poner(ws, (f, 4), dato, 9, marco=True)
        ws.row_dimensions[f].height = 26
    unir(ws, 12, 1, 12, 4, "Los 18 elementos de un PPAP", tam=11, negrita=True)
    tabla(ws, 13, ["N.º", "Elemento", "Estado", "Dónde está o por qué falta"], c.ELEMENTOS, [8, 44, 18, 62], tam=9, centradas=(1, 3))
    for texto, fondo in (("Incluido", "D5EFD9"), ("Parcial", "FCE7B8"), ("Propuesto", "FCE7B8"), ("Falta", "F6C9C9")):
        ws.conditional_formatting.add("C14:C31", CellIsRule(operator="equal", formula=[f'"{texto}"'], fill=relleno(fondo)))


def crear(d=None):
    d = d or simular.simular()
    wb = Workbook()
    wb.remove(wb.active)
    inicio = hoja(wb, "Inicio", "PPAP de estudio: biela de un motor de 1,0 L", [8, 44, 18, 62], vertical=True)
    c1 = c2 = None
    # Las hojas se crean en el orden de los cálculos y después se ordenan.
    hoja_caracteristicas(wb), hoja_cambio(wb), hoja_flujo(wb)
    abiertas = hoja_amfe(wb)
    hoja_plan(wb)
    c1, c2 = hoja_capacidad_1(wb, d), hoja_capacidad_2(wb, d)
    sigma = f"MIN({c2[1]['Desvío total']},{c2[2]['Desvío total']})"
    med = hoja_medicion(wb, d, sigma)
    hoja_psw(wb, med, c1, c2, abiertas)
    hoja_criterios(wb), hoja_supuestos(wb)
    hoja_inicio(inicio, med, c1, c2)
    orden = ["Inicio", "PSW", "Características", "Cambio", "Flujo", "AMFE", "Plan de control", "Medición", "Capacidad 1", "Capacidad 2", "Criterios", "Supuestos"]
    wb._sheets = [wb[n] for n in orden]
    wb.properties.title, wb.properties.creator = "PPAP de estudio (simulado)", "Proyecto de estudio"
    wb.save(SALIDA)
    return SALIDA


if __name__ == "__main__":
    print(crear())
