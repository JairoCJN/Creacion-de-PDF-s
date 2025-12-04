# ficha_config.py
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

test = False

# Rutas de fuentes
RUTA_FUENTE_REGULAR = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\Fuentes\Carlito-Regular.ttf"
RUTA_FUENTE_BOLD    = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\Fuentes\Carlito-Bold.ttf"

if test is True:
    RUTA_FUENTE_REGULAR = r"Fuentes\Carlito-Regular.ttf"
    RUTA_FUENTE_BOLD    = r"Fuentes\Carlito-Bold.ttf"
    print("TEST FICHA BLOQUEO")

# Margen interno de imágenes
IMG_MARGIN = 4 * mm


def registrar_fuentes():
    """Registra las fuentes Carlito en reportlab."""
    pdfmetrics.registerFont(TTFont("Carlito", RUTA_FUENTE_REGULAR))
    pdfmetrics.registerFont(TTFont("Carlito-Bold", RUTA_FUENTE_BOLD))
    pdfmetrics.registerFontFamily(
        "Carlito",
        normal="Carlito",
        bold="Carlito-Bold",
        italic="Carlito",
        boldItalic="Carlito-Bold",
    )
