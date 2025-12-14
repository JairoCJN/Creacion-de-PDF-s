# imagenes.py
import os
import re
from typing import Tuple
import config

# Para rastrear carpetas usadas (compatibilidad con reportes.py)
CARPETAS_SALA_USADAS = set()


def sanitizar_nombre_archivo(nombre: str) -> str:
    """
    Reemplaza caracteres no válidos en nombres de archivo por '_'.
    """
    if nombre is None:
        return ""
    nombre = str(nombre)
    return re.sub(r'[\\/:*?"<>|]', "_", nombre)


def ruta_imagen_por_nombre(imagen: str) -> Tuple[str, bool]:
    """
    Construye la ruta de la imagen a partir del TAG (o nombre) y
    la carpeta config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION.
    
    Devuelve:
        Tuple[str, bool]: (ruta_encontrada, status_bool)
            - Si encuentra: (ruta_imagen, True)
            - Si NO encuentra: ("", False) - la lógica de imagen por defecto 
              se maneja en main.py según Tipo y Clase
    """
    if not isinstance(imagen, str):
        imagen = str(imagen)

    nombre_raw = imagen.strip()
    nombre_sanit = sanitizar_nombre_archivo(nombre_raw)

    extensiones = [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"]

    # Debug solo si hay configuración de debug activa (opcional)
    # print(f"  [DEBUG] Buscando imagen para TAG: {repr(nombre_raw)}")
    # print(f"  [DEBUG] Nombre sanitizado: {repr(nombre_sanit)}")
    # print(f"  [DEBUG] Carpeta imágenes ubicación: {config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION}")

    candidatos = []
    if nombre_raw:
        candidatos.append(nombre_raw)
    if nombre_sanit and nombre_sanit not in candidatos:
        candidatos.append(nombre_sanit)

    for base in candidatos:
        for ext in extensiones:
            nombre_archivo = base + ext
            ruta = os.path.join(config.CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION, nombre_archivo)
            # print(f"  [DEBUG] Probando ruta: {ruta}")
            if os.path.exists(ruta):
                # print(f"  [OK] Imagen encontrada: {ruta}")
                return ruta, True

    # No encontró imagen - retornar vacío
    # La lógica de imagen por defecto según Tipo/Clase se maneja en main.py
    # print(f"  [AVISO] No se encontró imagen para '{imagen}'.")
    return "", False
