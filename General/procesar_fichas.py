import os
import pandas as pd
import config
from ficha_bloqueo_nuevo_formato import generar_ficha_bloqueo
from columnas import buscar_columna_flexible
from imagenes import ruta_imagen_por_nombre
from planta import (
    construir_indice_planta, 
    carpeta_imagenes_planta_por_tag,
    obtener_imagen_por_defecto,
    hay_elementos_planta
)
from excels import iter_excels
from reportes import generar_reporte_carpetas_sin_tag
from datetime import datetime

# Opción de S.E. Específica y Código CCM (dejar `None` para no filtrar por estos valores)
SE_SELECCIONADA = None  # Cambia el valor de la S.E. que deseas procesar, o déjalo en `None` para procesar todas.
CODIGO_CCM_SELECCIONADO = None  # Cambia el valor del Código CCM que deseas procesar, o déjalo en `None` para procesar todos.


def get_str_or_empty(fila_ser: pd.Series, col_name: str) -> str:
    """
    Devuelve una cadena vacía si el valor no existe o es NaN.
    
    Args:
        fila_ser: Serie de pandas (fila del DataFrame)
        col_name: Nombre de la columna (puede ser None si no existe)
    
    Returns:
        str: Valor de la columna o cadena vacía
    """
    # Si la columna no se encontró (None), retornar vacío
    if col_name is None:
        return ""
    
    # Si la columna no existe en el índice, retornar vacío
    if col_name not in fila_ser.index:
        return ""
    
    # Obtener el valor
    val = fila_ser[col_name]
    
    # Si es NaN, retornar vacío
    return "" if pd.isna(val) else str(val)


def _es_valor_valido(valor) -> bool:
    """
    Verifica si un valor es válido (no vacío, no None, no 0, no NaN).
    
    Args:
        valor: Valor a verificar
    
    Returns:
        bool: True si el valor es válido
    """
    if valor is None:
        return False
    
    # Convertir a string y limpiar
    valor_str = str(valor).strip()
    
    # Verificar si está vacío
    if not valor_str:
        return False
    
    # Verificar si es "nan"
    if valor_str.lower() == "nan":
        return False
    
    # Verificar si es cero (0, 0.0, "0", "0.0", etc.)
    try:
        if float(valor_str) == 0:
            return False
    except ValueError:
        pass  # No es un número, continuar
    
    return True


def construir_elementos_para_ficha(selector, palanca, interruptor, valv_neumaticas, valv_hidraulicas, boton_emergencia):
    """
    Construye las listas de elementos en el formato que espera crear_tabla_procedimiento_modular.
    
    REGLAS:
    - Selector, Palanca e Interruptor van juntos en elementos eléctricos
    - Solo puede haber válvulas neumáticas O hidráulicas, nunca ambas
    - Botón de emergencia va en elementos de planta
    
    Args:
        selector (str): Selector o vacío
        palanca (str): Palanca o vacío
        interruptor (str): Interruptor o vacío
        valv_neumaticas (str): Válvulas neumáticas o vacío
        valv_hidraulicas (str): Válvulas hidráulicas o vacío
        boton_emergencia (str): Botón de emergencia o vacío
    
    Returns:
        tuple: (elementos_electricos, elementos_planta)
            - elementos_electricos: Lista de dicts
            - elementos_planta: Lista de dicts
    """
    elementos_electricos = []
    elementos_planta = []
    
    # ===== ELEMENTOS ELÉCTRICOS =====
    
    if _es_valor_valido(selector):
        elementos_electricos.append({
            'cantidad': 1,
            'tipo': 'Selector',
            'nombre': str(selector).strip(),
            'descripcion': f'Selector {str(selector).strip()}'
        })
    
    if _es_valor_valido(palanca):
        elementos_electricos.append({
            'cantidad': 1,
            'tipo': 'Palanca',
            'nombre': str(palanca).strip(),
            'descripcion': f'Palanca {str(palanca).strip()}'
        })
    
    if _es_valor_valido(interruptor):
        elementos_electricos.append({
            'cantidad': 1,
            'tipo': 'Interruptor',
            'nombre': str(interruptor).strip(),
            'descripcion': f'Interruptor {str(interruptor).strip()}'
        })
    
    # ===== ELEMENTOS DE PLANTA =====
    # SOLO puede ser neumático O hidráulico, nunca ambos
    
    tiene_neumaticas = _es_valor_valido(valv_neumaticas)
    tiene_hidraulicas = _es_valor_valido(valv_hidraulicas)
    
    # Función auxiliar para obtener cantidad y nombres de válvulas
    def _procesar_valvulas(valor):
        """Convierte el valor a cantidad y nombres V1, V2, etc."""
        valor_str = str(valor).strip()
        try:
            cantidad = int(float(valor_str))
            nombres = ", ".join([f"V{i}" for i in range(1, cantidad + 1)])
            return cantidad, nombres
        except ValueError:
            # No es un número (ej: "Sin definir"), ignorar
            return 0, ""
    
    # Si hay ambas, priorizar neumáticas
    if tiene_neumaticas:
        cantidad, nombres = _procesar_valvulas(valv_neumaticas)
        
        if cantidad > 0:
            elementos_planta.append({
                'cantidad': cantidad,
                'tipo': 'Neumático',
                'nombre': nombres,
                'acc2_text': 'Bloquear las válvulas neumáticas de aspiración y descarga',
                'verificacion': 'Verificar que las válvulas estén cerradas y bloqueadas correctamente'
            })
        
        if tiene_hidraulicas:
            print(f"  ⚠️ Advertencia: Hay válvulas neumáticas E hidráulicas. Solo se procesarán las neumáticas.")
    
    elif tiene_hidraulicas:
        cantidad, nombres = _procesar_valvulas(valv_hidraulicas)
        
        if cantidad > 0:
            elementos_planta.append({
                'cantidad': cantidad,
                'tipo': 'Hidráulico',
                'nombre': nombres,
                'acc2_text': 'Bloquear las válvulas hidráulicas de aspiración y descarga',
                'verificacion': 'Verificar presión hidráulica en cero y válvulas bloqueadas'
            })
    
    # Botón de emergencia
    if _es_valor_valido(boton_emergencia):
        elementos_planta.append({
            'cantidad': 1,
            'tipo': 'Botón de emergencia',
            'nombre': str(boton_emergencia).strip(),
            'acc2_text': 'Bloquear el botón de emergencia',
            'verificacion': 'Verificar que el botón esté bloqueado y no se pueda activar'
        })
    
    return elementos_electricos, elementos_planta


def calcular_puntos_bloqueo(elementos_electricos, elementos_planta):
    """
    Calcula el total de puntos de bloqueo.
    
    Args:
        elementos_electricos: Lista de elementos eléctricos
        elementos_planta: Lista de elementos de planta
    
    Returns:
        int: Total de puntos de bloqueo
    """
    total_puntos = 0
    
    for elem in elementos_electricos:
        total_puntos += elem.get('cantidad', 1)
    
    for elem in elementos_planta:
        total_puntos += elem.get('cantidad', 1)
    
    return total_puntos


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

    se_norm = se_principal.replace(" ", "")
    codigo_ccm_norm = codigo_ccm.replace(" ", "")
    nombre_carpeta_img_old = f"{se_norm}-{codigo_ccm_norm}"
    carpeta_por_se_ccm = os.path.join(
        config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
        f"{nombre_carpeta_img_old}-BLOQUEO_ELECTRICO"
    )

    posibles_carpetas = [carpeta_por_excel, carpeta_por_se_ccm]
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

    # Carpeta de salida para PDFs
    carpeta_salida_pdfs = config.CARPETA_SALIDA_BASE
    os.makedirs(carpeta_salida_pdfs, exist_ok=True)
    print(f"💾 PDFs se guardarán en: {carpeta_salida_pdfs}\n")

    # ========= LIMPIEZA ESTRUCTURA EXCEL =========
    try:
        tmp = df_raw.iloc[1:].reset_index(drop=True)
        tmp.columns = tmp.iloc[0]
        
        df = tmp.iloc[1:].reset_index(drop=True)
        df = df.dropna(how="all")  # Solo elimina FILAS completamente vacías
        # NO eliminar columnas vacías para mantener todas las columnas del Excel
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
        
        col_ubicacion = buscar_columna_flexible(df, ['Ubicacion', 'Ubicación', 'UBICACION', 'Location'], nombre_archivo, obligatorio=False)
        col_equipo = buscar_columna_flexible(df, ['Equipo', 'EQUIPO', 'Equipment'], nombre_archivo, obligatorio=False)
        col_descripcion = buscar_columna_flexible(df, ['Descripcion', 'Descripción', 'DESCRIPCION', 'Description'], nombre_archivo, obligatorio=False)
        
        # NUEVAS COLUMNAS: Tipo y Clase
        col_tipo = buscar_columna_flexible(df, ['Tipo', 'TIPO', 'Type'], nombre_archivo, obligatorio=False)
        col_clase = buscar_columna_flexible(df, ['Clase', 'CLASE', 'Class'], nombre_archivo, obligatorio=False)
        
        col_selector = buscar_columna_flexible(df, ['Selector', 'SELECTOR'], nombre_archivo, obligatorio=False)
        col_palanca = buscar_columna_flexible(df, ['Palanca', 'PALANCA'], nombre_archivo, obligatorio=False)
        col_interruptor = buscar_columna_flexible(df, ['Interruptor', 'INTERRUPTOR'], nombre_archivo, obligatorio=False)
        col_valv_neu = buscar_columna_flexible(df, ['Valvulas Neumaticas', 'Válvulas Neumáticas', 'VALVULAS NEUMATICAS'], nombre_archivo, obligatorio=False)
        col_valv_hid = buscar_columna_flexible(df, ['Valvulas Hidraulicas', 'Válvulas Hidráulicas', 'VALVULAS HIDRAULICAS'], nombre_archivo, obligatorio=False)
        col_boton_emerg = buscar_columna_flexible(df, ['Boton de emergencia', 'Botón de emergencia', 'BOTON DE EMERGENCIA', 'Boton emergencia'], nombre_archivo, obligatorio=False)
        col_lugar = buscar_columna_flexible(df, ['Lugar', 'LUGAR', 'Place', 'Area', 'AREA'], nombre_archivo, obligatorio=False)
        
        # Mostrar mapeo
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
        
        # Tipo y Clase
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

        # Obtener TAG
        raw_tag = fila.get(col_tag, None)
        tag = "" if pd.isna(raw_tag) else str(raw_tag).strip()
        identificacion = tag
        
        # Obtener datos básicos
        ubicacion_excel = get_str_or_empty(fila, col_ubicacion)
        equipo = get_str_or_empty(fila, col_equipo)
        descripcion = get_str_or_empty(fila, col_descripcion)
        
        # NUEVOS: Tipo y Clase
        tipo = get_str_or_empty(fila, col_tipo)
        clase = get_str_or_empty(fila, col_clase)
        
        # NUEVO: Lugar (se usa para area y ubicacion_planta)
        lugar = get_str_or_empty(fila, col_lugar)
        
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

        # Area y ubicacion_planta ahora vienen de la columna Lugar
        area = lugar
        ubicacion_planta = lugar
        
        elaboracion = datetime.now().strftime('%Y-%m-%d')
        actualizacion = config.ACTUALIZACION_DEFECTO
        empresa = config.EMPRESA_DEFECTO

        # UBICACION: S.E. + CODIGO_CCM + ubicación del excel
        ubicacion_base = f"{se_principal} {codigo_ccm}"
        
        if ubicacion_excel:
            ubicacion = f"{ubicacion_base} {ubicacion_excel}"
        else:
            ubicacion = ubicacion_base

        # Obtener carpeta de imágenes de planta
        carpeta_planta_tag, carpeta_planta_ok, hay_imgs_planta = carpeta_imagenes_planta_por_tag(tag)

        # Nombre del PDF
        if tag:
            safe_tag = (
                str(tag)
                .replace("/", "-")
                .replace("\\", "-")
                .replace(":", "-")
                .replace("*", "-")
                .replace("?", "")
                .replace('"', "")
                .replace("<", "")
                .replace(">", "")
                .replace("|", "")
                .replace(" ", "_")
            )
        else:
            safe_tag = f"fila_{idx+1}"

        pdf_filename = os.path.join(carpeta_salida_pdfs, f"ficha_{safe_tag}.pdf")

        # Analytics de carpetas / imágenes
        check_carpeta_bloq_sala = os.path.isdir(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION)
        df_general.loc[idx_general, "Carpeta Bloqueo en Sala Electrica"] = check_carpeta_bloq_sala

        # Imagen izquierda (sala eléctrica)
        ruta_imagen_izq, status_img_sala = ruta_imagen_por_nombre(tag)
        df_general.loc[idx_general, "Imagen Bloqueo en Sala Electrica"] = status_img_sala

        # Carpeta/imágenes de planta (derecha) usando el ÍNDICE
        df_general.loc[idx_general, "Carpeta Bloqueo en Planta"] = carpeta_planta_ok
        df_general.loc[idx_general, "Imagen Bloqueo en Planta"] = hay_imgs_planta

        # Guardar Tipo, Clase, Descripcion, Ubicacion, TAG, Equipo en df_general
        df_general.loc[idx_general, "TAG"] = tag
        df_general.loc[idx_general, "Ubicacion"] = ubicacion_excel
        df_general.loc[idx_general, "Equipo"] = equipo
        df_general.loc[idx_general, "Descripcion"] = descripcion
        df_general.loc[idx_general, "Tipo"] = tipo
        df_general.loc[idx_general, "Clase"] = clase
        df_general.loc[idx_general, "Lugar"] = lugar

        print(f"\n{'─'*80}")
        print(f"[{idx+1}/{n_a_generar}] 🏷️  TAG: {repr(tag)}")
        print(f"{'─'*80}")
        print(f"  📍 Ubicación Excel: {ubicacion_excel}")
        print(f"  📍 Ubicación ficha: {ubicacion}")
        print(f"  📍 Ubicación planta: {ubicacion_planta}")
        print(f"  🏷️  Tipo: {tipo}, Clase: {clase}")
        print(f"  🖼️  Imagen sala: {ruta_imagen_izq if ruta_imagen_izq else 'No encontrada'}")
        print(f"  🏭 Carpeta planta: {carpeta_planta_tag if carpeta_planta_ok else 'NO ENCONTRADA'}")

        # Obtener elementos de bloqueo
        selector = get_str_or_empty(fila, col_selector)
        palanca = get_str_or_empty(fila, col_palanca)
        interruptor = get_str_or_empty(fila, col_interruptor)
        valv_neumaticas = get_str_or_empty(fila, col_valv_neu)
        valv_hidraulicas = get_str_or_empty(fila, col_valv_hid)
        boton_emergencia = get_str_or_empty(fila, col_boton_emerg)

        # Guardar en df_general
        df_general.loc[idx_general, "Selector"] = selector
        df_general.loc[idx_general, "Palanca"] = palanca
        df_general.loc[idx_general, "Valvulas Neumaticas"] = valv_neumaticas
        df_general.loc[idx_general, "Valvulas Hidraulicas"] = valv_hidraulicas
        df_general.loc[idx_general, "Interruptor"] = interruptor
        df_general.loc[idx_general, "Boton de emergencia"] = boton_emergencia

        # 🔥 CORRECCIÓN CRÍTICA: Construir elementos en el formato correcto
        elementos_electricos, elementos_planta = construir_elementos_para_ficha(
            selector,          # 1
            palanca,           # 2
            interruptor,       # 3
            valv_neumaticas,   # 4
            valv_hidraulicas,  # 5
            boton_emergencia   # 6
        )
        
        # ⚠️ VALIDACIÓN: Debe haber al menos 1 elemento eléctrico
        if len(elementos_electricos) == 0:
            print(f"  ⚠️ ADVERTENCIA: TAG '{tag}' no tiene elementos eléctricos.")
            print(f"     Selector: {repr(selector)}")
            print(f"     Palanca: {repr(palanca)}")
            print(f"     Interruptor: {repr(interruptor)}")
            print(f"  ⏭️  Se omitirá la generación de PDF para este TAG.")
            df_general.loc[idx_general, "Informe generado"] = False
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
        # 🖼️ LÓGICA DE IMÁGENES POR DEFECTO
        # ========================================
        
        # Imagen de SALA ELÉCTRICA
        if not ruta_imagen_izq:
            print(f"  🔄 Buscando imagen por defecto para SALA ELÉCTRICA...")
            ruta_imagen_izq = obtener_imagen_por_defecto(tipo, clase, es_planta=False)
        
        # Imagen de PLANTA (solo si hay elementos de planta)
        ruta_imagen_der_sup = ""
        tiene_elementos_planta = hay_elementos_planta(valv_neumaticas, valv_hidraulicas, boton_emergencia)
        
        if tiene_elementos_planta:
            if carpeta_planta_ok and hay_imgs_planta:
                # Usar la carpeta real encontrada
                ruta_imagen_der_sup = carpeta_planta_tag
                print(f"  ✅ Usando imágenes reales de planta: {carpeta_planta_tag}")
            else:
                # Buscar imagen por defecto
                print(f"  🔄 Buscando imagen por defecto para PLANTA...")
                ruta_imagen_der_sup = obtener_imagen_por_defecto(tipo, clase, es_planta=True)
        else:
            print(f"  ℹ️  Sin elementos de planta, no se requiere imagen de planta")
        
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
            "puntos_bloqueo": str(total_puntos_bloqueo)  # ✅ Solo el número
        }

        # Llamar a generar_ficha_bloqueo con manejo de errores
        if config.GENERAR_REPORTES:
            try:
                generar_ficha_bloqueo(**args)
                df_general.loc[idx_general, "Informe generado"] = True
                print(f"\n  ✅ PDF generado exitosamente")
            except Exception as e:
                print(f"\n  ❌ Error generando PDF: {e}")
                print(f"\n  🔍 Detalles del error:")
                import traceback
                traceback.print_exc()
                df_general.loc[idx_general, "Informe generado"] = False
        else:
            df_general.loc[idx_general, "Informe generado"] = False
            print(f"  ⏭️  PDF no generado (modo análisis)")

    print(f"\n{'='*80}\n")
    return df_general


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
    
    # Marcar TAGs faltantes
    df_general.loc[ 
        (df_general["TAG"].isna()) | (df_general["TAG"] == ""), 
        "Error Columna"
    ] = "FALTA TAG"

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
    ]
    
    for col in cols_bool:
        if col in df_general.columns:
            df_general[col] = df_general[col].replace("", False)
            df_general[col] = df_general[col].fillna(False)
    
    print("✅ DataFrame limpio")
    return df_general


def main():
    """Función principal del script."""
    print("\n" + "="*80)
    print("🚀 GENERADOR DE FICHAS DE BLOQUEO")
    print("="*80 + "\n")
    
    # Preguntar si se quieren generar PDFs
    respuesta = input("¿Deseas generar los PDFs de las fichas? (s/n): ").strip().lower()
    if respuesta == "s":
        config.GENERAR_REPORTES = True
        print("✅ Se generarán los PDFs de las fichas.\n")
    else:
        config.GENERAR_REPORTES = False
        print("ℹ️  NO se generarán PDFs; solo se construirá df_general.\n")

    # Construir el índice de PLANTA una sola vez
    print("📂 Construyendo índice de carpetas de planta...")
    config.PLANTA_INDEX = construir_indice_planta(config.CARPETA_IMAGENES_BLOQUEO_PLANTA)
    print(f"✅ Índice construido: {len(config.PLANTA_INDEX)} carpetas indexadas\n")

    # Leer Excels usando generador
    print("📄 Buscando archivos Excel...")
    list_excel = list(iter_excels())
    
    if not list_excel:
        print("❌ No se encontraron archivos Excel para procesar.")
        return
    
    print(f"✅ Excels encontrados: {len(list_excel)}")
    for i, e in enumerate(list_excel, 1):
        print(f"   {i}. {os.path.basename(e)}")
    print()

    # Inicializar DataFrame general
    df_general = pd.DataFrame(columns=config.COLUMNAS_DF_GENERAL)
    
    # Variable para rastrear si se encontró el Excel específico
    excel_especifico_encontrado = False
    
    # Lista para guardar todos los S.E. y CCM encontrados
    excels_encontrados = []

    # Procesar cada Excel
    for i, ruta_excel in enumerate(list_excel, 1):
        print(f"\n📊 Procesando Excel {i}/{len(list_excel)}")
        registros_antes = len(df_general)
        df_general = procesar_un_excel(ruta_excel, df_general)
        registros_despues = len(df_general)
        
        # Leer S.E. y CCM del Excel para el reporte
        try:
            df_temp = pd.read_excel(ruta_excel)
            se_temp = str(df_temp.columns[0]).strip()
            ccm_temp = str(df_temp.iloc[0, 0]).strip()
            excels_encontrados.append({
                'archivo': os.path.basename(ruta_excel),
                'se': se_temp,
                'ccm': ccm_temp
            })
        except:
            pass
        
        # Si se procesaron registros, el Excel fue procesado
        if registros_despues > registros_antes:
            excel_especifico_encontrado = True

    # Limpieza final
    df_general = limpiar_df_general(df_general)

    # Guardar DataFrame general
    print("\n💾 Guardando df_general.xlsx...")
    df_general.to_excel("df_general.xlsx", index=False)
    print("✅ df_general.xlsx generado correctamente")

    # Generar reporte de carpetas sin TAG
    print("\n📄 Generando reporte de carpetas sin TAG...")
    ruta_reporte = os.path.join(
        config.CARPETA_SALIDA_BASE,
        "reporte_carpetas_sin_tag.pdf",
    )
    
    try:
        generar_reporte_carpetas_sin_tag(ruta_reporte)
        print(f"✅ Reporte generado: {ruta_reporte}")
    except Exception as e:
        print(f"⚠️  No se pudo generar el reporte: {e}")

    # Resumen final
    print("\n" + "="*80)
    print("🎉 PROCESO COMPLETADO")
    print("="*80)
    print(f"📊 Total de registros procesados: {len(df_general)}")
    
    if config.GENERAR_REPORTES:
        pdfs_generados = df_general["Informe generado"].sum()
        print(f"📄 PDFs generados: {pdfs_generados}")
        if pdfs_generados < len(df_general):
            pdfs_fallidos = len(df_general) - pdfs_generados
            print(f"❌ PDFs fallidos: {pdfs_fallidos}")
    
    # ⚠️ ADVERTENCIA si no se encontró el Excel específico
    if not excel_especifico_encontrado and (SE_SELECCIONADA or CODIGO_CCM_SELECCIONADO):
        print("\n" + "⚠️"*40)
        print("⚠️  ADVERTENCIA: NO SE ENCONTRÓ EL EXCEL ESPECIFICADO")
        print("⚠️"*40)
        if SE_SELECCIONADA:
            print(f"   S.E. buscada: '{SE_SELECCIONADA}'")
        if CODIGO_CCM_SELECCIONADO:
            print(f"   CCM buscado: '{CODIGO_CCM_SELECCIONADO}'")
        
        print("\n   📋 EXCELS DISPONIBLES:")
        print("   " + "-"*70)
        print(f"   {'ARCHIVO':<40} {'S.E.':<20} {'CCM':<20}")
        print("   " + "-"*70)
        for excel in excels_encontrados:
            print(f"   {excel['archivo']:<40} {excel['se']:<20} {excel['ccm']:<20}")
        print("   " + "-"*70)
        
        # Mostrar S.E. únicas
        ses_unicas = sorted(set(e['se'] for e in excels_encontrados))
        print(f"\n   📍 S.E. disponibles: {', '.join(ses_unicas)}")
        
        # Mostrar CCM únicos (filtrar nan)
        ccms_unicos = sorted(set(e['ccm'] for e in excels_encontrados if e['ccm'].lower() != 'nan'))
        print(f"   📍 CCM disponibles: {', '.join(ccms_unicos)}")
        
        print("\n   💡 Revisa que el filtro coincida exactamente con los valores disponibles.")
        print("="*80)
    
    print("="*80 + "\n")


if __name__ == "__main__":
    main()