# reportes.py
import os

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

import config
from planta import CARPETAS_PLANTA_USADAS


def generar_reporte_carpetas_sin_tag(ruta_reporte: str):
    """
    Genera un PDF con todas las carpetas de planta que están en PLANTA_INDEX
    pero que NUNCA fueron usadas por ningún TAG (es decir, no aparecen en
    CARPETAS_PLANTA_USADAS).
    """
    PLANTA_INDEX = config.PLANTA_INDEX

    if not PLANTA_INDEX:
        print("[REPORTES] PLANTA_INDEX está vacío o es None. No se genera reporte.")
        return

    # Construir lista de (u_planta, tag_norm, ruta)
    filas = []
    for tag_norm, ruta in PLANTA_INDEX.items():
        if ruta not in CARPETAS_PLANTA_USADAS:
            u_planta = os.path.basename(os.path.dirname(ruta))  # p.ej. U_01_PLANTA
            filas.append((u_planta, tag_norm, ruta))

    if not filas:
        print("[REPORTES] Todas las carpetas de planta fueron usadas por algún TAG. "
              "No hay carpetas 'sin TAG'.")
        return

    # Ordenar por U_PLANTA y luego por TAG
    filas.sort(key=lambda x: (x[0], x[1]))

    # Asegurar carpeta de salida
    carpeta_salida = os.path.dirname(ruta_reporte)
    if carpeta_salida:
        os.makedirs(carpeta_salida, exist_ok=True)

    # Crear PDF
    c = canvas.Canvas(ruta_reporte, pagesize=A4)
    width, height = A4

    margen_x = 15 * mm
    margen_y = 15 * mm
    y = height - margen_y

    # Título
    c.setFont("Helvetica-Bold", 14)
    c.drawString(margen_x, y, "REPORTE DE CARPETAS DE PLANTA SIN TAG EN EXCEL")
    y -= 10 * mm

    c.setFont("Helvetica", 10)
    c.drawString(margen_x, y, f"Carpeta base de planta: {config.CARPETA_IMAGENES_BLOQUEO_PLANTA}")
    y -= 6 * mm
    c.drawString(margen_x, y, f"Total carpetas sin TAG: {len(filas)}")
    y -= 10 * mm

    # Encabezados de tabla
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margen_x, y, "U_PLANTA")
    c.drawString(margen_x + 30 * mm, y, "TAG (normalizado)")
    c.drawString(margen_x + 70 * mm, y, "Ruta carpeta")
    y -= 4 * mm
    c.line(margen_x, y, width - margen_x, y)
    y -= 6 * mm

    # Contenido
    c.setFont("Helvetica", 8)

    def nueva_pagina():
        nonlocal y
        c.showPage()
        y = height - margen_y

        c.setFont("Helvetica-Bold", 9)
        c.drawString(margen_x, y, "U_PLANTA")
        c.drawString(margen_x + 30 * mm, y, "TAG (normalizado)")
        c.drawString(margen_x + 70 * mm, y, "Ruta carpeta")
        y -= 4 * mm
        c.line(margen_x, y, width - margen_x, y)
        y -= 6 * mm
        c.setFont("Helvetica", 8)

    for u_planta, tag_norm, ruta in filas:
        if y < 20 * mm:
            nueva_pagina()

        c.drawString(margen_x, y, u_planta)
        c.drawString(margen_x + 30 * mm, y, tag_norm)
        # La ruta puede ser larga; la escribimos tal cual.
        c.drawString(margen_x + 70 * mm, y, ruta)
        y -= 4 * mm

    c.save()
    print(f"[REPORTES] Reporte de carpetas sin TAG generado en: {ruta_reporte}")
