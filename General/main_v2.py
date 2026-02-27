# main.py - Generador de Fichas de Bloqueo con Control de Versiones
# ==================================================================

import os
import pandas as pd
from typing import Optional, List, Set

import config
from planta import construir_indice_planta
from excels import iter_excels
from reportes import generar_reporte_carpetas_sin_tag
from reporte_fichas import generar_reporte_fichas
import procesador
from procesador import procesar_un_excel, limpiar_df_general
from historial import (
    cargar_df_general_anterior, 
    guardar_df_general, 
    crear_carpetas,
    inicializar_df_general_vacio
)
from comparador import (
    comparar_dataframes, 
    aplicar_cambios_a_df,
    imprimir_resumen_comparacion,
    ResultadoComparacion
)
from informe_cambios import generar_informe_cambios


def mostrar_banner():
    """Muestra el banner inicial."""
    print("\n" + "="*80)
    print("🚀 GENERADOR DE FICHAS DE BLOQUEO - v2.0")
    print("   Con control de versiones y detección de cambios")
    print("="*80 + "\n")


def mostrar_menu_principal(resultado: ResultadoComparacion) -> str:
    """
    Muestra el menú principal con opciones.
    
    Args:
        resultado: Resultado de la comparación
    
    Returns:
        str: Opción seleccionada
    """
    print("\n" + "─"*60)
    print("📋 MENÚ DE OPCIONES")
    print("─"*60)
    print(f"   1. Solo analizar cambios (sin generar PDFs)")
    print(f"   2. Generar solo PDFs NUEVOS ({resultado.total_nuevos})")
    print(f"   3. Generar solo PDFs con CORRECCIONES ({resultado.total_modificados})")
    print(f"   4. Generar PDFs nuevos + corregidos ({resultado.total_pendientes})")
    print(f"   5. Regenerar TODOS los PDFs ({resultado.total_nuevos + resultado.total_modificados + resultado.total_sin_cambios})")
    print(f"   6. Generar PDFs de una S.E./CCM específica")
    print(f"   7. Generar PDFs de una S.E. completa (todos sus CCMs)")
    print(f"   8. Ver historial de versiones")
    print(f"   9. Resetear columna 'Informe generado' a False")
    print(f"   0. Salir")
    print("─"*60)
    
    opcion = input("Selecciona una opción (0-9): ").strip()
    return opcion


def seleccionar_se_ccm(excels_encontrados: List[dict]) -> tuple:
    """
    Permite seleccionar una S.E. y CCM específica.
    
    Args:
        excels_encontrados: Lista de Excels encontrados
    
    Returns:
        tuple: (se_seleccionada, ccm_seleccionado)
    """
    # Obtener S.E. únicas
    ses = sorted(set(e['se'] for e in excels_encontrados))
    
    print("\n📍 SALAS ELÉCTRICAS DISPONIBLES:")
    for i, se in enumerate(ses, 1):
        print(f"   {i}. {se}")
    
    try:
        idx_se = int(input("\nSelecciona S.E. (número): ").strip()) - 1
        se_sel = ses[idx_se]
    except (ValueError, IndexError):
        print("❌ Selección inválida")
        return None, None
    
    # Obtener CCMs de esa S.E.
    ccms = sorted(set(e['ccm'] for e in excels_encontrados if e['se'] == se_sel))
    
    print(f"\n📍 CCMs DISPONIBLES EN {se_sel}:")
    for i, ccm in enumerate(ccms, 1):
        print(f"   {i}. {ccm}")
    
    try:
        idx_ccm = int(input("\nSelecciona CCM (número): ").strip()) - 1
        ccm_sel = ccms[idx_ccm]
    except (ValueError, IndexError):
        print("❌ Selección inválida")
        return se_sel, None
    
    return se_sel, ccm_sel


def seleccionar_se(excels_encontrados: List[dict]) -> str:
    """
    Permite seleccionar solo una S.E. (para generar todos sus CCMs).
    
    Args:
        excels_encontrados: Lista de Excels encontrados
    
    Returns:
        str: S.E. seleccionada o None
    """
    # Obtener S.E. únicas con conteo de CCMs
    ses = sorted(set(e['se'] for e in excels_encontrados))
    
    print("\n📍 SALAS ELÉCTRICAS DISPONIBLES:")
    for i, se in enumerate(ses, 1):
        ccms_count = len([e for e in excels_encontrados if e['se'] == se])
        ccms_lista = sorted(set(e['ccm'] for e in excels_encontrados if e['se'] == se))
        print(f"   {i}. {se} ({ccms_count} CCMs)")
        # Mostrar los CCMs en línea pequeña
        if ccms_count <= 5:
            print(f"      └─ {', '.join(ccms_lista)}")
        else:
            print(f"      └─ {', '.join(ccms_lista[:3])}... y {ccms_count - 3} más")
    
    try:
        idx_se = int(input("\nSelecciona S.E. (número): ").strip()) - 1
        se_sel = ses[idx_se]
        
        # Mostrar resumen
        ccms = sorted(set(e['ccm'] for e in excels_encontrados if e['se'] == se_sel))
        print(f"\n✅ Seleccionada: {se_sel}")
        print(f"   Se generarán carpetas para {len(ccms)} CCMs:")
        for ccm in ccms:
            print(f"      📁 {se_sel}/{ccm}/")
        
        return se_sel
        
    except (ValueError, IndexError):
        print("❌ Selección inválida")
        return None


def procesar_excels(list_excel: List[str], 
                    filtrar_ids: Optional[Set[str]] = None,
                    se_filtro: str = None,
                    ccm_filtro: str = None) -> pd.DataFrame:
    """
    Procesa los Excels y genera df_general.
    
    Args:
        list_excel: Lista de rutas a Excels
        filtrar_ids: Si se especifica, solo procesa estos IDs
        se_filtro: Filtrar por S.E.
        ccm_filtro: Filtrar por CCM
    
    Returns:
        DataFrame general
    """
    # Construir índice de planta
    print("📂 Construyendo índice de carpetas de planta...")
    config.PLANTA_INDEX = construir_indice_planta(config.CARPETA_IMAGENES_BLOQUEO_PLANTA)
    print(f"✅ Índice construido: {len(config.PLANTA_INDEX)} carpetas indexadas\n")
    
    # Configurar filtros en el módulo procesador
    procesador.SE_SELECCIONADA = se_filtro
    procesador.CODIGO_CCM_SELECCIONADO = ccm_filtro
    procesador.FILTRAR_IDS = filtrar_ids
    
    # Inicializar DataFrame
    df_general = inicializar_df_general_vacio()
    
    # Procesar cada Excel
    for i, ruta_excel in enumerate(list_excel, 1):
        print(f"\n📊 Procesando Excel {i}/{len(list_excel)}")
        df_general = procesar_un_excel(ruta_excel, df_general)
    
    # Limpiar filtros
    procesador.SE_SELECCIONADA = None
    procesador.CODIGO_CCM_SELECCIONADO = None
    procesador.FILTRAR_IDS = None
    
    return df_general


def obtener_lista_excels():
    """
    Obtiene la lista de Excels y sus metadatos.
    
    Returns:
        tuple: (list_excel, excels_encontrados)
    """
    print("📄 Buscando archivos Excel...")
    list_excel = list(iter_excels())
    
    if not list_excel:
        print("❌ No se encontraron archivos Excel para procesar.")
        return [], []
    
    print(f"✅ Excels encontrados: {len(list_excel)}")
    
    excels_encontrados = []
    for ruta in list_excel:
        try:
            df_temp = pd.read_excel(ruta)
            se_temp = str(df_temp.columns[0]).strip()
            ccm_temp = str(df_temp.iloc[0, 0]).strip()
            excels_encontrados.append({
                'archivo': os.path.basename(ruta),
                'ruta': ruta,
                'se': se_temp,
                'ccm': ccm_temp
            })
        except:
            pass
    
    return list_excel, excels_encontrados


def resetear_informe_generado():
    """Resetea la columna 'Informe generado' a False en df_general.xlsx"""
    ruta_df = config.RUTA_DF_GENERAL
    
    if not os.path.exists(ruta_df):
        print(f"❌ No existe el archivo {ruta_df}")
        return False
    
    try:
        df = pd.read_excel(ruta_df)
        
        if "Informe generado" not in df.columns:
            print("❌ La columna 'Informe generado' no existe en el archivo")
            return False
        
        # Debug: mostrar valores actuales
        print(f"   Valores actuales: {df['Informe generado'].unique()}")
        print(f"   Tipo de datos: {df['Informe generado'].dtype}")
        
        # Contar cuántos estaban en True (convertir a bool primero)
        def es_true(val):
            if pd.isna(val):
                return False
            if isinstance(val, bool):
                return val
            if isinstance(val, (int, float)):
                return val == 1
            return str(val).strip().lower() in ['true', '1', 'si', 'sí', 'yes']
        
        total_true = df["Informe generado"].apply(es_true).sum()
        
        # Resetear a False (como booleano)
        df["Informe generado"] = False
        
        # Guardar
        df.to_excel(ruta_df, index=False)
        
        print(f"✅ Columna 'Informe generado' reseteada")
        print(f"   - Registros modificados: {total_true}")
        print(f"   - Total de registros: {len(df)}")
        return True
        
    except Exception as e:
        print(f"❌ Error al resetear: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Función principal del script."""
    mostrar_banner()
    crear_carpetas()
    
    # Cargar df_general anterior
    df_anterior = cargar_df_general_anterior()
    
    # Obtener lista de Excels
    list_excel, excels_encontrados = obtener_lista_excels()
    
    if not list_excel:
        return
    
    # Mostrar Excels encontrados
    for i, e in enumerate(excels_encontrados[:10], 1):
        print(f"   {i}. {e['archivo']}")
    if len(excels_encontrados) > 10:
        print(f"   ... y {len(excels_encontrados) - 10} más")
    
    # Procesar todos los Excels para obtener estado actual
    print("\n📊 Analizando estado actual de los Excels...")
    config.GENERAR_REPORTES = False  # Solo análisis primero
    df_actual = procesar_excels(list_excel)
    
    # Comparar con anterior
    print("\n🔄 Comparando con versión anterior...")
    resultado = comparar_dataframes(df_anterior, df_actual)
    
    # Mostrar resumen
    imprimir_resumen_comparacion(resultado)
    
    # Generar informe de cambios automáticamente si hay cambios
    if resultado.total_pendientes > 0 or resultado.total_eliminados > 0:
        generar_informe_cambios(resultado)
    
    # Menú principal
    while True:
        opcion = mostrar_menu_principal(resultado)
        
        if opcion == "0":
            print("\n👋 ¡Hasta luego!")
            break
        
        elif opcion == "1":
            # Solo analizar - ya se hizo
            print("\n✅ Análisis completado. Revisa el informe generado.")
        
        elif opcion == "2":
            # Solo nuevos
            if resultado.total_nuevos == 0:
                print("\n⚠️  No hay registros nuevos para procesar.")
                continue
            
            print(f"\n🔄 Generando {resultado.total_nuevos} PDFs nuevos...")
            config.GENERAR_REPORTES = True
            
            # Obtener IDs de nuevos
            ids_nuevos = set(r.get("_id_registro") for r in resultado.nuevos)
            
            # Reprocesar solo los nuevos
            df_general = procesar_excels(list_excel, filtrar_ids=ids_nuevos)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ PDFs nuevos generados")
        
        elif opcion == "3":
            # Solo correcciones
            if resultado.total_modificados == 0:
                print("\n⚠️  No hay correcciones pendientes.")
                continue
            
            print(f"\n🔄 Generando {resultado.total_modificados} PDFs con correcciones...")
            config.GENERAR_REPORTES = True
            
            # Obtener IDs de modificados
            ids_modificados = set(r.get("_id_registro") for r in resultado.modificados)
            
            df_general = procesar_excels(list_excel, filtrar_ids=ids_modificados)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ PDFs corregidos generados")
        
        elif opcion == "4":
            # Nuevos + correcciones
            if resultado.total_pendientes == 0:
                print("\n⚠️  No hay registros pendientes.")
                continue
            
            print(f"\n🔄 Generando {resultado.total_pendientes} PDFs (nuevos + correcciones)...")
            config.GENERAR_REPORTES = True
            
            ids_pendientes = set()
            ids_pendientes.update(r.get("_id_registro") for r in resultado.nuevos)
            ids_pendientes.update(r.get("_id_registro") for r in resultado.modificados)
            
            df_general = procesar_excels(list_excel, filtrar_ids=ids_pendientes)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ PDFs generados")
        
        elif opcion == "5":
            # Todos
            confirmar = input("\n⚠️  ¿Regenerar TODOS los PDFs? Esto puede tomar tiempo (s/n): ").strip().lower()
            if confirmar != "s":
                continue
            
            print(f"\n🔄 Regenerando TODOS los PDFs...")
            config.GENERAR_REPORTES = True
            
            df_general = procesar_excels(list_excel)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ Todos los PDFs regenerados")
        
        elif opcion == "6":
            # S.E./CCM específica
            se_sel, ccm_sel = seleccionar_se_ccm(excels_encontrados)
            
            if not se_sel:
                continue
            
            print(f"\n🔄 Procesando {se_sel} - {ccm_sel if ccm_sel else 'TODOS'}...")
            config.GENERAR_REPORTES = True
            
            df_general = procesar_excels(list_excel, se_filtro=se_sel, ccm_filtro=ccm_sel)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ PDFs generados para {se_sel} - {ccm_sel if ccm_sel else 'TODOS'}")
            
            # Generar reporte consolidado solo si NO hay CCM específico
            # (El reporte individual del CCM ya se genera en procesador.py)
            if not ccm_sel:
                print(f"\n📊 Generando reporte consolidado...")
                generar_reporte_fichas(df_general, se_filtro=se_sel, ccm_filtro=None)
        
        elif opcion == "7":
            # S.E. completa (todos sus CCMs)
            se_sel = seleccionar_se(excels_encontrados)
            
            if not se_sel:
                continue
            
            confirmar = input(f"\n¿Generar PDFs para toda la S.E. '{se_sel}'? (s/n): ").strip().lower()
            if confirmar != "s":
                continue
            
            print(f"\n🔄 Procesando {se_sel} (todos los CCMs)...")
            config.GENERAR_REPORTES = True
            
            # Procesar solo la S.E. seleccionada (sin filtro de CCM)
            df_general = procesar_excels(list_excel, se_filtro=se_sel, ccm_filtro=None)
            df_general = aplicar_cambios_a_df(df_general, resultado, df_anterior)
            df_general = limpiar_df_general(df_general)
            guardar_df_general(df_general)
            
            print(f"\n✅ PDFs generados para toda la S.E. '{se_sel}'")
            
            # DEBUG: Ver estado del df_general antes del reporte consolidado
            print(f"\n🔍 DEBUG antes de reporte consolidado:")
            print(f"   Total registros: {len(df_general)}")
            if "Informe generado" in df_general.columns:
                print(f"   Informe generado valores únicos: {df_general['Informe generado'].unique()}")
                print(f"   Informe generado True: {(df_general['Informe generado'] == True).sum()}")
                print(f"   Informe generado False: {(df_general['Informe generado'] == False).sum()}")
                # Ver los que son False
                df_false = df_general[df_general['Informe generado'] == False]
                if not df_false.empty:
                    print(f"   No generados TAGs: {df_false['TAG'].tolist()}")
                    print(f"   No generados Errores: {df_false['Error Columna'].tolist()}")
            
            # Generar reporte consolidado de toda la S.E.
            # (Los reportes individuales de cada CCM ya se generaron en procesador.py)
            print(f"\n📊 Generando reporte consolidado de la S.E....")
            generar_reporte_fichas(df_general, se_filtro=se_sel, ccm_filtro=None)
        
        elif opcion == "8":
            # Ver historial
            from historial import listar_historial
            archivos = listar_historial()
            
            if not archivos:
                print("\n📂 No hay archivos en el historial")
                continue
            
            print("\n📂 HISTORIAL DE VERSIONES:")
            for i, arch in enumerate(archivos[:10]):
                nombre = os.path.basename(arch)
                fecha_mod = os.path.getmtime(arch)
                fecha_str = pd.Timestamp.fromtimestamp(fecha_mod).strftime("%Y-%m-%d %H:%M")
                print(f"   {i+1}. {nombre} ({fecha_str})")
        
        elif opcion == "9":
            # Resetear Informe generado
            confirmar = input("\n⚠️  ¿Resetear columna 'Informe generado' a False? (s/n): ").strip().lower()
            if confirmar != "s":
                continue
            
            print("\n🔄 Reseteando columna 'Informe generado'...")
            resetear_informe_generado()
        
        else:
            print("\n❌ Opción no válida")
    
    # Generar reporte de carpetas sin TAG
    print("\n📄 Generando reporte de carpetas sin TAG...")
    ruta_reporte = os.path.join(config.CARPETA_SALIDA_BASE, "reporte_carpetas_sin_tag.pdf")
    
    try:
        generar_reporte_carpetas_sin_tag(ruta_reporte)
        print(f"✅ Reporte generado: {ruta_reporte}")
    except Exception as e:
        print(f"⚠️  No se pudo generar el reporte: {e}")
    
    print("\n" + "="*80)
    print("🎉 PROCESO FINALIZADO")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
