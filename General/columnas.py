# columnas.py - Búsqueda flexible de columnas en Excel
# =====================================================

import pandas as pd
from typing import List, Optional


def buscar_columna_flexible(df: pd.DataFrame, 
                            posibles_nombres: List[str], 
                            nombre_archivo: str = "",
                            obligatorio: bool = False) -> Optional[str]:
    """
    Busca una columna en el DataFrame usando una lista de posibles nombres.
    
    Args:
        df: DataFrame donde buscar
        posibles_nombres: Lista de nombres posibles (ej: ['TAG', 'Tag', 'tag'])
        nombre_archivo: Nombre del archivo para mensajes de error
        obligatorio: Si True, lanza excepción si no se encuentra
    
    Returns:
        Nombre de la columna encontrada o None
    
    Raises:
        ValueError: Si obligatorio=True y no se encuentra la columna
    """
    columnas_df = list(df.columns)
    
    # Búsqueda exacta primero
    for nombre in posibles_nombres:
        if nombre in columnas_df:
            return nombre
    
    # Búsqueda insensible a mayúsculas/minúsculas
    columnas_lower = {str(c).lower(): c for c in columnas_df}
    for nombre in posibles_nombres:
        if nombre.lower() in columnas_lower:
            return columnas_lower[nombre.lower()]
    
    # Búsqueda sin tildes
    def sin_tildes(texto: str) -> str:
        """Elimina tildes de un texto."""
        reemplazos = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
            'ñ': 'n', 'Ñ': 'N'
        }
        for orig, reemplazo in reemplazos.items():
            texto = texto.replace(orig, reemplazo)
        return texto
    
    columnas_sin_tildes = {sin_tildes(str(c)).lower(): c for c in columnas_df}
    for nombre in posibles_nombres:
        nombre_normalizado = sin_tildes(nombre).lower()
        if nombre_normalizado in columnas_sin_tildes:
            return columnas_sin_tildes[nombre_normalizado]
    
    # No encontrado
    if obligatorio:
        raise ValueError(
            f"Columna obligatoria no encontrada en '{nombre_archivo}'. "
            f"Buscando: {posibles_nombres}. "
            f"Columnas disponibles: {columnas_df}"
        )
    
    return None


def normalizar_nombre_columna(nombre: str) -> str:
    """
    Normaliza el nombre de una columna para comparaciones.
    
    Args:
        nombre: Nombre de columna original
    
    Returns:
        Nombre normalizado (minúsculas, sin tildes, sin espacios extra)
    """
    if not nombre:
        return ""
    
    # Convertir a minúsculas
    resultado = str(nombre).lower().strip()
    
    # Eliminar tildes
    reemplazos = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'ñ': 'n'
    }
    for orig, reemplazo in reemplazos.items():
        resultado = resultado.replace(orig, reemplazo)
    
    # Normalizar espacios
    resultado = ' '.join(resultado.split())
    
    return resultado
