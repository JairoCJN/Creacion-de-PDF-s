
from ficha_bloqueo import generar_ficha_bloqueo

# Rutas de imágenes (AHORA SOLO AQUÍ)
RUTA_IMAGEN_IZQ     = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

if __name__ == "__main__":
    # Ejemplo 1: ficha con 3 imágenes (1 izquierda + 2 apiladas a la derecha)
    generar_ficha_bloqueo(
        pdf_filename="ficha_bloqueo_3_imagenes.pdf",
        area="Planta de Condensados",
        elaboracion="01/10/2025",
        equipo="Bomba de Condensados B-101",
        ubicacion="Nave de Bombas",
        actualizacion="01/11/2025",
        identificacion="TAG-1234",
        empresa="REPSOL",
        ruta_imagen_izq=RUTA_IMAGEN_IZQ,
        ruta_imagen_der_sup=RUTA_IMAGEN_DER_SUP,
        ruta_imagen_der_inf=RUTA_IMAGEN_DER_INF,
        num_imagenes=2,
        selector=2,
        palanca=1,
        valv_neumaticas=0,
        valv_hidraulicas=0,
        lugar="Planta / Motor de Condensados",
    )
