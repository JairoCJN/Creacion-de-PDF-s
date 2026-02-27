# informe_cambios.py - Generación de informe PDF de cambios
# ==========================================================

import os
from datetime import datetime
from typing import List, Dict

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT

import config
from comparador import ResultadoComparacion
from historial import obtener_timestamp


def generar_informe_cambios(resultado: ResultadoComparacion, 
                            ruta_salida: str = None) -> str:
    """
    Genera un informe PDF con los cambios detectados.
    
    Args:
        resultado: Resultado de la comparación
        ruta_salida: Ruta donde guardar el PDF (opcional)
    
    Returns:
        str: Ruta del PDF generado
    """
    # Crear carpeta de informes
    os.makedirs(config.CARPETA_INFORMES, exist_ok=True)
    
    # Generar nombre con timestamp
    if ruta_salida is None:
        timestamp = obtener_timestamp()
        nombre = f"informe_cambios_{timestamp}.pdf"
        ruta_salida = os.path.join(config.CARPETA_INFORMES, nombre)
    
    # Crear documento
    doc = SimpleDocTemplate(
        ruta_salida,
        pagesize=A4,
        rightMargin=15*mm,
        leftMargin=15*mm,
        topMargin=15*mm,
        bottomMargin=15*mm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    estilo_titulo = ParagraphStyle(
        'Titulo',
        parent=styles['Heading1'],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=10*mm
    )
    
    estilo_subtitulo = ParagraphStyle(
        'Subtitulo',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=5*mm,
        spaceBefore=8*mm
    )
    
    estilo_normal = ParagraphStyle(
        'Normal',
        parent=styles['Normal'],
        fontSize=9
    )
    
    # Contenido
    story = []
    
    # ==========================================
    # TÍTULO
    # ==========================================
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph(f"INFORME DE CAMBIOS - FICHAS DE BLOQUEO", estilo_titulo))
    story.append(Paragraph(f"Generado: {fecha_actual}", estilo_normal))
    story.append(Spacer(1, 10*mm))
    
    # ==========================================
    # RESUMEN GENERAL
    # ==========================================
    story.append(Paragraph("1. RESUMEN GENERAL", estilo_subtitulo))
    
    datos_resumen = [
        ["Categoría", "Cantidad"],
        ["🆕 Registros nuevos", str(resultado.total_nuevos)],
        ["✏️ Correcciones pendientes", str(resultado.total_modificados)],
        ["🗑️ Registros eliminados", str(resultado.total_eliminados)],
        ["✅ Sin cambios", str(resultado.total_sin_cambios)],
        ["📁 Nuevos Excels/CCM", str(resultado.total_nuevos_excels)],
        ["", ""],
        ["📊 TOTAL A PROCESAR", str(resultado.total_pendientes)],
    ]
    
    tabla_resumen = Table(datos_resumen, colWidths=[120*mm, 40*mm])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#27ae60')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    story.append(tabla_resumen)
    story.append(Spacer(1, 10*mm))
    
    # ==========================================
    # RESUMEN POR S.E. Y CCM
    # ==========================================
    story.append(Paragraph("2. RESUMEN POR SALA ELÉCTRICA Y CCM", estilo_subtitulo))
    
    resumen_se_ccm = resultado.resumen_por_se_ccm()
    
    if resumen_se_ccm:
        datos_se_ccm = [["S.E.", "CCM", "Nuevos", "Modif.", "Elim.", "Sin Cambios", "Total"]]
        
        for (se, ccm), datos in sorted(resumen_se_ccm.items()):
            datos_se_ccm.append([
                se,
                ccm,
                str(datos["nuevos"]),
                str(datos["modificados"]),
                str(datos["eliminados"]),
                str(datos["sin_cambios"]),
                str(datos["total"])
            ])
        
        tabla_se_ccm = Table(datos_se_ccm, colWidths=[45*mm, 35*mm, 18*mm, 18*mm, 18*mm, 28*mm, 18*mm])
        tabla_se_ccm.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 1), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))
        story.append(tabla_se_ccm)
    else:
        story.append(Paragraph("No hay datos por S.E./CCM", estilo_normal))
    
    story.append(Spacer(1, 10*mm))
    
    # ==========================================
    # NUEVOS EXCELS DETECTADOS
    # ==========================================
    if resultado.total_nuevos_excels > 0:
        story.append(Paragraph("3. NUEVOS EXCELS/CCM DETECTADOS", estilo_subtitulo))
        
        datos_nuevos_excels = [["S.E.", "CCM", "Estado"]]
        for excel in resultado.nuevos_excels:
            datos_nuevos_excels.append([
                excel["se_principal"],
                excel["codigo_ccm"],
                "🆕 NUEVO"
            ])
        
        tabla_nuevos_excels = Table(datos_nuevos_excels, colWidths=[60*mm, 60*mm, 40*mm])
        tabla_nuevos_excels.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2980b9')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#d5f5e3')),
        ]))
        story.append(tabla_nuevos_excels)
        story.append(Spacer(1, 10*mm))
    
    # ==========================================
    # CORRECCIONES PENDIENTES
    # ==========================================
    if resultado.total_modificados > 0:
        story.append(PageBreak())
        story.append(Paragraph("4. CORRECCIONES PENDIENTES (DETALLE)", estilo_subtitulo))
        story.append(Paragraph(
            f"Los siguientes {resultado.total_modificados} registros tienen cambios y requieren regenerar el PDF:",
            estilo_normal
        ))
        story.append(Spacer(1, 5*mm))
        
        datos_correcciones = [["#", "S.E.", "CCM", "TAG Anterior", "TAG Actual", "Columnas Modificadas"]]
        
        for i, reg in enumerate(resultado.modificados, 1):
            tag_ant = reg.get("_tag_anterior", "-")
            tag_act = reg.get("TAG", "-")
            cols = reg.get("_columnas_cambiadas", [])
            cols_str = ", ".join(cols[:3])
            if len(cols) > 3:
                cols_str += f" (+{len(cols)-3})"
            
            datos_correcciones.append([
                str(i),
                str(reg.get("se_principal", "-") or "-"),
                str(reg.get("codigo_ccm", "-") or "-"),
                str(tag_ant) if tag_ant else "-",
                str(tag_act) if tag_act else "-",
                cols_str
            ])
        
        # Dividir en páginas si hay muchos
        filas_por_pagina = 35
        for inicio in range(0, len(datos_correcciones), filas_por_pagina):
            fin = min(inicio + filas_por_pagina, len(datos_correcciones))
            
            if inicio == 0:
                datos_pagina = datos_correcciones[inicio:fin]
            else:
                datos_pagina = [datos_correcciones[0]] + datos_correcciones[inicio:fin]
            
            tabla_correcciones = Table(datos_pagina, colWidths=[10*mm, 30*mm, 25*mm, 30*mm, 30*mm, 55*mm])
            tabla_correcciones.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (1, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fadbd8')]),
            ]))
            story.append(tabla_correcciones)
            
            if fin < len(datos_correcciones) - 1:
                story.append(PageBreak())
    
    # ==========================================
    # REGISTROS ELIMINADOS
    # ==========================================
    if resultado.total_eliminados > 0:
        story.append(PageBreak())
        story.append(Paragraph("5. REGISTROS ELIMINADOS", estilo_subtitulo))
        story.append(Paragraph(
            f"Los siguientes {resultado.total_eliminados} registros ya no existen en los Excels actuales:",
            estilo_normal
        ))
        story.append(Spacer(1, 5*mm))
        
        datos_eliminados = [["#", "S.E.", "CCM", "TAG", "Equipo"]]
        
        for i, reg in enumerate(resultado.eliminados, 1):
            equipo_val = reg.get("Equipo", "-")
            equipo_str = str(equipo_val) if equipo_val is not None and str(equipo_val) not in ["nan", "None", ""] else "-"
            datos_eliminados.append([
                str(i),
                str(reg.get("se_principal", "-") or "-"),
                str(reg.get("codigo_ccm", "-") or "-"),
                str(reg.get("TAG", "-") or "-"),
                equipo_str[:30]  # Truncar
            ])
        
        tabla_eliminados = Table(datos_eliminados, colWidths=[10*mm, 35*mm, 30*mm, 40*mm, 55*mm])
        tabla_eliminados.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7f8c8d')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('ALIGN', (1, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f2f3f4')]),
        ]))
        story.append(tabla_eliminados)
    
    # Generar PDF
    doc.build(story)
    
    print(f"📄 Informe generado: {ruta_salida}")
    return ruta_salida
