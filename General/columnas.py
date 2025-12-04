import pandas as pd
from typing import List, Optional
import unicodedata
import re

def normalizar_nombre_columna(nombre: str) -> str:
    """
    Normaliza el nombre de una columna para comparaciones:
    - Minúsculas
    - Elimina espacios extremos
    - Elimina tildes (áéíóú -> aeiou)
    - Elimina caracteres especiales y no alfanuméricos.
    """
    if nombre is None:
        return ""
    
    # Convertir a string, limpiar espacios y convertir a minúsculas
    s = str(nombre).strip().lower()

    # Normalizar acentos (tildes)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    
    # Eliminar caracteres no alfanuméricos (excepto los guiones bajos)
    s = re.sub(r'[^a-z0-9_]', '', s)
    
    return s


def buscar_columna_flexible(
    df: pd.DataFrame,
    nombres_logicos: List[str],
    nombre_archivo: Optional[str] = None,
    obligatorio: bool = True
) -> Optional[str]:
    """
    Busca en df.columns una columna cuyo nombre, una vez normalizado,
    coincida con alguno de los nombres lógicos indicados.
    Devuelve el nombre REAL de la columna o None si no la encuentra
    (si obligatorio=False).
    """
    # Crear un diccionario con los nombres normalizados como claves
    mapa_columnas = {normalizar_nombre_columna(col): col for col in df.columns}

    # Intentar encontrar la columna correspondiente con el nombre lógico
    for nombre_logico in nombres_logicos:
        clave = normalizar_nombre_columna(nombre_logico)
        if clave in mapa_columnas:
            return mapa_columnas[clave]

    # Si la columna no se encuentra y es obligatoria, levantar excepción
    if obligatorio:
        columnas = list(df.columns)
        msg = (
            f"No se encontró una columna equivalente a {nombres_logicos} "
            f"en el archivo:\n  {nombre_archivo}\n"
            f"Columnas detectadas: {columnas}\n"
            "Asegúrate de que el archivo tenga las columnas adecuadas."
        )
        raise ValueError(msg)

    # Si no es obligatorio, devolver None
    return None
