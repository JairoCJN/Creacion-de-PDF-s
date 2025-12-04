# generar_fichas.py

from ficha_bloqueo import generar_ficha_bloqueo

# Rutas de imágenes (AHORA SOLO AQUÍ)
RUTA_IMAGEN_IZQ     = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"





if __name__ == "__main__":
    # Ejemplo 1: ficha con 3 imágenes (1 izquierda + 2 apiladas a la derecha)
    generar_ficha_bloqueo(
        pdf_filename="ficha_3_imagenes.pdf",
        area="TURBINA 46PT-40A",
        elaboracion="18/10/2025",
        equipo="RESISTENCIA DE CALENTAMIENTO DE<br/>ACEITE",
        ubicacion="SE PRINCIPAL - 47SE001<br/>47CCM01.5 - B1",
        actualizacion="18/10/2025",
        identificacion="46PT-40A-EH-001",
        empresa="RELAPASAA (REPSOL)",
        ruta_imagen_izq=RUTA_IMAGEN_IZQ,
        ruta_imagen_der_sup=RUTA_IMAGEN_DER_SUP,
        ruta_imagen_der_inf=RUTA_IMAGEN_DER_INF,
        num_imagenes=3,
    )

    # Ejemplo 2: ficha con 2 imágenes (1 izquierda + 1 derecha)
    generar_ficha_bloqueo(
        pdf_filename="ficha_2_imagenes.pdf",
        area="OTRA ÁREA",
        elaboracion="01/11/2025",
        equipo="OTRO EQUIPO",
        ubicacion="OTRA UBICACIÓN",
        actualizacion="02/11/2025",
        identificacion="TAG-002",
        empresa="OTRA EMPRESA",
        ruta_imagen_izq=RUTA_IMAGEN_IZQ,
        ruta_imagen_der_sup=RUTA_IMAGEN_DER_SUP,
        ruta_imagen_der_inf=RUTA_IMAGEN_DER_INF,  # no se usa si num_imagenes=2, pero igual se pasa
        num_imagenes=2,
    )
