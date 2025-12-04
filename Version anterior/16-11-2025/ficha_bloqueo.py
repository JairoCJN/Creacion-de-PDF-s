from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Image as RLImage,
    PageBreak,
)
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from PIL import Image, ImageOps
from io import BytesIO


test = False
# =====================================================
#  CONFIGURACIÓN GLOBAL
# =====================================================
RUTA_FUENTE_REGULAR = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\Fuentes\Carlito-Regular.ttf"
RUTA_FUENTE_BOLD    = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\Fuentes\Carlito-Bold.ttf"

if test == True:
    RUTA_FUENTE_REGULAR = "Fuentes\Carlito-Regular.ttf"
    RUTA_FUENTE_BOLD    = "Fuentes\Carlito-Bold.ttf"
    print("TEST FICHA BLOQUEO")

IMG_MARGIN = 4 * mm


def versiones(n, letra="V", inicio=1):
    if n <= 0:
        return ""
    v = [f"{letra}{i}" for i in range(inicio, inicio + n)]
    return " y ".join([", ".join(v[:-1]), v[-1]]) if n > 1 else v[0]


def generar_ficha_bloqueo(
    pdf_filename,
    area,
    elaboracion,
    equipo,
    ubicacion,
    actualizacion,
    identificacion,
    empresa,
    ruta_imagen_izq,
    ruta_imagen_der_sup,
    ruta_imagen_der_inf,
    num_imagenes,  # 2 o 3
    selector,
    palanca,
    valv_neumaticas,
    valv_hidraulicas,
    lugar
):
    # Corrección de datos
    valv_neumaticas  = int(valv_neumaticas)  if str(valv_neumaticas).isdigit()  else 0
    valv_hidraulicas = int(valv_hidraulicas) if str(valv_hidraulicas).isdigit() else 0
    selector         = int(selector)         if str(selector).isdigit()         else 0
    palanca          = int(palanca)          if str(palanca).isdigit()          else 0

    # ------------------------- util imagen -------------------------
    def cargar_imagen_corrigida_en_buffer(ruta):
        im = Image.open(ruta)
        im = ImageOps.exif_transpose(im)  # corrige rotación EXIF
        w, h = im.size
        bio = BytesIO()
        im.save(bio, format="PNG")
        bio.seek(0)
        return bio, w, h

    if num_imagenes not in (2, 3):
        raise ValueError("num_imagenes debe ser 2 o 3")

    # ------------------------- fuentes -------------------------
    pdfmetrics.registerFont(TTFont("Carlito", RUTA_FUENTE_REGULAR))
    pdfmetrics.registerFont(TTFont("Carlito-Bold", RUTA_FUENTE_BOLD))
    pdfmetrics.registerFontFamily(
        "Carlito",
        normal="Carlito",
        bold="Carlito-Bold",
        italic="Carlito",
        boldItalic="Carlito-Bold",
    )

    # ------------------------- documento -------------------------
    MARGIN = 15 * mm
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
    )

    page_w, _ = A4
    ancho_util = page_w - 2 * MARGIN
    col_w = ancho_util / 3.0

    # ------------------------- estilos -------------------------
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

    # estilos secuencias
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

    # ------------------------- cabecera: textos -------------------------
    titulo = Paragraph("PROCEDIMIENTO DE BLOQUEO Y ETIQUETADO", st_titulo)

    empresa_p    = Paragraph(f"<b>EMPRESA:</b><br/>{empresa}", st)
    area_p       = Paragraph(f"<b>ÁREA:</b><br/>{area}", st)
    equipo_p     = Paragraph(f"<b>EQUIPO:</b><br/>{equipo}", st)
    ubicacion_p  = Paragraph(f"<b>UBICACIÓN:</b><br/>{ubicacion}", st)

    elaboracion_p    = Paragraph(f"<b>ELABORACIÓN:</b><br/>{elaboracion}", st)
    actualizacion_p  = Paragraph(f"<b>ACTUALIZACIÓN:</b><br/>{actualizacion}", st)
    identificacion_p = Paragraph(f"<b>IDENTIFICACIÓN (TAG):</b><br/>{identificacion}", st)

    puntos_bloqueo = selector + palanca + valv_hidraulicas + valv_neumaticas

    puntos_bloqueo_p = Paragraph(f"<b>PUNTOS DE<br/>BLOQUEO: {puntos_bloqueo}</b>", st)
    nota_p = Paragraph(
        "<b>NOTA:</b><br/>Antes de trabajar, avisar al electricista de turno (ET)/"
        "supervisor de área y asegurar que el equipo se encuentre desenergizado.",
        st,
    )

    # tabla interna ELAB/ACT/ID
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

    # tabla puntos / nota (solo se usa en cabecera de 1ª página)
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

    # ------------------------- imágenes (solo 1ª página) -------------------------
    buf_izq, w_izq_px, h_izq_px = cargar_imagen_corrigida_en_buffer(ruta_imagen_izq)
    buf_der_sup, w_der_sup_px, h_der_sup_px = cargar_imagen_corrigida_en_buffer(ruta_imagen_der_sup)

    if num_imagenes == 3:
        buf_der_inf, w_der_inf_px, h_der_inf_px = cargar_imagen_corrigida_en_buffer(ruta_imagen_der_inf)

    GAP_COL   = 4 * mm
    img_col_w = (ancho_util - GAP_COL) / 2.0

    max_img_w = img_col_w - 2 * IMG_MARGIN
    if max_img_w <= 0:
        max_img_w = img_col_w * 0.9

    scale_izq    = min(1.0, max_img_w / float(w_izq_px))
    w_izq, h_izq = w_izq_px * scale_izq, h_izq_px * scale_izq

    scale_der_sup    = min(1.0, max_img_w / float(w_der_sup_px))
    w_der_sup, h_der_sup = w_der_sup_px * scale_der_sup, h_der_sup_px * scale_der_sup

    if num_imagenes == 3:
        scale_der_inf    = min(1.0, max_img_w / float(w_der_inf_px))
        w_der_inf, h_der_inf = w_der_inf_px * scale_der_inf, h_der_inf_px * scale_der_inf

    imagen_izq   = RLImage(buf_izq,     width=w_izq,     height=h_izq)
    imagen_der_1 = RLImage(buf_der_sup, width=w_der_sup, height=h_der_sup)

    if num_imagenes == 2:
        data_imgs = [[imagen_izq, "", imagen_der_1]]
        tabla_imagenes = Table(
            data_imgs,
            colWidths=[img_col_w, GAP_COL, img_col_w],
        )
        tabla_imagenes.setStyle(TableStyle([
            ("LINEAFTER", (0, 0), (0, 0), 1.2, colors.black),
            ("LEFTPADDING",  (0, 0), (0, 0), IMG_MARGIN),
            ("RIGHTPADDING", (0, 0), (0, 0), IMG_MARGIN),
            ("TOPPADDING",   (0, 0), (0, 0), IMG_MARGIN),
            ("BOTTOMPADDING",(0, 0), (0, 0), IMG_MARGIN),
            ("LEFTPADDING",  (1, 0), (1, 0), 0),
            ("RIGHTPADDING", (1, 0), (1, 0), 0),
            ("TOPPADDING",   (1, 0), (1, 0), 0),
            ("BOTTOMPADDING",(1, 0), (1, 0), 0),
            ("LEFTPADDING",  (2, 0), (2, 0), IMG_MARGIN),
            ("RIGHTPADDING", (2, 0), (2, 0), IMG_MARGIN),
            ("TOPPADDING",   (2, 0), (2, 0), IMG_MARGIN),
            ("BOTTOMPADDING",(2, 0), (2, 0), IMG_MARGIN),
            ("ALIGN",  (0, 0), (0, 0), "LEFT"),
            ("ALIGN",  (2, 0), (2, 0), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
    else:
        imagen_der_2 = RLImage(buf_der_inf, width=w_der_inf, height=h_der_inf)

        tabla_imagenes_der = Table(
            [[imagen_der_1],
             [imagen_der_2]],
            colWidths=[img_col_w],
        )
        tabla_imagenes_der.setStyle(TableStyle([
            ("LEFTPADDING",  (0, 0), (-1, -1), IMG_MARGIN),
            ("RIGHTPADDING", (0, 0), (-1, -1), IMG_MARGIN),
            ("TOPPADDING",    (0, 0), (0, 0), IMG_MARGIN),
            ("BOTTOMPADDING", (0, 0), (0, 0), IMG_MARGIN / 2),
            ("TOPPADDING",    (0, 1), (0, 1), IMG_MARGIN / 2),
            ("BOTTOMPADDING", (0, 1), (0, 1), IMG_MARGIN),
        ]))

        data_imgs = [[imagen_izq, "", tabla_imagenes_der]]
        tabla_imagenes = Table(
            data_imgs,
            colWidths=[img_col_w, GAP_COL, img_col_w],
        )
        tabla_imagenes.setStyle(TableStyle([
            ("LINEAFTER", (0, 0), (0, 0), 1.2, colors.black),
            ("LEFTPADDING",  (0, 0), (0, 0), IMG_MARGIN),
            ("RIGHTPADDING", (0, 0), (0, 0), IMG_MARGIN),
            ("TOPPADDING",   (0, 0), (0, 0), IMG_MARGIN),
            ("BOTTOMPADDING",(0, 0), (0, 0), IMG_MARGIN),
            ("LEFTPADDING",  (1, 0), (1, 0), 0),
            ("RIGHTPADDING", (1, 0), (1, 0), 0),
            ("TOPPADDING",   (1, 0), (1, 0), 0),
            ("BOTTOMPADDING",(1, 0), (1, 0), 0),
            ("LEFTPADDING",  (2, 0), (2, 0), 0),
            ("RIGHTPADDING", (2, 0), (2, 0), 0),
            ("TOPPADDING",   (2, 0), (2, 0), IMG_MARGIN),
            ("BOTTOMPADDING",(2, 0), (2, 0), IMG_MARGIN),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))

    # ------------------------- cabecera completa (1ª página) -------------------------
    data_outer = [
        [titulo, "", ""],
        [empresa_p, area_p, tabla_col3],
        [equipo_p,  ubicacion_p, ""],
        [tabla_nota, "", ""],
        [tabla_imagenes, "", ""],
    ]

    tabla_cabecera = Table(
        data_outer,
        colWidths=[col_w, col_w, col_w],
    )

    tabla_cabecera.setStyle(TableStyle([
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

        ("SPAN", (0, 4), (2, 4)),
        ("LEFTPADDING",  (0, 4), (2, 4), 0),
        ("RIGHTPADDING", (0, 4), (2, 4), 0),
        ("TOPPADDING",   (0, 4), (2, 4), 0),
        ("BOTTOMPADDING",(0, 4), (2, 4), 0),

        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))

    # ------------------------- cabecera sin imágenes NI nota (2ª página) -------------------------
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

    # ------------------------- tabla procedimiento (1ª página) -------------------------
    col_w_proc = ancho_util / 5.0
    proc_col_widths = [col_w_proc] * 5

    proc_title = Paragraph("<b>PROCEDIMIENTO</b>", st_header)

    h_num  = Paragraph("<b>Número</b>",          st_header)
    h_tipo = Paragraph("<b>Tipo de Bloqueo</b>", st_header)
    h_ubi  = Paragraph("<b>Ubicación</b>",       st_header)
    h_acc  = Paragraph("<b>Acción</b>",          st_header)
    h_ver  = Paragraph("<b>Verificación</b>",    st_header)

    # --------- NUMERACIÓN ELÉCTRICO (I) ---------
    num_electrico    = selector + palanca
    conteo_electrico = versiones(num_electrico, letra="I")

    # --------- TIPO Y CANTIDAD PARA NEUMÁTICO / HIDRÁULICO (V) ---------
    if valv_neumaticas > 0 and valv_hidraulicas == 0:
        tipo_fluido     = "Neumático"
        num_neum_hidra  = valv_neumaticas
        acc2_text       = "Bloquear las válvulas neumáticas de aspiración y descarga"
    elif valv_neumaticas == 0 and valv_hidraulicas > 0:
        tipo_fluido     = "Hidráulico"
        num_neum_hidra  = valv_hidraulicas
        acc2_text       = "Bloquear las válvulas hidráulicas de aspiración y descarga"
    elif valv_neumaticas > 0 and valv_hidraulicas > 0:
        tipo_fluido     = "Neumático / Hidráulico"
        num_neum_hidra  = valv_neumaticas + valv_hidraulicas
        acc2_text       = "Bloquear las válvulas neumáticas e hidráulicas de aspiración y descarga"
    else:
        tipo_fluido     = "Neumático"
        num_neum_hidra  = 0
        acc2_text       = "Bloquear las válvulas de aspiración y descarga"

    conteo_neum_hidra = versiones(num_neum_hidra, letra="V")

    num1 = Paragraph(
        f"1. Eléctrico<br/>{conteo_electrico}",
        ParagraphStyle("Num1", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
    )

    if num_neum_hidra > 0:
        num2 = Paragraph(
            f"2. {tipo_fluido}<br/>{conteo_neum_hidra}",
            ParagraphStyle("Num2", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
        )
    else:
        num2 = None  # no se usará

    tipo1 = Paragraph("Candado", st_proc_cell)
    tipo2 = Paragraph("Cadena y Candado", st_proc_cell) if num_neum_hidra > 0 else None

    ubi1 = Paragraph(f"Sala eléctrica<br/>{ubicacion}", st_proc_cell)
    ubi2 = Paragraph("Planta / Motor de<br/>Condensados", st_proc_cell) if num_neum_hidra > 0 else None

    # --------- CORRECCIÓN DE NUMERACIÓN SELECTOR / PALANCA ---------
    if selector > 0 and palanca > 0:
        acc1 = Paragraph(
            f"Bloquear y etiquetar el selector {versiones(selector, letra='I', inicio=1)} "
            f"y la palanca {versiones(palanca, letra='I', inicio=selector + 1)}",
            st_proc_cell,
        )
    elif selector > 0:
        acc1 = Paragraph(
            f"Bloquear y etiquetar el selector {versiones(selector, letra='I', inicio=1)}",
            st_proc_cell,
        )
    elif palanca > 0:
        acc1 = Paragraph(
            f"Bloquear y etiquetar la palanca {versiones(palanca, letra='I', inicio=1)}",
            st_proc_cell,
        )
    else:
        acc1 = Paragraph("Bloquear y etiquetar", st_proc_cell)

    acc2 = Paragraph(acc2_text, st_proc_cell) if num_neum_hidra > 0 else None

    ver1 = Paragraph("Verificar la ausencia de energía y el cambio de color del piloto a verde", st_proc_cell)
    ver2 = Paragraph("Verificar que se ha purgado la presión en el manómetro.",                 st_proc_cell) if num_neum_hidra > 0 else None

    data_proc = [
        [proc_title, "", "", "", ""],
        [h_num, h_tipo, h_ubi, h_acc, h_ver],
        [num1,  tipo1,  ubi1,  acc1,  ver1],
    ]

    # Solo añadimos la fila 2 (fluido) si hay válvulas
    if num_neum_hidra > 0:
        data_proc.append([num2, tipo2, ubi2, acc2, ver2])

    tabla_proc = Table(data_proc, colWidths=proc_col_widths)

    # estilos de la tabla procedimiento
    proc_styles = [
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),
        ("SPAN", (0, 0), (4, 0)),
        ("BACKGROUND", (0, 0), (4, 0), colors.lightgrey),
        ("BACKGROUND", (0, 1), (4, 1), colors.whitesmoke),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("RIGHTPADDING",(0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING",  (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 2),
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        # color de fondo para la fila de "1. Eléctrico"
        ("BACKGROUND", (0, 2), (0, 2), colors.red),
    ]

    # si existe la fila de "2. Neumático / Hidráulico", la pintamos en azul
    if num_neum_hidra > 0:
        proc_styles.append(("BACKGROUND", (0, 3), (0, 3), colors.HexColor("#005B7F")))

    tabla_proc.setStyle(TableStyle(proc_styles))

    # =====================================================
    #  TABLA SECUENCIA DE BLOQUEO (2ª página)
    # =====================================================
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

    num3_s = Paragraph("3", st_num)
    paso3  = Paragraph("Realizar parada", st_paso)
    desc3  = Paragraph(
        "Si la máquina o el equipo están operando, debe ser apagado de forma normal. "
        "Consulte el procedimiento de operación y maniobra \"Arranque y Parada de motores de BT\".",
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

    # =====================================================
    #  TABLA SECUENCIA DE REESTABLECIMIENTO (después)
    # =====================================================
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

    # =====================================================
    #  STORY: orden de elementos
    # =====================================================
    story = [
        # Página 1
        tabla_cabecera,
        tabla_proc,

        PageBreak(),

        # Página 2
        tabla_cabecera_sin_imgs,  # sin imágenes y sin nota/puntos bloqueo
        tabla_secuencia,
        tabla_reest,
    ]

    doc.build(story)
