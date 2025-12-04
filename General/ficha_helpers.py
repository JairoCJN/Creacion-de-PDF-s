# ficha_helpers.py
from io import BytesIO
from PIL import Image, ImageOps


def _to_int_safe(x):
    """Convierte a int de forma robusta; si falla, devuelve 0."""
    try:
        return int(str(x).strip())
    except (ValueError, TypeError):
        return 0


def cargar_imagen_corrigida_en_buffer(ruta):
    """
    Carga una imagen, corrige rotación EXIF y la devuelve en un buffer PNG.
    Retorna (buffer, ancho_px, alto_px).
    """
    im = Image.open(ruta)
    im = ImageOps.exif_transpose(im)  # corrige rotación
    w, h = im.size
    bio = BytesIO()
    im.save(bio, format="PNG")
    bio.seek(0)
    return bio, w, h


def versiones(n, letra="V", inicio=1):
    """
    Genera una cadena tipo: V1, V2 y V3
    según número de versiones, letra y número de inicio.
    """
    if n <= 0:
        return ""
    v = [f"{letra}{i}" for i in range(inicio, inicio + n)]
    return " y ".join([", ".join(v[:-1]), v[-1]]) if n > 1 else v[0]
