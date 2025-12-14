# utils.py - Funciones auxiliares
# ================================

import pandas as pd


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


def es_valor_valido(valor) -> bool:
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


def safe_tag_filename(tag: str, idx: int = 0) -> str:
    """
    Convierte un TAG a un nombre de archivo seguro.
    
    Args:
        tag: TAG original
        idx: Índice de fila (usado si el TAG está vacío)
    
    Returns:
        str: Nombre seguro para usar en nombre de archivo
    """
    if tag:
        return (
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
        return f"fila_{idx+1}"
