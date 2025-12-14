# ficha_secuencias.py
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.units import mm

from config_textos import obtener_texto_procedimiento


def crear_tabla_secuencia_bloqueo(ancho_util, estilos, tipo=None, clase=None):
    """
    Crea la tabla de secuencia de bloqueo.
    
    Args:
        ancho_util: Ancho útil de la página
        estilos: Diccionario de estilos
        tipo: Tipo del equipo (ej: "Motor", "Bomba")
        clase: Clase del equipo (ej: "BT", "MT") - puede ser None
    
    Returns:
        tuple: (tabla_secuencia, col_widths)
    """
    st_header = estilos["header"]
    st_desc = estilos["desc"]
    st_paso = estilos["paso"]
    st_num = estilos["num"]
    st_secuencia_title = estilos["sec_title"]

    col1_seq = ancho_util * 0.08
    col2_seq = ancho_util * 0.22
    col3_seq = ancho_util - col1_seq - col2_seq

    sec_title = Paragraph(
        "SECUENCIA DE BLOQUEO, CONSIGNACIÓN Y SEÑALIZACIÓN",
        st_secuencia_title,
    )

    h_n    = Paragraph("<b>Nº</b>",    st_header)
    h_paso = Paragraph("<b>PASO</b>",  st_header)
    h_desc = Paragraph("<b>DESCRIPCIÓN</b>", st_header)

    num1_s = Paragraph("1", st_num)
    paso1  = Paragraph("Notificar", st_paso)
    desc1  = Paragraph(
        "Notifique a todo el personal afectado sobre la reparación o mantenimiento en una máquina. "
        "Identificar la forma segura.",
        st_desc,
    )

    num2_s = Paragraph("2", st_num)
    paso2  = Paragraph("Revisar procedimiento", st_paso)
    desc2  = Paragraph(
        "Consultar el procedimiento de seguridad. Identificar tipo y magnitud de la energía. "
        "Consultar el manual o un especialista.",
        st_desc,
    )

    # PASO 3: Texto dinámico según Tipo y Clase
    texto_procedimiento = obtener_texto_procedimiento(tipo, clase)
    
    num3_s = Paragraph("3", st_num)
    paso3  = Paragraph("Realizar parada", st_paso)
    desc3  = Paragraph(
        "Si la máquina o el equipo están operando, debe ser apagado de forma normal. "
        f"Consulte el procedimiento de operación y maniobra \"{texto_procedimiento}\".",
        st_desc,
    )

    num4_s = Paragraph("4", st_num)
    paso4  = Paragraph("Aislar energía", st_paso)
    desc4  = Paragraph(
        "Aislar energía siguiendo el proceso de bloqueo y etiquetado mostrado arriba.",
        st_desc,
    )

    num5_s = Paragraph("5", st_num)
    paso5  = Paragraph("Bloqueo de energía", st_paso)
    desc5  = Paragraph(
        "Bloqueo y etiqueta del aislamiento de la energía con los dispositivos de bloqueo de energía aplicables.",
        st_desc,
    )

    num6_s = Paragraph("6", st_num)
    paso6  = Paragraph("Disipar energía", st_paso)
    desc6  = Paragraph(
        "Disipar la energía almacenada o residual con métodos como conexión a tierra, "
        "reposicionamiento, purga, etc. Asegúrese de que la máquina no pueda ser energizada.",
        st_desc,
    )

    num7_s = Paragraph("7", st_num)
    paso7  = Paragraph("Intento de reinicio", st_paso)
    desc7  = Paragraph(
        "Intentar accionar los botones de control de operación normales para asegurar "
        "que el equipo no puede ser energizado.",
        st_desc,
    )

    data_secuencia = [
        [sec_title, "", ""],
        [h_n,  h_paso, h_desc],
        [num1_s, paso1, desc1],
        [num2_s, paso2, desc2],
        [num3_s, paso3, desc3],
        [num4_s, paso4, desc4],
        [num5_s, paso5, desc5],
        [num6_s, paso6, desc6],
        [num7_s, paso7, desc7],
    ]

    tabla_secuencia = Table(
        data_secuencia,
        colWidths=[col1_seq, col2_seq, col3_seq],
    )

    tabla_secuencia.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),
        ("SPAN", (0, 0), (2, 0)),
        ("BACKGROUND", (0, 0), (2, 0), colors.lightgrey),
        ("VALIGN", (0, 0), (2, 0), "MIDDLE"),
        ("BACKGROUND", (0, 1), (2, 1), colors.whitesmoke),
        ("VALIGN", (0, 1), (2, 1), "MIDDLE"),
        ("BACKGROUND", (0, 2), (0, 8), colors.whitesmoke),
        ("ALIGN", (0, 2), (0, 8), "CENTER"),
        ("VALIGN", (0, 2), (-1, 8), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING",   (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))

    return tabla_secuencia, (col1_seq, col2_seq, col3_seq)


def crear_tabla_reestablecimiento(col_widths, estilos):
    col1_seq, col2_seq, col3_seq = col_widths
    st_desc = estilos["desc"]
    st_paso = estilos["paso"]
    st_num = estilos["num"]
    st_secuencia_title = estilos["sec_title"]

    reest_title = Paragraph("SECUENCIA DE REESTABLECIMIENTO", st_secuencia_title)

    rnum1 = Paragraph("1", st_num)
    rpaso1 = Paragraph("Comprobación de máquina", st_paso)
    rdesc1 = Paragraph(
        "Inspeccione la máquina o equipo, así como áreas próximas para verificar que todos los "
        "artículos no esenciales han sido retirados y que los componentes están intactos.",
        st_desc,
    )

    rnum2 = Paragraph("2", st_num)
    rpaso2 = Paragraph("Comprobar área", st_paso)
    rdesc2 = Paragraph(
        "Verifique que el área de trabajo esté despejada y que los operadores o personal autorizado "
        "se encuentren seguros.",
        st_desc,
    )

    rnum3 = Paragraph("3", st_num)
    rpaso3 = Paragraph("Verificar máquina", st_paso)
    rdesc3 = Paragraph(
        "Asegúrese de que los controles están en posición neutra.",
        st_desc,
    )

    rnum4 = Paragraph("4", st_num)
    rpaso4 = Paragraph("Eliminar bloqueo", st_paso)
    rdesc4 = Paragraph(
        "Elimine los dispositivos de bloqueo y etiquetado siguiendo los pasos del proceso de eliminación.",
        st_desc,
    )

    rnum5 = Paragraph("5", st_num)
    rpaso5 = Paragraph("Notificar", st_paso)
    rdesc5 = Paragraph(
        "Notifique a los afectados que la máquina o el equipo está listo para su uso.",
        st_desc,
    )

    ref_text = Paragraph(
        'Referencia: OSHA 29 CFR 1910.147. Apéndice A, "Procedimientos de bloqueo mínimos típicos. '
        '29 CFR 1910.147 App A"',
        st_desc,
    )

    data_reest = [
        [reest_title, "", ""],
        [rnum1, rpaso1, rdesc1],
        [rnum2, rpaso2, rdesc2],
        [rnum3, rpaso3, rdesc3],
        [rnum4, rpaso4, rdesc4],
        [rnum5, rpaso5, rdesc5],
        [ref_text, "", ""],
    ]

    tabla_reest = Table(
        data_reest,
        colWidths=[col1_seq, col2_seq, col3_seq],
    )

    tabla_reest.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),
        ("SPAN", (0, 0), (2, 0)),
        ("BACKGROUND", (0, 0), (2, 0), colors.lightgrey),
        ("VALIGN", (0, 0), (2, 0), "MIDDLE"),
        ("BACKGROUND", (0, 1), (0, 5), colors.whitesmoke),
        ("ALIGN", (0, 1), (0, 5), "CENTER"),
        ("VALIGN", (0, 1), (-1, 5), "MIDDLE"),
        ("SPAN", (0, 6), (2, 6)),
        ("LEFTPADDING",  (0, 0), (-1, -1), 2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING",   (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))

    return tabla_reest
