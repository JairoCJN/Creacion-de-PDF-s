# reporte_fichas.py - Reporte de fichas generadas/no generadas
# =============================================================

import os
import numpy as np
import pandas as pd
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT

import config


def _es_true(valor) -> bool:
    """Verifica si un valor es True de forma robusta."""
    if pd.isna(valor):
        return False
    if isinstance(valor, (bool, np.bool_)):
        return bool(valor)
    if isinstance(valor, str):
        return valor.strip().upper() in ["TRUE", "1", "SI", "YES"]
    if isinstance(valor, (int, float)):
        return valor == 1 or valor == True
    return bool(valor)


def _es_true_series(serie: pd.Series) -> pd.Series:
    """Aplica _es_true a toda una Serie."""
    return serie.apply(_es_true)


def _es_false(valor) -> bool:
    """Verifica si un valor es False de forma robusta."""
    if pd.isna(valor):
        return True  # NaN se considera False
    if isinstance(valor, (bool, np.bool_)):
        return not bool(valor)
    if isinstance(valor, str):
        return valor.strip().upper() in ["FALSE", "0", "NO", ""]
    if isinstance(valor, (int, float)):
        return valor == 0 or valor == False
    return not bool(valor)


def generar_reporte_ccm(df_general: pd.DataFrame, 
                        se_principal: str,
                        codigo_ccm: str,
                        carpeta_salida: str) -> str:
    """
    Genera un reporte PDF individual para un CCM específico.
    Se guarda en la misma carpeta donde están las fichas del CCM.
    
    Args:
        df_general: DataFrame con los registros procesados
        se_principal: Nombre de la S.E.
        codigo_ccm: Código del CCM
        carpeta_salida: Carpeta donde guardar el reporte (misma que las fichas)
    
    Returns:
        str: Ruta del PDF generado
    """
    if df_general is None or df_general.empty:
        return None
    
    # DEBUG: Ver qué valores hay en el df_general
    print(f"  📊 DEBUG Filtrado:")
    print(f"     Buscando: se_principal='{se_principal}', codigo_ccm='{codigo_ccm}'")
    if "se_principal" in df_general.columns:
        print(f"     Valores únicos se_principal: {df_general['se_principal'].unique()[:5]}")
    if "codigo_ccm" in df_general.columns:
        print(f"     Valores únicos codigo_ccm: {df_general['codigo_ccm'].unique()[:5]}")
    
    # Filtrar solo este CCM
    df = df_general[
        (df_general["se_principal"] == se_principal) & 
        (df_general["codigo_ccm"] == codigo_ccm)
    ].copy()
    
    print(f"     Registros encontrados: {len(df)}")
    
    if df.empty:
        print(f"     ⚠️ No se encontraron registros para este CCM")
        return None
    
    # DEBUG: Mostrar valores de tracking
    print(f"  📊 DEBUG Reporte CCM:")
    print(f"     Total registros: {len(df)}")
    if "Informe generado" in df.columns:
        print(f"     Generados: {_es_true_series(df['Informe generado']).sum()}")
    if "Usa Texto Por Defecto" in df.columns:
        print(f"     Texto defecto: {_es_true_series(df['Usa Texto Por Defecto']).sum()}")
    if "Usa Imagen Sala Por Defecto" in df.columns:
        print(f"     Img sala defecto: {_es_true_series(df['Usa Imagen Sala Por Defecto']).sum()}")
    if "Usa Imagen Planta Por Defecto" in df.columns:
        print(f"     Img planta defecto: {_es_true_series(df['Usa Imagen Planta Por Defecto']).sum()}")
    
    # Nombre del archivo
    nombre_reporte = f"reporte_{codigo_ccm}.pdf"
    nombre_reporte = nombre_reporte.replace("/", "-").replace("\\", "-").replace(":", "-")
    nombre_reporte = nombre_reporte.replace("*", "-").replace("?", "-").replace('"', "-")
    nombre_reporte = nombre_reporte.replace("<", "-").replace(">", "-").replace("|", "-")
    nombre_reporte = nombre_reporte.replace(" ", "_")
    
    ruta_salida = os.path.join(carpeta_salida, nombre_reporte)
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    
    # Crear PDF
    doc = SimpleDocTemplate(
        ruta_salida,
        pagesize=A4,
        rightMargin=12*mm,
        leftMargin=12*mm,
        topMargin=12*mm,
        bottomMargin=12*mm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    estilo_titulo = ParagraphStyle(
        'Titulo',
        parent=styles['Heading1'],
        fontSize=12,
        alignment=TA_CENTER,
        spaceAfter=3*mm
    )
    
    estilo_seccion = ParagraphStyle(
        'Seccion',
        parent=styles['Normal'],
        fontSize=9,
        spaceAfter=2*mm,
        spaceBefore=3*mm,
        textColor=colors.HexColor('#2c3e50')
    )
    
    story = []
    
    # Título
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph(f"REPORTE DE FICHAS - {codigo_ccm}", estilo_titulo))
    story.append(Paragraph(f"S.E.: {se_principal} | Generado: {fecha}", styles['Normal']))
    story.append(Spacer(1, 5*mm))
    
    # Contadores
    total_procesados = len(df)
    total_no_generados = 0
    total_texto_defecto = 0
    total_imagen_sala_defecto = 0
    total_imagen_planta_defecto = 0
    total_generados = 0
    
    # Calcular fichas generadas OK (sin usar IMÁGENES por defecto)
    # El texto por defecto es solo informativo, no afecta el conteo de OK
    mask_gen = df["Informe generado"].apply(_es_true)
    df_gen_all = df[mask_gen]
    total_generados = len(df_gen_all)
    
    # Contar texto por defecto (solo de los generados)
    if "Usa Texto Por Defecto" in df_gen_all.columns and not df_gen_all.empty:
        total_texto_defecto = df_gen_all["Usa Texto Por Defecto"].apply(_es_true).sum()
    
    # Contar imagen sala por defecto (solo de los generados)
    if "Usa Imagen Sala Por Defecto" in df_gen_all.columns and not df_gen_all.empty:
        total_imagen_sala_defecto = df_gen_all["Usa Imagen Sala Por Defecto"].apply(_es_true).sum()
        
    # Contar imagen planta por defecto (solo de los generados)
    if "Usa Imagen Planta Por Defecto" in df_gen_all.columns and not df_gen_all.empty:
        total_imagen_planta_defecto = df_gen_all["Usa Imagen Planta Por Defecto"].apply(_es_true).sum()
    
    # Calcular OK: generados que NO usan IMAGEN por defecto (texto no cuenta)
    mask_usa_img_defecto = pd.Series([False] * len(df_gen_all), index=df_gen_all.index)
    if "Usa Imagen Sala Por Defecto" in df_gen_all.columns and not df_gen_all.empty:
        mask_usa_img_defecto = mask_usa_img_defecto | df_gen_all["Usa Imagen Sala Por Defecto"].apply(_es_true)
    if "Usa Imagen Planta Por Defecto" in df_gen_all.columns and not df_gen_all.empty:
        mask_usa_img_defecto = mask_usa_img_defecto | df_gen_all["Usa Imagen Planta Por Defecto"].apply(_es_true)
    
    # OK = Generados que NO usan imagen por defecto
    df_ok = df_gen_all[~mask_usa_img_defecto]
    total_ok = len(df_ok)
    
    # DEBUG
    print(f"  📊 Resumen: Generados={total_generados}, OK={total_ok}, TextoDef={total_texto_defecto}, ImgSalaDef={total_imagen_sala_defecto}, ImgPlantaDef={total_imagen_planta_defecto}")
    
    # ============================================
    # SECCIÓN 0: FICHAS GENERADAS CORRECTAMENTE
    # ============================================
    if not df_ok.empty:
        story.append(Paragraph(f"✅ FICHAS GENERADAS CORRECTAMENTE ({len(df_ok)})", estilo_seccion))
        
        datos = [["TAG", "TIPO", "CLASE"]]
        for _, row in df_ok.iterrows():
            tag = str(row.get("TAG", ""))[:25]
            tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
            clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
            datos.append([tag, tipo, clase])
        
        tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#d5f5e3')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(tabla)
        story.append(Spacer(1, 3*mm))
    
    # ============================================
    # SECCIÓN 1: FICHAS NO GENERADAS
    # ============================================
    mask_no_gen = df["Informe generado"].apply(_es_false)
    df_no_gen = df[mask_no_gen]
    
    if not df_no_gen.empty:
        total_no_generados = len(df_no_gen)
        
        story.append(Paragraph(f"❌ FICHAS NO GENERADAS ({len(df_no_gen)})", estilo_seccion))
        
        datos = [["TAG", "MOTIVO"]]
        for _, row in df_no_gen.iterrows():
            tag = str(row.get("TAG", ""))[:30]
            motivo = str(row.get("Error Columna", "Sin especificar"))[:50]
            datos.append([tag, motivo])
        
        tabla = Table(datos, colWidths=[50*mm, 120*mm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fadbd8')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(tabla)
        story.append(Spacer(1, 3*mm))
    
    # ============================================
    # SECCIÓN 2: FICHAS CON TEXTO POR DEFECTO
    # ============================================
    if "Usa Texto Por Defecto" in df.columns and not df_gen_all.empty:
        mask_texto = df_gen_all["Usa Texto Por Defecto"].apply(_es_true)
        df_texto_def = df_gen_all[mask_texto]
        
        if not df_texto_def.empty:
            story.append(Paragraph(f"⚠️ FICHAS CON TEXTO POR DEFECTO ({len(df_texto_def)})", estilo_seccion))
            
            datos = [["TAG", "TIPO", "CLASE"]]
            for _, row in df_texto_def.iterrows():
                tag = str(row.get("TAG", ""))[:25]
                tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                datos.append([tag, tipo, clase])
            
            tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f39c12')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdebd0')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(tabla)
            story.append(Spacer(1, 3*mm))
    
    # ============================================
    # SECCIÓN 3: FICHAS CON IMAGEN POR DEFECTO
    # ============================================
    
    # 3a. Imagen de SALA ELÉCTRICA por defecto
    if "Usa Imagen Sala Por Defecto" in df.columns and not df_gen_all.empty:
        mask_img_sala = df_gen_all["Usa Imagen Sala Por Defecto"].apply(_es_true)
        df_img_sala = df_gen_all[mask_img_sala]
        
        if not df_img_sala.empty:
            story.append(Paragraph(f"📷 IMAGEN SALA ELÉCTRICA POR DEFECTO ({len(df_img_sala)})", estilo_seccion))
            
            datos = [["TAG", "TIPO", "CLASE"]]
            for _, row in df_img_sala.iterrows():
                tag = str(row.get("TAG", ""))[:25]
                tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                datos.append([tag, tipo, clase])
            
            tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#d6eaf8')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(tabla)
            story.append(Spacer(1, 3*mm))
    
    # 3b. Imagen de PLANTA por defecto
    if "Usa Imagen Planta Por Defecto" in df.columns and not df_gen_all.empty:
        mask_img_planta = df_gen_all["Usa Imagen Planta Por Defecto"].apply(_es_true)
        df_img_planta = df_gen_all[mask_img_planta]
        
        if not df_img_planta.empty:
            # Separar los críticos (Img Ref Planta = SI)
            df_img_planta_critico = pd.DataFrame()
            if "Imagen Referencia Planta" in df_img_planta.columns:
                mask_critico = df_img_planta["Imagen Referencia Planta"].astype(str).str.upper() == "SI"
                df_img_planta_critico = df_img_planta[mask_critico]
            
            df_img_planta_normal = df_img_planta[~df_img_planta.index.isin(df_img_planta_critico.index)]
            
            # Normales
            if not df_img_planta_normal.empty:
                story.append(Paragraph(f"📷 IMAGEN PLANTA POR DEFECTO ({len(df_img_planta_normal)})", estilo_seccion))
                
                datos = [["TAG", "TIPO", "CLASE"]]
                for _, row in df_img_planta_normal.iterrows():
                    tag = str(row.get("TAG", ""))[:25]
                    tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                    clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                    datos.append([tag, tipo, clase])
                
                tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                tabla.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 7),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#d5f5e3')]),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                story.append(tabla)
                story.append(Spacer(1, 3*mm))
            
            # Críticos
            if not df_img_planta_critico.empty:
                story.append(Paragraph(f"🔴 CRÍTICO: Img Ref Planta=SI sin carpeta ({len(df_img_planta_critico)})", estilo_seccion))
                
                datos = [["TAG", "TIPO", "CLASE"]]
                for _, row in df_img_planta_critico.iterrows():
                    tag = str(row.get("TAG", ""))[:25]
                    tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                    clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                    datos.append([tag, tipo, clase])
                
                tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                tabla.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 7),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5b7b1')]),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                story.append(tabla)
                story.append(Spacer(1, 3*mm))
    
    # ============================================
    # RESUMEN DEL CCM
    # ============================================
    story.append(Spacer(1, 5*mm))
    
    resumen = [
        ["RESUMEN", "CANTIDAD"],
        ["Total procesados", str(total_procesados)],
        ["✅ Generados OK", str(total_ok)],
        ["⚠️ Texto por defecto", str(total_texto_defecto)],
        ["📷 Img sala defecto", str(total_imagen_sala_defecto)],
        ["📷 Img planta defecto", str(total_imagen_planta_defecto)],
        ["❌ No generados", str(total_no_generados)],
    ]
    
    tabla_resumen = Table(resumen, colWidths=[100*mm, 40*mm])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
    ]))
    story.append(tabla_resumen)
    
    # Construir PDF
    doc.build(story)
    
    print(f"  📄 Reporte CCM generado: {os.path.basename(ruta_salida)}")
    return ruta_salida


def generar_reporte_fichas(df_general: pd.DataFrame, 
                           se_filtro: str = None, 
                           ccm_filtro: str = None,
                           carpeta_salida: str = None) -> str:
    """
    Genera un reporte PDF con el estado de las fichas procesadas.
    
    Incluye:
    - Fichas NO generadas (con motivo)
    - Fichas con texto por defecto
    - Fichas con imagen por defecto (sala y planta)
    
    Args:
        df_general: DataFrame con todos los registros procesados
        se_filtro: Filtrar por S.E. específica (opcional)
        ccm_filtro: Filtrar por CCM específico (opcional)
        carpeta_salida: Carpeta donde guardar el PDF (opcional)
    
    Returns:
        str: Ruta del PDF generado
    """
    if df_general is None or df_general.empty:
        print("⚠️  No hay datos para generar reporte")
        return None
    
    # Filtrar datos si es necesario
    df = df_general.copy()
    
    if se_filtro:
        df = df[df["se_principal"] == se_filtro]
    
    if ccm_filtro:
        df = df[df["codigo_ccm"] == ccm_filtro]
    
    if df.empty:
        print("⚠️  No hay datos después de filtrar")
        return None
    
    # Determinar nombre del archivo
    if se_filtro and ccm_filtro:
        nombre_reporte = f"reporte_fichas_{se_filtro}_{ccm_filtro}.pdf"
    elif se_filtro:
        nombre_reporte = f"reporte_fichas_{se_filtro}.pdf"
    else:
        nombre_reporte = "reporte_fichas_general.pdf"
    
    # Sanitizar nombre
    nombre_reporte = nombre_reporte.replace("/", "-").replace("\\", "-").replace(":", "-")
    nombre_reporte = nombre_reporte.replace("*", "-").replace("?", "-").replace('"', "-")
    nombre_reporte = nombre_reporte.replace("<", "-").replace(">", "-").replace("|", "-")
    nombre_reporte = nombre_reporte.replace(" ", "_")
    
    # Determinar carpeta de salida
    if carpeta_salida:
        ruta_salida = os.path.join(carpeta_salida, nombre_reporte)
    elif se_filtro:
        # Guardar en la carpeta de la S.E.
        se_carpeta = se_filtro.replace("/", "-").replace("\\", "-").replace(":", "-")
        se_carpeta = se_carpeta.replace("*", "-").replace("?", "-").replace('"', "-")
        se_carpeta = se_carpeta.replace("<", "-").replace(">", "-").replace("|", "-").strip()
        ruta_salida = os.path.join(config.CARPETA_SALIDA_BASE, se_carpeta, nombre_reporte)
    else:
        ruta_salida = os.path.join(config.CARPETA_SALIDA_BASE, nombre_reporte)
    
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    
    # Crear PDF
    doc = SimpleDocTemplate(
        ruta_salida,
        pagesize=A4,
        rightMargin=12*mm,
        leftMargin=12*mm,
        topMargin=12*mm,
        bottomMargin=12*mm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    estilo_titulo = ParagraphStyle(
        'Titulo',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=5*mm
    )
    
    estilo_subtitulo = ParagraphStyle(
        'Subtitulo',
        parent=styles['Heading2'],
        fontSize=11,
        spaceAfter=3*mm,
        spaceBefore=5*mm,
        textColor=colors.HexColor('#2c3e50')
    )
    
    estilo_ccm = ParagraphStyle(
        'CCM',
        parent=styles['Heading3'],
        fontSize=10,
        spaceAfter=2*mm,
        spaceBefore=4*mm,
        textColor=colors.HexColor('#34495e'),
        leftIndent=5*mm
    )
    
    estilo_seccion = ParagraphStyle(
        'Seccion',
        parent=styles['Normal'],
        fontSize=9,
        spaceAfter=2*mm,
        spaceBefore=2*mm,
        textColor=colors.HexColor('#7f8c8d'),
        leftIndent=10*mm
    )
    
    story = []
    
    # Título
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    titulo = "REPORTE DE FICHAS"
    if se_filtro:
        titulo += f" - {se_filtro}"
        if ccm_filtro:
            titulo += f" / {ccm_filtro}"
    
    story.append(Paragraph(titulo, estilo_titulo))
    story.append(Paragraph(f"Generado: {fecha}", styles['Normal']))
    story.append(Spacer(1, 5*mm))
    
    # Obtener S.E. únicas
    ses = df["se_principal"].dropna().unique()
    
    # DEBUG
    print(f"  📊 DEBUG Reporte Consolidado:")
    print(f"     Total registros: {len(df)}")
    print(f"     S.E. encontradas: {list(ses)}")
    if "Informe generado" in df.columns:
        print(f"     Informe generado True: {df['Informe generado'].apply(_es_true).sum()}")
        print(f"     Informe generado False: {df['Informe generado'].apply(_es_false).sum()}")
    
    # Contadores globales
    total_procesados = len(df)
    total_no_generados = 0
    total_texto_defecto = 0
    total_imagen_sala_defecto = 0
    total_imagen_planta_defecto = 0
    total_generados_ok = 0
    
    for se in sorted(ses):
        df_se = df[df["se_principal"] == se]
        
        story.append(Paragraph(f"📁 S.E.: {se}", estilo_subtitulo))
        
        # Obtener CCMs de esta S.E.
        ccms = df_se["codigo_ccm"].dropna().unique()
        
        for ccm in sorted(ccms):
            df_ccm = df_se[df_se["codigo_ccm"] == ccm]
            
            story.append(Paragraph(f"📂 CCM: {ccm}", estilo_ccm))
            
            # DEBUG
            print(f"  📊 DEBUG Consolidado CCM={ccm}:")
            print(f"     Total registros CCM: {len(df_ccm)}")
            print(f"     Informe generado valores: {df_ccm['Informe generado'].tolist()}")
            
            # ============================================
            # SECCIÓN 1: FICHAS NO GENERADAS
            # ============================================
            mask_no_gen = df_ccm["Informe generado"].apply(_es_false)
            df_no_gen = df_ccm[mask_no_gen]
            
            print(f"     No generados: {len(df_no_gen)}")
            
            if not df_no_gen.empty:
                total_no_generados += len(df_no_gen)
                
                story.append(Paragraph(f"❌ FICHAS NO GENERADAS ({len(df_no_gen)})", estilo_seccion))
                
                datos = [["TAG", "MOTIVO"]]
                for _, row in df_no_gen.iterrows():
                    tag = str(row.get("TAG", ""))[:30]
                    motivo = str(row.get("Error Columna", "Sin especificar"))[:50]
                    datos.append([tag, motivo])
                
                tabla = Table(datos, colWidths=[50*mm, 120*mm])
                tabla.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 7),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fadbd8')]),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                story.append(tabla)
                story.append(Spacer(1, 2*mm))
            
            # ============================================
            # SECCIÓN 2: FICHAS CON TEXTO POR DEFECTO
            # ============================================
            mask_gen = df_ccm["Informe generado"].apply(_es_true)
            df_gen = df_ccm[mask_gen]
            
            if "Usa Texto Por Defecto" in df_ccm.columns and not df_gen.empty:
                mask_texto = df_gen["Usa Texto Por Defecto"].apply(_es_true)
                df_texto_def = df_gen[mask_texto]
                
                if not df_texto_def.empty:
                    total_texto_defecto += len(df_texto_def)
                    
                    story.append(Paragraph(f"⚠️ FICHAS CON TEXTO POR DEFECTO ({len(df_texto_def)})", estilo_seccion))
                    
                    datos = [["TAG", "TIPO", "CLASE"]]
                    for _, row in df_texto_def.iterrows():
                        tag = str(row.get("TAG", ""))[:25]
                        tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                        clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                        datos.append([tag, tipo, clase])
                    
                    tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                    tabla.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f39c12')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 7),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdebd0')]),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ]))
                    story.append(tabla)
                    story.append(Spacer(1, 2*mm))
            
            # ============================================
            # SECCIÓN 3: FICHAS CON IMAGEN POR DEFECTO
            # ============================================
            
            # 3a. Imagen de SALA ELÉCTRICA por defecto
            if "Usa Imagen Sala Por Defecto" in df_ccm.columns and not df_gen.empty:
                mask_img_sala = df_gen["Usa Imagen Sala Por Defecto"].apply(_es_true)
                df_img_sala = df_gen[mask_img_sala]
                
                if not df_img_sala.empty:
                    total_imagen_sala_defecto += len(df_img_sala)
                    
                    story.append(Paragraph(f"📷 IMAGEN SALA ELÉCTRICA POR DEFECTO ({len(df_img_sala)})", estilo_seccion))
                    
                    datos = [["TAG", "TIPO", "CLASE"]]
                    for _, row in df_img_sala.iterrows():
                        tag = str(row.get("TAG", ""))[:25]
                        tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                        clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                        datos.append([tag, tipo, clase])
                    
                    tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                    tabla.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 7),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#d6eaf8')]),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ]))
                    story.append(tabla)
                    story.append(Spacer(1, 2*mm))
            
            # 3b. Imagen de PLANTA por defecto
            if "Usa Imagen Planta Por Defecto" in df_ccm.columns and not df_gen.empty:
                mask_img_planta = df_gen["Usa Imagen Planta Por Defecto"].apply(_es_true)
                df_img_planta = df_gen[mask_img_planta]
                
                if not df_img_planta.empty:
                    total_imagen_planta_defecto += len(df_img_planta)
                    
                    # Separar los que tienen "Imagen Referencia Planta = SI" (críticos)
                    df_img_planta_critico = pd.DataFrame()
                    if "Imagen Referencia Planta" in df_img_planta.columns:
                        mask_critico = df_img_planta["Imagen Referencia Planta"].astype(str).str.upper() == "SI"
                        df_img_planta_critico = df_img_planta[mask_critico]
                    df_img_planta_normal = df_img_planta[~df_img_planta.index.isin(df_img_planta_critico.index)]
                    
                    # Primero los normales
                    if not df_img_planta_normal.empty:
                        story.append(Paragraph(f"📷 IMAGEN PLANTA POR DEFECTO ({len(df_img_planta_normal)})", estilo_seccion))
                        
                        datos = [["TAG", "TIPO", "CLASE"]]
                        for _, row in df_img_planta_normal.iterrows():
                            tag = str(row.get("TAG", ""))[:25]
                            tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                            clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                            datos.append([tag, tipo, clase])
                        
                        tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                        tabla.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, -1), 7),
                            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#d5f5e3')]),
                            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ]))
                        story.append(tabla)
                        story.append(Spacer(1, 2*mm))
                    
                    # Luego los críticos (Img Ref Planta = SI pero sin carpeta real)
                    if not df_img_planta_critico.empty:
                        story.append(Paragraph(f"🔴 IMAGEN PLANTA POR DEFECTO (Ref Planta=SI) ({len(df_img_planta_critico)})", estilo_seccion))
                        
                        datos = [["TAG", "TIPO", "CLASE"]]
                        for _, row in df_img_planta_critico.iterrows():
                            tag = str(row.get("TAG", ""))[:25]
                            tipo = str(row.get("Tipo", ""))[:20] if pd.notna(row.get("Tipo")) else "(vacío)"
                            clase = str(row.get("Clase", ""))[:20] if pd.notna(row.get("Clase")) else "(vacío)"
                            datos.append([tag, tipo, clase])
                        
                        tabla = Table(datos, colWidths=[55*mm, 55*mm, 55*mm])
                        tabla.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c0392b')),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, -1), 7),
                            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5b7b1')]),
                            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ]))
                        story.append(tabla)
                        story.append(Spacer(1, 2*mm))
            
            # Conteo de generados correctamente
            # Los que están generados pero no usan IMAGEN por defecto (texto no cuenta)
            n_gen = len(df_gen)
            n_img_sala = 0
            n_img_planta = 0
            
            if "Usa Imagen Sala Por Defecto" in df_ccm.columns and not df_gen.empty:
                n_img_sala = df_gen["Usa Imagen Sala Por Defecto"].apply(_es_true).sum()
            if "Usa Imagen Planta Por Defecto" in df_ccm.columns and not df_gen.empty:
                n_img_planta = df_gen["Usa Imagen Planta Por Defecto"].apply(_es_true).sum()
            
            # Calcular OK: generados que NO usan imagen por defecto (texto no afecta)
            # Crear mask para los que usan CUALQUIER imagen por defecto
            mask_usa_img_def = pd.Series([False] * len(df_gen), index=df_gen.index)
            if "Usa Imagen Sala Por Defecto" in df_gen.columns:
                mask_usa_img_def = mask_usa_img_def | df_gen["Usa Imagen Sala Por Defecto"].apply(_es_true)
            if "Usa Imagen Planta Por Defecto" in df_gen.columns:
                mask_usa_img_def = mask_usa_img_def | df_gen["Usa Imagen Planta Por Defecto"].apply(_es_true)
            
            ccm_ok = len(df_gen[~mask_usa_img_def])
            total_generados_ok += ccm_ok
            
            # Línea separadora entre CCMs
            story.append(Spacer(1, 3*mm))
    
    # ============================================
    # RESUMEN FINAL
    # ============================================
    story.append(PageBreak())
    story.append(Paragraph("RESUMEN GENERAL", estilo_titulo))
    story.append(Spacer(1, 5*mm))
    
    resumen = [
        ["MÉTRICA", "CANTIDAD", "%"],
        ["Total procesados", str(total_procesados), "100%"],
        ["✅ Generados correctamente", str(total_generados_ok), f"{100*total_generados_ok/total_procesados:.1f}%" if total_procesados > 0 else "0%"],
        ["⚠️ Con texto por defecto", str(total_texto_defecto), f"{100*total_texto_defecto/total_procesados:.1f}%" if total_procesados > 0 else "0%"],
        ["📷 Con imagen sala por defecto", str(total_imagen_sala_defecto), f"{100*total_imagen_sala_defecto/total_procesados:.1f}%" if total_procesados > 0 else "0%"],
        ["📷 Con imagen planta por defecto", str(total_imagen_planta_defecto), f"{100*total_imagen_planta_defecto/total_procesados:.1f}%" if total_procesados > 0 else "0%"],
        ["❌ No generados", str(total_no_generados), f"{100*total_no_generados/total_procesados:.1f}%" if total_procesados > 0 else "0%"],
    ]
    
    tabla_resumen = Table(resumen, colWidths=[90*mm, 40*mm, 40*mm])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        # Color especial para fila de "No generados"
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fadbd8')),
    ]))
    story.append(tabla_resumen)
    
    # Leyenda
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph("LEYENDA", estilo_subtitulo))
    
    leyenda = [
        ["SÍMBOLO", "DESCRIPCIÓN", "ACCIÓN RECOMENDADA"],
        ["❌", "Ficha no generada", "Revisar datos en Excel (elementos eléctricos, imágenes)"],
        ["⚠️", "Texto por defecto", "Agregar Tipo/Clase en Excel o en config_textos.py"],
        ["📷 (Sala)", "Imagen sala por defecto", "Tomar foto del bloqueo en sala eléctrica"],
        ["📷 (Planta)", "Imagen planta por defecto", "Crear carpeta con fotos en IMAGENES_EN_PLANTA"],
        ["🔴", "Img Ref Planta=SI sin carpeta", "CRÍTICO: Crear carpeta del TAG en planta"],
    ]
    
    tabla_leyenda = Table(leyenda, colWidths=[20*mm, 50*mm, 100*mm])
    tabla_leyenda.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(tabla_leyenda)
    
    # Construir PDF
    doc.build(story)
    
    print(f"📄 Reporte de fichas generado: {ruta_salida}")
    return ruta_salida
