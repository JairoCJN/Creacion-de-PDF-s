# procesador.py - Procesamiento de archivos Excel
# ================================================

import os
import pandas as pd
from datetime import datetime

import config
from config_elementos import (
    ELEMENTOS_CONFIG,
    USAR_IMAGENES_POR_DEFECTO,
    TIPO_PLANTA,
)
from config_textos import usa_texto_por_defecto
from columnas import buscar_columna_flexible
from imagenes import ruta_imagen_por_nombre
from planta import carpeta_imagenes_planta_por_tag, obtener_imagen_por_defecto
from ficha_bloqueo_nuevo_formato import generar_ficha_bloqueo
from utils import get_str_or_empty, safe_tag_filename
from elementos import construir_elementos_para_ficha, calcular_puntos_bloqueo, hay_elementos_planta
from comparador import generar_id_registro, calcular_hash_datos
from reporte_fichas import generar_reporte_ccm


# ==========================
# FILTROS DE PROCESAMIENTO
# ==========================
# Dejar en None para procesar todos los Excels
SE_SELECCIONADA = None
CODIGO_CCM_SELECCIONADO = None

# Filtro por IDs específicos (para procesar solo nuevos o modificados)
FILTRAR_IDS = None  # Set de _id_registro a procesar


def procesar_un_excel(ruta_excel: str, df_general: pd.DataFrame) -> pd.DataFrame:
    """
    Procesa un archivo Excel y genera las fichas de bloqueo correspondientes.
    
    Args:
        ruta_excel: Ruta completa al archivo Excel
        df_general: DataFrame acumulativo con todos los registros procesados
    
    Returns:
        DataFrame actualizado con los nuevos registros
    """
    print(f"\n{'='*80}")
    print(f"📄 Leyendo Excel: {os.path.basename(ruta_excel)}")
    print(f"{'='*80}")
    
    try:
        df_raw = pd.read_excel(ruta_excel)
    except Exception as e:
        print(f"❌ Error al leer el archivo Excel: {e}")
        return df_general

    # ===== Datos básicos de S.E. y CCM =====
    try:
        se_principal = str(df_raw.columns[0]).strip()
        codigo_ccm = str(df_raw.iloc[0, 0]).strip()
    except Exception as e:
        print(f"❌ Error al extraer S.E. y CCM: {e}")
        return df_general
    
    print(f"📍 S.E. PRINCIPAL: {se_principal}")
    print(f"📍 Código CCM: {codigo_ccm}")

    # Filtrar por Sala Eléctrica y Código CCM si es necesario
    if SE_SELECCIONADA and se_principal != SE_SELECCIONADA:
        print(f"⏭️  Se omite este Excel (S.E. '{se_principal}' != '{SE_SELECCIONADA}')")
        print(f"   🔍 Debug: repr(se_principal)={repr(se_principal)}, repr(SE_SELECCIONADA)={repr(SE_SELECCIONADA)}")
        return df_general
    
    if CODIGO_CCM_SELECCIONADO and codigo_ccm != CODIGO_CCM_SELECCIONADO:
        print(f"⏭️  Se omite este Excel (CCM '{codigo_ccm}' != '{CODIGO_CCM_SELECCIONADO}')")
        print(f"   🔍 Debug: repr(codigo_ccm)={repr(codigo_ccm)}, repr(CODIGO_CCM_SELECCIONADO)={repr(CODIGO_CCM_SELECCIONADO)}")
        return df_general

    # ========= CARPETA DE IMÁGENES (SALA ELÉCTRICA) =========
    nombre_excel = os.path.basename(ruta_excel)
    nombre_sin_ext, _ = os.path.splitext(nombre_excel)

    carpeta_por_excel = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_sin_ext}-BLOQUEO_ELECTRICO"
    )
    
    # Variante con guión bajo
    carpeta_por_excel_underscore = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_sin_ext}_BLOQUEO_ELECTRICO"
    )

    se_norm = se_principal.replace(" ", "")
    codigo_ccm_norm = codigo_ccm.replace(" ", "")
    nombre_carpeta_img_old = f"{se_norm}-{codigo_ccm_norm}"
    carpeta_por_se_ccm = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_carpeta_img_old}-BLOQUEO_ELECTRICO"
    )
    
    # Variante con guión bajo
    carpeta_por_se_ccm_underscore = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_carpeta_img_old}_BLOQUEO_ELECTRICO"
    )
    
    # Variante usando SE-CCM con espacios (más probable)
    nombre_se_ccm_espacios = f"{se_principal}-{codigo_ccm}"
    carpeta_por_se_ccm_espacios = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_se_ccm_espacios}-BLOQUEO_ELECTRICO"
    )
    carpeta_por_se_ccm_espacios_underscore = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_se_ccm_espacios}_BLOQUEO_ELECTRICO"
    )

    posibles_carpetas = [
        carpeta_por_excel, 
        carpeta_por_excel_underscore,
        carpeta_por_se_ccm_espacios,           # SE-CCM con espacios, guión
        carpeta_por_se_ccm_espacios_underscore, # SE-CCM con espacios, guión bajo
        carpeta_por_se_ccm, 
        carpeta_por_se_ccm_underscore
    ]
    
    # DEBUG: Mostrar carpetas buscadas
    print(f"🔍 Buscando carpeta de imágenes...")
    print(f"   Nombre Excel: {repr(nombre_sin_ext)}")
    for i, carpeta in enumerate(posibles_carpetas):
        existe = "✅" if os.path.isdir(carpeta) else "❌"
        print(f"   {existe} {os.path.basename(carpeta)}")
    
    # DEBUG: Listar carpetas similares en el directorio
    if os.path.isdir(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO):
        carpetas_existentes = os.listdir(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO)
        # Buscar carpetas que contengan parte del nombre
        nombre_base = nombre_sin_ext[:20]  # Primeros 20 caracteres
        similares = [c for c in carpetas_existentes if nombre_base.lower() in c.lower()]
        if similares:
            print(f"   📂 Carpetas similares encontradas:")
            for s in similares[:3]:
                print(f"      → {repr(s)}")
    
    config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = None
    
    for carpeta in posibles_carpetas:
        if os.path.isdir(carpeta):
            config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = carpeta
            break

    if config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION is None:
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = carpeta_por_excel
        print("⚠️  Ninguna carpeta de imágenes de sala eléctrica existe")
    else:
        print(f"📁 Carpeta de imágenes: {os.path.basename(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION)}")

    # Carpeta de salida para PDFs - organizada por S.E. / CCM
    # Sanitizar nombres para usarlos como nombre de carpeta
    def sanitizar_nombre_carpeta(nombre):
        nombre = nombre.replace("/", "-").replace("\\", "-").replace(":", "-").replace("*", "-")
        nombre = nombre.replace("?", "-").replace('"', "-").replace("<", "-").replace(">", "-").replace("|", "-")
        return nombre.strip()
    
    se_carpeta = sanitizar_nombre_carpeta(se_principal)
    ccm_carpeta = sanitizar_nombre_carpeta(codigo_ccm)
    
    carpeta_salida_pdfs = os.path.join(config.CARPETA_SALIDA_BASE, se_carpeta, ccm_carpeta)
    os.makedirs(carpeta_salida_pdfs, exist_ok=True)
    print(f"💾 PDFs se guardarán en: {carpeta_salida_pdfs}\n")

    # ========= LIMPIEZA ESTRUCTURA EXCEL =========
    try:
        tmp = df_raw.iloc[1:].reset_index(drop=True)
        tmp.columns = tmp.iloc[0]
        
        df = tmp.iloc[1:].reset_index(drop=True)
        df = df.dropna(how="all")  # Solo elimina FILAS completamente vacías
        df = df.reset_index(drop=True)

        df["se_principal"] = se_principal
        df["codigo_ccm"] = codigo_ccm

        # Limpiar espacios en las cabeceras
        df.columns = [str(c).strip() for c in df.columns]
        
        # Eliminar columnas duplicadas (mantener la primera)
        df = df.loc[:, ~df.columns.duplicated()]
        
        print("📋 Columnas detectadas:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i}. {col}")
        
        # 🔥 MAPEAR COLUMNAS usando buscar_columna_flexible
        print(f"\n🗺️  Mapeando columnas...")
        
        nombre_archivo = os.path.basename(ruta_excel)
        
        # Buscar columnas (TAG es obligatorio, el resto opcionales)
        try:
            col_tag = buscar_columna_flexible(df, ['TAG', 'Tag', 'tag', 'EQUIPO TAG', 'Equipo TAG', 'equipo tag'], nombre_archivo, obligatorio=True)
            print(f"   ✅ TAG → '{col_tag}'")
        except ValueError as e:
            print(f"❌ {e}")
            return df_general
        
        # Columna N° (número de fila) - importante para ID único
        col_n = buscar_columna_flexible(df, ['N°', 'N', 'No', 'NO', 'Nro', 'NRO', '#', 'Numero', 'NUMERO'], nombre_archivo, obligatorio=False)
        if col_n:
            print(f"   ✅ N° → '{col_n}'")
        else:
            print(f"   ⚠️  N° → NO ENCONTRADA (se usará índice de fila)")
        
        col_ubicacion = buscar_columna_flexible(df, ['Ubicacion', 'Ubicación', 'UBICACION', 'Location'], nombre_archivo, obligatorio=False)
        col_equipo = buscar_columna_flexible(df, ['Equipo', 'EQUIPO', 'Equipment'], nombre_archivo, obligatorio=False)
        col_descripcion = buscar_columna_flexible(df, ['Descripcion', 'Descripción', 'DESCRIPCION', 'Description'], nombre_archivo, obligatorio=False)
        
        # NUEVAS COLUMNAS: Tipo y Clase
        col_tipo = buscar_columna_flexible(df, ['Tipo', 'TIPO', 'Type'], nombre_archivo, obligatorio=False)
        col_clase = buscar_columna_flexible(df, ['Clase', 'CLASE', 'Class'], nombre_archivo, obligatorio=False)
        
        col_selector = buscar_columna_flexible(df, ELEMENTOS_CONFIG["selector"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_palanca = buscar_columna_flexible(df, ELEMENTOS_CONFIG["palanca"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_interruptor = buscar_columna_flexible(df, ELEMENTOS_CONFIG["interruptor"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_breaker = buscar_columna_flexible(df, ELEMENTOS_CONFIG["breaker"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_valv_neu = buscar_columna_flexible(df, ELEMENTOS_CONFIG["valvulas_neumaticas"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_valv_hid = buscar_columna_flexible(df, ELEMENTOS_CONFIG["valvulas_hidraulicas"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_boton_emerg = buscar_columna_flexible(df, ELEMENTOS_CONFIG["boton_emergencia"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_llave_meneque = buscar_columna_flexible(df, ELEMENTOS_CONFIG["llave_meneque"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_selector_planta = buscar_columna_flexible(df, ELEMENTOS_CONFIG["selector_planta"]["columnas_excel"], nombre_archivo, obligatorio=False)
        col_lugar = buscar_columna_flexible(df, ['Lugar', 'LUGAR', 'Place', 'Area', 'AREA'], nombre_archivo, obligatorio=False)
        col_imagen_ref_planta = buscar_columna_flexible(df, ['Imagen Referencia Planta', 'IMAGEN REFERENCIA PLANTA', 'Img Ref Planta', 'Imagen Ref Planta'], nombre_archivo, obligatorio=False)
        
        # Mostrar mapeo
        _mostrar_mapeo_columnas(col_ubicacion, col_equipo, col_descripcion, col_tipo, col_clase,
                                col_selector, col_palanca, col_interruptor, col_valv_neu, 
                                col_valv_hid, col_boton_emerg, col_lugar, col_imagen_ref_planta)
        
    except Exception as e:
        print(f"❌ Error al limpiar estructura del Excel: {e}")
        import traceback
        traceback.print_exc()
        return df_general

    total_filas = len(df)
    print(f"\n📊 Total de filas en el Excel: {total_filas}")

    if config.NUM_FICHAS_A_GENERAR is None or config.NUM_FICHAS_A_GENERAR <= 0:
        n_a_generar = total_filas
    else:
        n_a_generar = min(config.NUM_FICHAS_A_GENERAR, total_filas)

    print(f"⚙️  Se procesarán: {n_a_generar} filas\n")

    # ==========================
    # Preparar datos para df_general
    # ==========================
    df_para_general = df.copy()
    for col in config.COLUMNAS_DF_GENERAL:
        if col not in df_para_general.columns:
            df_para_general[col] = ""
    df_para_general = df_para_general[config.COLUMNAS_DF_GENERAL]

    start_idx_general = len(df_general)
    df_general = pd.concat([df_general, df_para_general], ignore_index=True)

    # ==========================
    # RECORRER FILAS Y GENERAR PDF
    # ==========================
    for idx in range(n_a_generar):
        fila = df.iloc[idx]
        idx_general = start_idx_general + idx

        # RESETEAR columnas de tracking para este registro (evita valores antiguos)
        df_general.at[idx_general, "Informe generado"] = False  # Por defecto False
        df_general.at[idx_general, "Usa Texto Por Defecto"] = False
        df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
        df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
        df_general.at[idx_general, "Error Columna"] = ""
        
        # SIEMPRE guardar se_principal y codigo_ccm (necesario para el reporte)
        df_general.at[idx_general, "se_principal"] = se_principal
        df_general.at[idx_general, "codigo_ccm"] = codigo_ccm

        # Obtener TAG
        raw_tag = fila.get(col_tag, None)
        tag = "" if pd.isna(raw_tag) else str(raw_tag).strip()
        identificacion = tag
        
        # Obtener N° (número de fila) para el ID único
        if col_n:
            raw_n = fila.get(col_n, None)
            numero_fila = "" if pd.isna(raw_n) else str(raw_n).strip()
        else:
            numero_fila = str(idx + 1)  # Usar índice + 1 como fallback
        
        # Generar ID único del registro
        id_registro = generar_id_registro(se_principal, codigo_ccm, numero_fila)
        
        # Guardar N° y _id_registro en df_general
        df_general.at[idx_general, "N"] = numero_fila
        df_general.at[idx_general, "_id_registro"] = id_registro
        
        # FILTRO POR IDs: Si está activo, verificar si este ID debe procesarse
        if FILTRAR_IDS is not None and id_registro not in FILTRAR_IDS:
            # Este registro no está en la lista de IDs a procesar
            continue
        
        # Obtener datos básicos
        ubicacion_excel = get_str_or_empty(fila, col_ubicacion)
        equipo = get_str_or_empty(fila, col_equipo)
        descripcion = get_str_or_empty(fila, col_descripcion)
        
        # NUEVOS: Tipo y Clase
        tipo = get_str_or_empty(fila, col_tipo)
        clase = get_str_or_empty(fila, col_clase)
        
        # NUEVO: Lugar (se usa para area y ubicacion_planta)
        lugar = get_str_or_empty(fila, col_lugar)
        
        # NUEVO: Imagen Referencia Planta (SI/NO)
        imagen_ref_planta = get_str_or_empty(fila, col_imagen_ref_planta)
        tiene_imagen_ref_planta = imagen_ref_planta.upper() == "SI"
        
        # Debug: mostrar qué se está leyendo (solo primera fila)
        if idx == 0:
            print(f"  🔍 Debug lectura de columnas (primera fila):")
            print(f"     TAG: {repr(tag)}")
            print(f"     Ubicacion: {repr(ubicacion_excel)}")
            print(f"     Equipo: {repr(equipo)}")
            print(f"     Descripcion: {repr(descripcion)}")
            print(f"     Tipo: {repr(tipo)}")
            print(f"     Clase: {repr(clase)}")
            print(f"     Lugar: {repr(lugar)}")
            print(f"     Imagen Referencia Planta: {repr(imagen_ref_planta)} → {tiene_imagen_ref_planta}")

        # Area y ubicacion_planta ahora vienen de la columna Lugar
        area = lugar
        ubicacion_planta = lugar
        
        elaboracion = datetime.now().strftime('%Y-%m-%d')
        actualizacion = datetime.now().strftime('%Y-%m-%d')
        empresa = config.EMPRESA_DEFECTO

        # UBICACION: S.E. + CODIGO_CCM + ubicación del excel
        ubicacion_base = f"{se_principal} {codigo_ccm}"
        
        if ubicacion_excel:
            ubicacion = f"{ubicacion_base} {ubicacion_excel}"
        else:
            ubicacion = ubicacion_base

        # Obtener carpeta de imágenes de planta
        carpeta_planta_tag, carpeta_planta_ok, hay_imgs_planta = carpeta_imagenes_planta_por_tag(tag)

        # Si lugar está vacío o "Sin definir", extraer de la carpeta de planta
        # Ej: D:\REPSOL_NUEVO\IMAGENES_EN_PLANTA\U-50_PLANTA\50-GM-201A -> "U-50"
        if not lugar or lugar.lower() == "sin definir":
            if carpeta_planta_ok and carpeta_planta_tag:
                # Obtener carpeta padre (ej: U-50_PLANTA)
                carpeta_padre = os.path.basename(os.path.dirname(carpeta_planta_tag))
                # Extraer lo que va antes de "_PLANTA"
                if "_PLANTA" in carpeta_padre.upper():
                    lugar_extraido = carpeta_padre.upper().split("_PLANTA")[0]
                    lugar = lugar_extraido
                    area = lugar
                    ubicacion_planta = lugar
                    print(f"  📍 Lugar extraído de carpeta: {lugar}")

        # Nombre del PDF
        safe_tag = safe_tag_filename(tag, idx)
        pdf_filename = os.path.join(carpeta_salida_pdfs, f"ficha_{safe_tag}.pdf")

        # Analytics de carpetas / imágenes
        check_carpeta_bloq_sala = os.path.isdir(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION)
        df_general.at[idx_general, "Carpeta Bloqueo en Sala Electrica"] = check_carpeta_bloq_sala

        # Imagen izquierda (sala eléctrica)
        ruta_imagen_izq, status_img_sala = ruta_imagen_por_nombre(tag)
        df_general.at[idx_general, "Imagen Bloqueo en Sala Electrica"] = status_img_sala

        # Carpeta/imágenes de planta (derecha) usando el ÍNDICE
        df_general.at[idx_general, "Carpeta Bloqueo en Planta"] = carpeta_planta_ok
        df_general.at[idx_general, "Imagen Bloqueo en Planta"] = hay_imgs_planta

        # Guardar Tipo, Clase, Descripcion, Ubicacion, TAG, Equipo en df_general
        df_general.at[idx_general, "TAG"] = tag
        df_general.at[idx_general, "Ubicacion"] = ubicacion_excel
        df_general.at[idx_general, "Equipo"] = equipo
        df_general.at[idx_general, "Descripcion"] = descripcion
        df_general.at[idx_general, "Tipo"] = tipo
        df_general.at[idx_general, "Clase"] = clase
        df_general.at[idx_general, "Lugar"] = lugar
        df_general.at[idx_general, "Imagen Referencia Planta"] = imagen_ref_planta

        print(f"\n{'─'*80}")
        print(f"[{idx+1}/{n_a_generar}] 🏷️  TAG: {repr(tag)}")
        print(f"{'─'*80}")
        print(f"  📍 Ubicación Excel: {ubicacion_excel}")
        print(f"  📍 Ubicación ficha: {ubicacion}")
        print(f"  📍 Ubicación planta: {ubicacion_planta}")
        print(f"  🏷️  Tipo: {tipo}, Clase: {clase}")
        print(f"  🖼️  Imagen Ref Planta: {imagen_ref_planta} → {'Requiere' if tiene_imagen_ref_planta else 'No requiere'}")
        print(f"  🖼️  Imagen sala: {ruta_imagen_izq if ruta_imagen_izq else 'No encontrada'}")
        print(f"  🏭 Carpeta planta: {carpeta_planta_tag if carpeta_planta_ok else 'NO ENCONTRADA'}")

        # Obtener elementos de bloqueo
        selector = get_str_or_empty(fila, col_selector)
        palanca = get_str_or_empty(fila, col_palanca)
        interruptor = get_str_or_empty(fila, col_interruptor)
        breaker = get_str_or_empty(fila, col_breaker)
        valv_neumaticas = get_str_or_empty(fila, col_valv_neu)
        valv_hidraulicas = get_str_or_empty(fila, col_valv_hid)
        boton_emergencia = get_str_or_empty(fila, col_boton_emerg)
        llave_meneque = get_str_or_empty(fila, col_llave_meneque)
        selector_planta = get_str_or_empty(fila, col_selector_planta)

        # Guardar en df_general
        df_general.at[idx_general, "Selector"] = selector
        df_general.at[idx_general, "Palanca"] = palanca
        df_general.at[idx_general, "Interruptor"] = interruptor
        df_general.at[idx_general, "Breaker"] = breaker
        df_general.at[idx_general, "Valvulas Neumaticas"] = valv_neumaticas
        df_general.at[idx_general, "Valvulas Hidraulicas"] = valv_hidraulicas
        df_general.at[idx_general, "Boton de emergencia"] = boton_emergencia
        df_general.at[idx_general, "Llave Meneque"] = llave_meneque
        df_general.at[idx_general, "Selector Planta"] = selector_planta
        
        # Calcular y guardar hash de datos para detección de cambios
        hash_datos = calcular_hash_datos(df_general.loc[idx_general])
        df_general.at[idx_general, "_hash_datos"] = hash_datos

        # 🔥 Construir diccionario de valores de elementos
        valores_elementos = {
            "selector": selector,
            "palanca": palanca,
            "interruptor": interruptor,
            "breaker": breaker,
            "valvulas_neumaticas": valv_neumaticas,
            "valvulas_hidraulicas": valv_hidraulicas,
            "boton_emergencia": boton_emergencia,
            "llave_meneque": llave_meneque,
            "selector_planta": selector_planta,
        }

        # Construir elementos en el formato correcto
        elementos_electricos, elementos_planta = construir_elementos_para_ficha(valores_elementos)
        
        # ⚠️ VALIDACIÓN: Debe haber al menos 1 elemento eléctrico
        if len(elementos_electricos) == 0:
            print(f"  ⚠️ ADVERTENCIA: TAG '{tag}' no tiene elementos eléctricos.")
            print(f"     Selector: {repr(selector)}")
            print(f"     Palanca: {repr(palanca)}")
            print(f"     Interruptor: {repr(interruptor)}")
            print(f"     Breaker: {repr(breaker)}")
            print(f"  ⏭️  Se omitirá la generación de PDF para este TAG.")
            df_general.at[idx_general, "Informe generado"] = False
            df_general.at[idx_general, "_pdf_generado"] = False
            df_general.at[idx_general, "_pdf_actualizado"] = False
            df_general.at[idx_general, "Error Columna"] = "SIN ELEMENTOS ELECTRICOS"
            # Resetear columnas de tracking (no se generó el PDF)
            df_general.at[idx_general, "Usa Texto Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
            continue  # Saltar al siguiente TAG

        print(f"\n  📋 Elementos eléctricos: {len(elementos_electricos)}")
        if len(elementos_electricos) == 0:
            print(f"     ⚠️ NO HAY ELEMENTOS ELÉCTRICOS")
        else:
            for elem in elementos_electricos:
                print(f"     ├─ {elem['tipo']}: {elem['nombre']}")
        
        print(f"  🏭 Elementos planta: {len(elementos_planta)}")
        if len(elementos_planta) == 0:
            print(f"     ℹ️  Sin elementos de planta (OK)")
        else:
            for elem in elementos_planta:
                print(f"     ├─ {elem['tipo']}: {elem['nombre']}")

        # 🔢 CALCULAR PUNTOS DE BLOQUEO (suma de todos los elementos)
        total_puntos_bloqueo = calcular_puntos_bloqueo(
            elementos_electricos, elementos_planta
        )
        
        print(f"  🔢 Total puntos de bloqueo: {total_puntos_bloqueo}")
        
        # ========================================
        # 🖼️ LÓGICA DE IMÁGENES
        # ========================================
        
        # Verificar si hay elementos de planta
        tiene_elementos_planta = hay_elementos_planta(valores_elementos)
        
        # NUEVA LÓGICA: Requiere imagen de planta si tiene elementos O si Imagen Referencia Planta = SI
        requiere_imagen_planta = tiene_elementos_planta or tiene_imagen_ref_planta
        
        # Variables para trackear uso de valores por defecto
        usa_imagen_sala_defecto = False
        usa_imagen_planta_defecto = False
        usa_texto_defecto, motivo_texto_defecto = usa_texto_por_defecto(tipo, clase)
        
        # --- IMAGEN DE SALA ELÉCTRICA ---
        imagen_sala_ok = bool(ruta_imagen_izq)
        
        if not ruta_imagen_izq:
            if USAR_IMAGENES_POR_DEFECTO:
                print(f"  🔄 Buscando imagen por defecto para SALA ELÉCTRICA...")
                ruta_imagen_izq = obtener_imagen_por_defecto(tipo, clase, es_planta=False)
                imagen_sala_ok = bool(ruta_imagen_izq)
                if imagen_sala_ok:
                    usa_imagen_sala_defecto = True
                    print(f"  ⚠️  Usando imagen por defecto para sala eléctrica")
            else:
                print(f"  ❌ No hay imagen de sala eléctrica y USAR_IMAGENES_POR_DEFECTO=False")
                imagen_sala_ok = False
        
        # --- IMAGEN DE PLANTA (si tiene elementos O si Imagen Referencia Planta = SI) ---
        ruta_imagen_der_sup = ""
        imagen_planta_ok = True  # Por defecto OK si no necesita imagen
        
        if requiere_imagen_planta:
            if carpeta_planta_ok and hay_imgs_planta:
                # Usar la carpeta real encontrada
                ruta_imagen_der_sup = carpeta_planta_tag
                imagen_planta_ok = True
                print(f"  ✅ Usando imágenes reales de planta: {carpeta_planta_tag}")
            elif USAR_IMAGENES_POR_DEFECTO:
                # Usar imagen por defecto (ya sea por elementos de planta o por referencia)
                print(f"  🔄 Buscando imagen por defecto para PLANTA...")
                ruta_imagen_der_sup = obtener_imagen_por_defecto(tipo, clase, es_planta=True)
                imagen_planta_ok = bool(ruta_imagen_der_sup)
                if imagen_planta_ok:
                    usa_imagen_planta_defecto = True
                    print(f"  ⚠️  Usando imagen por defecto para planta")
                else:
                    print(f"  ❌ No se encontró imagen por defecto")
            else:
                # No hay carpeta real y USAR_IMAGENES_POR_DEFECTO = False
                if tiene_imagen_ref_planta:
                    print(f"  ❌ Imagen Referencia Planta = SI pero NO hay carpeta de imágenes")
                else:
                    print(f"  ❌ No hay imagen de planta y USAR_IMAGENES_POR_DEFECTO=False")
                imagen_planta_ok = False
        else:
            print(f"  ℹ️  Sin elementos de planta ni referencia, no se requiere imagen de planta")
        
        # --- VALIDACIÓN DE IMÁGENES ---
        if not imagen_sala_ok:
            print(f"  ⏭️  Se omitirá la generación de PDF (falta imagen de sala eléctrica)")
            df_general.at[idx_general, "Informe generado"] = False
            df_general.at[idx_general, "_pdf_generado"] = False
            df_general.at[idx_general, "_pdf_actualizado"] = False
            df_general.at[idx_general, "Error Columna"] = "FALTA IMAGEN SALA ELECTRICA"
            # Resetear columnas de tracking (no se generó el PDF)
            df_general.at[idx_general, "Usa Texto Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
            continue
        
        if not imagen_planta_ok:
            print(f"  ⏭️  Se omitirá la generación de PDF (falta imagen de planta)")
            df_general.at[idx_general, "Informe generado"] = False
            df_general.at[idx_general, "_pdf_generado"] = False
            df_general.at[idx_general, "_pdf_actualizado"] = False
            # Error específico si es por Imagen Referencia Planta = SI
            if tiene_imagen_ref_planta:
                df_general.at[idx_general, "Error Columna"] = "IMG REF PLANTA=SI SIN CARPETA"
            else:
                df_general.at[idx_general, "Error Columna"] = "FALTA IMAGEN PLANTA"
            # Resetear columnas de tracking (no se generó el PDF)
            df_general.at[idx_general, "Usa Texto Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
            continue
        
        # Preparar argumentos para generar_ficha_bloqueo
        args = {
            "pdf_filename": pdf_filename,
            "elementos_electricos": elementos_electricos,  # ✅ Lista de dicts
            "elementos_planta": elementos_planta,          # ✅ Lista de dicts
            "ubicacion_sala_electrica": codigo_ccm,
            "ubicacion_planta": ubicacion_planta,
            "ubicacion": ubicacion,
            "area": area,
            "elaboracion": elaboracion,
            "equipo": equipo,
            "identificacion": identificacion,
            "empresa": empresa,
            "ruta_imagen_izq": ruta_imagen_izq,
            "ruta_imagen_der_sup": ruta_imagen_der_sup,
            "actualizacion": actualizacion,
            "puntos_bloqueo": str(total_puntos_bloqueo),  # ✅ Solo el número
            "tipo": tipo,      # ✅ Para texto dinámico en secuencias
            "clase": clase     # ✅ Para texto dinámico en secuencias
        }

        # Llamar a generar_ficha_bloqueo con manejo de errores
        if config.GENERAR_REPORTES:
            try:
                generar_ficha_bloqueo(**args)
                # Usar .at[] en lugar de .loc[] para asignación escalar
                df_general.at[idx_general, "Informe generado"] = True
                df_general.at[idx_general, "_pdf_generado"] = True
                df_general.at[idx_general, "_pdf_actualizado"] = True
                df_general.at[idx_general, "_fecha_modificacion"] = datetime.now().isoformat()
                # Guardar tracking de valores por defecto (solo cuando se generó el PDF)
                df_general.at[idx_general, "Usa Texto Por Defecto"] = usa_texto_defecto
                df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = usa_imagen_sala_defecto
                df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = usa_imagen_planta_defecto
                print(f"\n  ✅ PDF generado exitosamente")
            except Exception as e:
                print(f"\n  ❌ Error generando PDF: {e}")
                print(f"\n  🔍 Detalles del error:")
                import traceback
                traceback.print_exc()
                df_general.at[idx_general, "Informe generado"] = False
                df_general.at[idx_general, "_pdf_generado"] = False
                df_general.at[idx_general, "_pdf_actualizado"] = False
                # Resetear tracking (no se generó el PDF por error)
                df_general.at[idx_general, "Usa Texto Por Defecto"] = False
                df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
                df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
        else:
            df_general.at[idx_general, "Informe generado"] = False
            # Resetear tracking (modo análisis, no se generó PDF)
            df_general.at[idx_general, "Usa Texto Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Sala Por Defecto"] = False
            df_general.at[idx_general, "Usa Imagen Planta Por Defecto"] = False
            print(f"  ⏭️  PDF no generado (modo análisis)")

    print(f"\n{'='*80}\n")
    
    # Generar reporte individual del CCM
    if config.GENERAR_REPORTES:
        try:
            generar_reporte_ccm(df_general, se_principal, codigo_ccm, carpeta_salida_pdfs)
        except Exception as e:
            print(f"  ⚠️ Error generando reporte CCM: {e}")
    
    return df_general


def _mostrar_mapeo_columnas(col_ubicacion, col_equipo, col_descripcion, col_tipo, col_clase,
                            col_selector, col_palanca, col_interruptor, col_valv_neu, 
                            col_valv_hid, col_boton_emerg, col_lugar, col_imagen_ref_planta):
    """Muestra el mapeo de columnas encontradas."""
    
    if col_ubicacion:
        print(f"   ✅ Ubicacion → '{col_ubicacion}'")
    else:
        print(f"   ⚠️  Ubicacion → NO ENCONTRADA")
    
    if col_equipo:
        print(f"   ✅ Equipo → '{col_equipo}'")
    else:
        print(f"   ⚠️  Equipo → NO ENCONTRADA")
    
    if col_descripcion:
        print(f"   ✅ Descripcion → '{col_descripcion}'")
    else:
        print(f"   ⚠️  Descripcion → NO ENCONTRADA")
    
    if col_tipo:
        print(f"   ✅ Tipo → '{col_tipo}'")
    else:
        print(f"   ⚠️  Tipo → NO ENCONTRADA")
        
    if col_clase:
        print(f"   ✅ Clase → '{col_clase}'")
    else:
        print(f"   ⚠️  Clase → NO ENCONTRADA")
        
    if col_selector:
        print(f"   ✅ Selector → '{col_selector}'")
    else:
        print(f"   ⚠️  Selector → NO ENCONTRADA")
        
    if col_palanca:
        print(f"   ✅ Palanca → '{col_palanca}'")
    else:
        print(f"   ⚠️  Palanca → NO ENCONTRADA")
        
    if col_interruptor:
        print(f"   ✅ Interruptor → '{col_interruptor}'")
    else:
        print(f"   ⚠️  Interruptor → NO ENCONTRADA")
        
    if col_valv_neu:
        print(f"   ✅ Valvulas Neumaticas → '{col_valv_neu}'")
    else:
        print(f"   ⚠️  Valvulas Neumaticas → NO ENCONTRADA")
        
    if col_valv_hid:
        print(f"   ✅ Valvulas Hidraulicas → '{col_valv_hid}'")
    else:
        print(f"   ⚠️  Valvulas Hidraulicas → NO ENCONTRADA")
        
    if col_boton_emerg:
        print(f"   ✅ Boton de emergencia → '{col_boton_emerg}'")
    else:
        print(f"   ⚠️  Boton de emergencia → NO ENCONTRADA")
    
    if col_lugar:
        print(f"   ✅ Lugar → '{col_lugar}'")
    else:
        print(f"   ⚠️  Lugar → NO ENCONTRADA")
    
    if col_imagen_ref_planta:
        print(f"   ✅ Imagen Referencia Planta → '{col_imagen_ref_planta}'")
    else:
        print(f"   ⚠️  Imagen Referencia Planta → NO ENCONTRADA")


def limpiar_df_general(df_general: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y normaliza el DataFrame general.
    
    Args:
        df_general: DataFrame con todos los registros procesados
    
    Returns:
        DataFrame limpio y normalizado
    """
    print("🧹 Limpiando DataFrame general...")
    
    # Limpieza de TAG
    def _limpiar_tag_final(x):
        if isinstance(x, float) and pd.isna(x):
            return ""
        return str(x).strip()

    df_general["TAG"] = df_general["TAG"].apply(_limpiar_tag_final).replace("nan", "")
    
    # Marcar TAGs faltantes (solo si no tiene ya otro error)
    mask_falta_tag = (df_general["TAG"].isna()) | (df_general["TAG"] == "")
    mask_sin_error = (df_general["Error Columna"].isna()) | (df_general["Error Columna"] == "")
    df_general.loc[mask_falta_tag & mask_sin_error, "Error Columna"] = "FALTA TAG"

    # Marcar TAGs duplicados
    mask_dup = df_general["TAG"].duplicated(keep=False) & (df_general["TAG"] != "")
    df_general.loc[mask_dup, "Error Columna"] = "TAG DUPLICADO"

    # Normalizar columnas booleanas
    cols_bool = [
        "Imagen Bloqueo en Sala Electrica",
        "Imagen Bloqueo en Planta",
        "Carpeta Bloqueo en Sala Electrica",
        "Carpeta Bloqueo en Planta",
        "Informe generado",
        "Excel Bloqueo en Sala Electrica",
        "Excel Bloqueo en Planta",
        "_pdf_generado",
        "_pdf_actualizado",
        "Usa Texto Por Defecto",
        "Usa Imagen Sala Por Defecto",
        "Usa Imagen Planta Por Defecto",
    ]
    
    for col in cols_bool:
        if col in df_general.columns:
            # Convertir explícitamente a booleano real
            df_general[col] = df_general[col].apply(
                lambda x: True if x in [True, "True", "TRUE", 1, "1", "true"] else False
            )
    
    # Asegurar que existen todas las columnas de control
    for col in config.COLUMNAS_CONTROL:
        if col not in df_general.columns:
            df_general[col] = ""
    
    print("✅ DataFrame limpio")
    return df_general
