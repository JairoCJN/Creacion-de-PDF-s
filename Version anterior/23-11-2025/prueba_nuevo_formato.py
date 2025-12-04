from General.ficha_bloqueo_nuevo_formato import generar_ficha_bloqueo

# Rutas de imágenes (AHORA SOLO AQUÍ)
RUTA_IMAGEN_IZQ     = r"D:\REPSOL_NUEVO\IMAGENES_BLOQUEO_ELECTRICO\AUXILIAR-1-45CCM04.1-BLOQUEO_ELECTRICO\42-PM-40.jpg"
RUTA_IMAGEN_DER_SUP= r"D:\REPSOL_NUEVO\IMAGENES_EN_PLANTA\53K-215A-KM-005"  # carpeta con N imágenes

if __name__ == "__main__":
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
        ruta_imagen_der_sup=RUTA_IMAGEN_DER_SUP,  # carpeta con N imágenes
        selector=2,
        palanca=1,
        valv_neumaticas=0,
        valv_hidraulicas=0,
    )