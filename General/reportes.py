# reportes.py - Generación de reportes
# =====================================

import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER

import config
from planta import CARPETAS_PLANTA_USADAS
from imagenes import CARPETAS_SALA_USADAS


def generar_reporte_carpetas_sin_tag(ruta_salida: str) -> str:
    """
    Genera un reporte PDF de carpetas de imágenes que no tienen TAG asociado.
    
    Args:
        ruta_salida: Ruta donde guardar el PDF
    
    Returns:
        str: Ruta del PDF generado
    """
    # Obtener todas las carpetas de planta CON su ubicación
    # Formato: {nombre_carpeta: ubicacion_subcarpeta}
    carpetas_planta_info = {}
    if os.path.isdir(config.CARPETA_IMAGENES_BLOQUEO_PLANTA):
        for subdir in os.listdir(config.CARPETA_IMAGENES_BLOQUEO_PLANTA):
            ruta_subdir = os.path.join(config.CARPETA_IMAGENES_BLOQUEO_PLANTA, subdir)
            if os.path.isdir(ruta_subdir):
                for carpeta in os.listdir(ruta_subdir):
                    ruta_carpeta = os.path.join(ruta_subdir, carpeta)
                    if os.path.isdir(ruta_carpeta):
                        carpetas_planta_info[carpeta] = subdir
    
    carpetas_planta_todas = set(carpetas_planta_info.keys())
    
    # CARPETAS_PLANTA_USADAS contiene nombres de carpetas (no rutas)
    # Convertir a nombres si contiene rutas completas
    nombres_usadas = set()
    for item in CARPETAS_PLANTA_USADAS:
        if os.path.sep in str(item) or '/' in str(item) or '\\' in str(item):
            # Es una ruta, extraer solo el nombre
            nombres_usadas.add(os.path.basename(item))
        else:
            nombres_usadas.add(item)
    
    # Carpetas de planta sin TAG = todas - usadas
    carpetas_planta_sin_tag = carpetas_planta_todas - nombres_usadas
    
    # Debug
    print(f"📊 Debug reporte:")
    print(f"   Carpetas totales: {len(carpetas_planta_todas)}")
    print(f"   Carpetas usadas (raw): {len(CARPETAS_PLANTA_USADAS)}")
    print(f"   Carpetas usadas (nombres): {len(nombres_usadas)}")
    print(f"   Carpetas sin TAG: {len(carpetas_planta_sin_tag)}")
    
    # Obtener carpetas de sala eléctrica sin TAG
    carpetas_sala_sin_tag = set()
    # (Esta funcionalidad depende de CARPETAS_SALA_USADAS en imagenes.py)
    
    # Crear PDF
    doc = SimpleDocTemplate(
        ruta_salida,
        pagesize=A4,
        rightMargin=15*mm,
        leftMargin=15*mm,
        topMargin=15*mm,
        bottomMargin=15*mm
    )
    
    styles = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        'Titulo',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=10*mm
    )
    
    estilo_subtitulo = ParagraphStyle(
        'Subtitulo',
        parent=styles['Heading2'],
        fontSize=11,
        spaceAfter=5*mm,
        spaceBefore=8*mm
    )
    
    story = []
    
    # Título
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph("REPORTE DE CARPETAS SIN TAG ASOCIADO", estilo_titulo))
    story.append(Paragraph(f"Generado: {fecha}", styles['Normal']))
    story.append(Spacer(1, 10*mm))
    
    # Carpetas de planta sin TAG
    story.append(Paragraph(f"CARPETAS EN PLANTA SIN TAG ({len(carpetas_planta_sin_tag)})", estilo_subtitulo))
    
    if carpetas_planta_sin_tag:
        datos = [["#", "Carpeta", "Ubicación"]]
        for i, carpeta in enumerate(sorted(carpetas_planta_sin_tag), 1):
            ubicacion = carpetas_planta_info.get(carpeta, "Desconocida")
            datos.append([str(i), carpeta, ubicacion])
        
        tabla = Table(datos, colWidths=[15*mm, 90*mm, 65*mm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))
        story.append(tabla)
    else:
        story.append(Paragraph("✅ Todas las carpetas tienen TAG asociado", styles['Normal']))
    
    # Resumen
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph("RESUMEN", estilo_subtitulo))
    
    resumen = [
        ["Métrica", "Valor"],
        ["Carpetas de planta totales", str(len(carpetas_planta_todas))],
        ["Carpetas de planta usadas", str(len(nombres_usadas))],
        ["Carpetas de planta sin TAG", str(len(carpetas_planta_sin_tag))],
    ]
    
    tabla_resumen = Table(resumen, colWidths=[100*mm, 60*mm])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(tabla_resumen)
    
    doc.build(story)
    
    print(f"📄 Reporte generado: {ruta_salida}")
    return ruta_salida