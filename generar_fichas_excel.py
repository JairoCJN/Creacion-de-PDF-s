# generar_fichas.py

import pandas as pd
from ficha_bloqueo import generar_ficha_bloqueo

# ==========================
# CONFIGURACIÓN
# ==========================

# Rutas de imágenes
RUTA_IMAGEN_IZQ     = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo1.jpg"
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo2.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo3.jpg"

# Ruta del Excel con los datos
RUTA_EXCEL = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\datos_fichas.xlsx"

# Número de imágenes que tendrá cada ficha:
# 2 → 1 imagen a la izquierda + 1 a la derecha
# 3 → 1 imagen a la izquierda + 2 imágenes apiladas a la derecha
NUM_IMAGENES = 2   # cambia a 2 si quieres solo dos imágenes

# Número de filas del Excel a procesar (número de fichas a generar).
# - Si es None o <= 0 → se generan todas las filas del Excel
# - Si es mayor que el total de filas → también se generan todas
NUM_FICHAS_A_GENERAR = None   # pon aquí cuántas quieres generar, o None para todas


if __name__ == "__main__":
    # Leemos el Excel
    df = pd.read_excel(RUTA_EXCEL)

    total_filas = len(df)
    print(f"El Excel tiene {total_filas} filas.")

    # Calculamos cuántas fichas generar según la variable de arriba
    if NUM_FICHAS_A_GENERAR is None or NUM_FICHAS_A_GENERAR <= 0:
        n_a_generar = total_filas
    else:
        n_a_generar = min(NUM_FICHAS_A_GENERAR, total_filas)

    print(f"Se generarán {n_a_generar} fichas.\n")

    # Recorremos SOLO las primeras n_a_generar filas
    for idx in range(n_a_generar):
        fila = df.iloc[idx]

        pdf_filename = str(fila["pdf_filename"])

        area           = str(fila["area"])
        elaboracion    = str(fila["elaboracion"])
        equipo         = str(fila["equipo"])
        ubicacion      = str(fila["ubicacion"])
        actualizacion  = str(fila["actualizacion"])
        identificacion = str(fila["identificacion"])
        empresa        = str(fila["empresa"])

        print(f"[{idx+1}/{n_a_generar}] Generando PDF: {pdf_filename} ...")

        generar_ficha_bloqueo(
            pdf_filename=pdf_filename,
            area=area,
            elaboracion=elaboracion,
            equipo=equipo,
            ubicacion=ubicacion,
            actualizacion=actualizacion,
            identificacion=identificacion,
            empresa=empresa,
            ruta_imagen_izq=RUTA_IMAGEN_IZQ,
            ruta_imagen_der_sup=RUTA_IMAGEN_DER_SUP,
            ruta_imagen_der_inf=RUTA_IMAGEN_DER_INF,
            num_imagenes=NUM_IMAGENES,
        )

    print("\nProceso terminado.")
