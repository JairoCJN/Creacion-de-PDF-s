# ficha_estilos.py
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER


def crear_estilos():
    styles = getSampleStyleSheet()

    st = ParagraphStyle(
        name="Celda",
        parent=styles["Normal"],
        fontName="Carlito",
        fontSize=9,
        leading=11,
        alignment=TA_LEFT,
    )

    st_titulo = ParagraphStyle(
        name="Titulo",
        parent=styles["Normal"],
        fontName="Carlito-Bold",
        fontSize=14,
        leading=16,
        alignment=TA_CENTER,
    )

    st_header = ParagraphStyle(
        name="Header",
        parent=styles["Normal"],
        fontName="Carlito-Bold",
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
    )

    st_proc_cell = ParagraphStyle(
        name="ProcCell",
        parent=styles["Normal"],
        fontName="Carlito",
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
    )

    st_desc = ParagraphStyle(
        name="SecDesc",
        parent=styles["Normal"],
        fontName="Carlito",
        fontSize=9,
        leading=11,
        alignment=TA_LEFT,
    )

    st_paso = ParagraphStyle(
        name="SecPaso",
        parent=styles["Normal"],
        fontName="Carlito-Bold",
        fontSize=9,
        leading=11,
        alignment=TA_LEFT,
    )

    st_num = ParagraphStyle(
        name="SecNum",
        parent=styles["Normal"],
        fontName="Carlito-Bold",
        fontSize=11,
        leading=13,
        alignment=TA_CENTER,
    )

    st_secuencia_title = ParagraphStyle(
        name="SecTitle",
        parent=styles["Normal"],
        fontName="Carlito-Bold",
        fontSize=10,
        leading=12,
        alignment=TA_CENTER,
    )

    return {
        "celda": st,
        "titulo": st_titulo,
        "header": st_header,
        "proc_cell": st_proc_cell,
        "desc": st_desc,
        "paso": st_paso,
        "num": st_num,
        "sec_title": st_secuencia_title,
    }
