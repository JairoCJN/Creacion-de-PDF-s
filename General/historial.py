# historial.py - Manejo de versiones de df_general
# ==================================================

import os
import pandas as pd
from datetime import datetime
from typing import Optional, Tuple

import config


def obtener_timestamp() -> str:
    """
    Genera un timestamp para nombres de archivo.
    
    Returns:
        str: Timestamp en formato YYYY-MM-DD_HH-MM
    """
    return datetime.now().strftime("%Y-%m-%d_%H-%M")


def crear_carpetas():
    """
    Crea las carpetas necesarias si no existen.
    """
    os.makedirs(config.CARPETA_HISTORIAL, exist_ok=True)
    os.makedirs(config.CARPETA_INFORMES, exist_ok=True)
    os.makedirs(config.CARPETA_SALIDA_BASE, exist_ok=True)
    os.makedirs(config.CARPETA_DF_GENERAL, exist_ok=True)


def cargar_df_general_anterior() -> Optional[pd.DataFrame]:
    """
    Carga el df_general más reciente.
    
    Returns:
        DataFrame o None si no existe
    """
    if os.path.exists(config.RUTA_DF_GENERAL):
        try:
            df = pd.read_excel(config.RUTA_DF_GENERAL)
            print(f"📂 Cargado df_general anterior: {len(df)} registros")
            return df
        except Exception as e:
            print(f"⚠️  Error al cargar df_general anterior: {e}")
            return None
    else:
        print("📂 No existe df_general anterior (primera ejecución)")
        return None


def guardar_df_general(df: pd.DataFrame, crear_backup: bool = True) -> str:
    """
    Guarda el df_general actual y opcionalmente crea backup en historial.
    
    Args:
        df: DataFrame a guardar
        crear_backup: Si True, crea copia en carpeta historial
    
    Returns:
        str: Ruta del archivo guardado
    """
    crear_carpetas()
    
    # Guardar versión principal
    df.to_excel(config.RUTA_DF_GENERAL, index=False)
    print(f"💾 Guardado df_general: {config.RUTA_DF_GENERAL}")
    
    # Crear backup con timestamp
    if crear_backup:
        timestamp = obtener_timestamp()
        nombre_backup = f"df_general_{timestamp}.xlsx"
        ruta_backup = os.path.join(config.CARPETA_HISTORIAL, nombre_backup)
        df.to_excel(ruta_backup, index=False)
        print(f"💾 Backup creado: {ruta_backup}")
    
    return config.RUTA_DF_GENERAL


def listar_historial() -> list:
    """
    Lista todos los archivos de historial ordenados por fecha.
    
    Returns:
        list: Lista de rutas a archivos de historial (más reciente primero)
    """
    crear_carpetas()
    
    archivos = []
    for archivo in os.listdir(config.CARPETA_HISTORIAL):
        if archivo.startswith("df_general_") and archivo.endswith(".xlsx"):
            ruta = os.path.join(config.CARPETA_HISTORIAL, archivo)
            archivos.append(ruta)
    
    # Ordenar por fecha de modificación (más reciente primero)
    archivos.sort(key=os.path.getmtime, reverse=True)
    return archivos


def cargar_historial(indice: int = 0) -> Optional[pd.DataFrame]:
    """
    Carga un archivo específico del historial.
    
    Args:
        indice: 0 = más reciente, 1 = anterior, etc.
    
    Returns:
        DataFrame o None
    """
    archivos = listar_historial()
    
    if not archivos:
        print("📂 No hay archivos en el historial")
        return None
    
    if indice >= len(archivos):
        print(f"⚠️  Índice {indice} fuera de rango. Solo hay {len(archivos)} archivos.")
        return None
    
    ruta = archivos[indice]
    try:
        df = pd.read_excel(ruta)
        print(f"📂 Cargado historial [{indice}]: {os.path.basename(ruta)} ({len(df)} registros)")
        return df
    except Exception as e:
        print(f"⚠️  Error al cargar historial: {e}")
        return None


def obtener_excels_registrados(df: pd.DataFrame) -> set:
    """
    Obtiene el conjunto de Excels (S.E. + CCM) registrados en df_general.
    
    Args:
        df: DataFrame general
    
    Returns:
        set: Conjunto de tuplas (se_principal, codigo_ccm)
    """
    if df is None or df.empty:
        return set()
    
    excels = set()
    for _, row in df.iterrows():
        se = str(row.get("se_principal", "")).strip()
        ccm = str(row.get("codigo_ccm", "")).strip()
        if se and ccm and se.lower() != "nan" and ccm.lower() != "nan":
            excels.add((se, ccm))
    
    return excels


def inicializar_df_general_vacio() -> pd.DataFrame:
    """
    Crea un DataFrame general vacío con todas las columnas.
    
    Returns:
        DataFrame vacío con columnas correctas
    """
    return pd.DataFrame(columns=config.COLUMNAS_DF_GENERAL)
