# ficha_cabeceras.py
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.units import mm


def _formatear_fecha(fecha: str) -> str:
    """
    Convierte fecha de formato YYYY-MM-DD a DD/MM/YYYY.
    Si ya tiene otro formato, solo reemplaza - por /.
    """
    if not fecha:
        return ""
    
    fecha_str = str(fecha).strip()
    
    # Si tiene formato YYYY-MM-DD, convertir a DD/MM/YYYY
    if len(fecha_str) == 10 and fecha_str[4] == '-' and fecha_str[7] == '-':
        partes = fecha_str.split('-')
        if len(partes) == 3:
            return f"{partes[2]}/{partes[1]}/{partes[0]}"
    
    # Si no, solo reemplazar - por /
    return fecha_str.replace("-", "/")


def crear_cabeceras(
    area,
    elaboracion,
    equipo,
    ubicacion,
    actualizacion,
    identificacion,
    empresa,
    puntos_bloqueo,
    ancho_util,
    col_w,
    estilos,
):
    st = estilos["celda"]
    st_titulo = estilos["titulo"]

    # Formatear fechas con /
    elaboracion = _formatear_fecha(elaboracion)
    actualizacion = _formatear_fecha(actualizacion)

    # Título
    titulo = Paragraph("PROCEDIMIENTO DE BLOQUEO Y ETIQUETADO", st_titulo)

    # Textos principales
    empresa_p    = Paragraph(f"<b>EMPRESA:</b><br/>{empresa}", st)
    area_p       = Paragraph(f"<b>ÁREA:</b><br/>{area}", st)
    equipo_p     = Paragraph(f"<b>EQUIPO:</b><br/>{equipo}", st)
    ubicacion_p  = Paragraph(f"<b>UBICACIÓN:</b><br/>{ubicacion}", st)

    elaboracion_p    = Paragraph(f"<b>ELABORACIÓN:</b><br/>{elaboracion}", st)
    actualizacion_p  = Paragraph(f"<b>ACTUALIZACIÓN:</b><br/>{actualizacion}", st)
    identificacion_p = Paragraph(f"<b>IDENTIFICACIÓN (TAG):</b><br/>{identificacion}", st)

    puntos_bloqueo_p = Paragraph(f"<b>PUNTOS DE<br/>BLOQUEO: {puntos_bloqueo}</b>", st)
    nota_p = Paragraph(
        "<b>NOTA:</b><br/>Antes de trabajar, avisar al electricista de turno (ET)/"
        "supervisor de área y asegurar que el equipo se encuentre desenergizado.",
        st,
    )

    # Tabla interna ELAB/ACT/ID
    data_col3 = [[elaboracion_p], [actualizacion_p], [identificacion_p]]
    tabla_col3 = Table(data_col3, colWidths=[col_w])
    tabla_col3.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black),
        ("LINEBELOW", (0, 1), (-1, 1), 1.2, colors.black),
        ("LEFTPADDING",  (0, 0), (-1, -1), 2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING",   (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))

    # tabla puntos / nota (solo cabecera de 1ª página)
    nota_col1_w = col_w / 2.0
    nota_col2_w = ancho_util - nota_col1_w

    data_nota = [[puntos_bloqueo_p, nota_p]]
    tabla_nota = Table(data_nota, colWidths=[nota_col1_w, nota_col2_w])
    tabla_nota.setStyle(TableStyle([
        ("LINEAFTER", (0, 0), (0, 0), 1.2, colors.black),
        ("LEFTPADDING",  (0, 0), (0, 0), 2 * mm),
        ("LEFTPADDING",  (1, 0), (1, 0), 2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING",   (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))

    # Cabecera página 1
    data_outer_p1 = [
        [titulo, "", ""],
        [empresa_p, area_p, tabla_col3],
        [equipo_p,  ubicacion_p, ""],
        [tabla_nota, "", ""],
    ]

    tabla_cabecera_p1 = Table(
        data_outer_p1,
        colWidths=[col_w, col_w, col_w],
    )

    tabla_cabecera_p1.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),

        ("SPAN", (0, 0), (2, 0)),
        ("BACKGROUND", (0, 0), (2, 0), colors.lightgrey),
        ("VALIGN", (0, 0), (2, 0), "MIDDLE"),

        ("SPAN", (2, 1), (2, 2)),
        ("LEFTPADDING",  (2, 1), (2, 2), 0),
        ("RIGHTPADDING", (2, 1), (2, 2), 0),
        ("TOPPADDING",   (2, 1), (2, 2), 0),
        ("BOTTOMPADDING",(2, 1), (2, 2), 0),

        ("SPAN", (0, 3), (2, 3)),
        ("LEFTPADDING",  (0, 3), (2, 3), 0),
        ("RIGHTPADDING", (0, 3), (2, 3), 0),
        ("TOPPADDING",   (0, 3), (2, 3), 0),
        ("BOTTOMPADDING",(0, 3), (2, 3), 0),

        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))

    # Cabecera página 2 (sin nota)
    data_outer_sin_imgs = [
        [titulo, "", ""],
        [empresa_p, area_p, tabla_col3],
        [equipo_p,  ubicacion_p, ""],
    ]

    tabla_cabecera_sin_imgs = Table(
        data_outer_sin_imgs,
        colWidths=[col_w, col_w, col_w],
    )

    tabla_cabecera_sin_imgs.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),

        ("SPAN", (0, 0), (2, 0)),
        ("BACKGROUND", (0, 0), (2, 0), colors.lightgrey),
        ("VALIGN", (0, 0), (2, 0), "MIDDLE"),

        ("SPAN", (2, 1), (2, 2)),
        ("LEFTPADDING",  (2, 1), (2, 2), 0),
        ("RIGHTPADDING", (2, 1), (2, 2), 0),
        ("TOPPADDING",   (2, 1), (2, 2), 0),
        ("BOTTOMPADDING",(2, 1), (2, 2), 0),

        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))

    return tabla_cabecera_p1, tabla_cabecera_sin_imgs
