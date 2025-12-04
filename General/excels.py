# excels.py
import os
from typing import Iterator
import config


def iter_excels() -> Iterator[str]:
    """
    Generador que recorre config.CARPETA_TABLAS con os.walk y
    va devolviendo cada ruta de Excel (*.xlsx / *.xls)
    dentro de carpetas cuyo nombre termina en _EXCEL.
    
    """
    base_tablas = config.CARPETA_TABLAS
    for root, dirs, files in os.walk(base_tablas):
        carpeta = os.path.basename(root)
        if not carpeta.upper().endswith("_EXCEL"):
            continue
        for archivo in files:
            if archivo.lower().endswith((".xlsx", ".xls")):
                yield os.path.join(root, archivo)
