# generar_fichas_presentable.py

import os
import pandas as pd
from ficha_bloqueo import generar_ficha_bloqueo

# ==========================
# CONFIGURACIÓN
# ==========================

# Carpeta donde están las imágenes por ubicación
# Dentro deberías tener archivos tipo:
#   A-2.jpg
#   A-7-10.jpg
#   etc.
CARPETA_IMAGENES_UBICACION = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes_ubicacion"

# (Opcional) Imagen genérica si NO se encuentra la de la ubicación
RUTA_IMAGEN_DEFECTO_IZQ = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo1.jpg"

# Imágenes fijas de la derecha
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo2.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\bloqueo3.jpg"

# Ruta del Excel con los datos (tu archivo real)
RUTA_EXCEL = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\S.E. PRINCIPAL-47CCM01.1-480V.xlsx"

# Número de imágenes que tendrá cada ficha:
# 2 → 1 imagen a la izquierda + 1 a la derecha
# 3 → 1 imagen a la izquierda + 2 imágenes apiladas a la derecha
NUM_IMAGENES = 2   # cambia a 3 si quieres tres imágenes

# Número de filas del Excel a procesar (número de fichas a generar).
# - Si es None o <= 0 → se generan todas las filas del Excel
# - Si es mayor que el total de filas → también se generan todas
NUM_FICHAS_A_GENERAR = None   # pon aquí cuántas quieres generar, o None para todas

# Base fija para la ubicación
UBICACION_BASE        = "S.E. PRINCIPAL 47CCM01.1 480V"
EMPRESA_DEFECTO       = "REPSOL"
ELABORACION_DEFECTO   = "01/11/2025"   # o por ejemplo "01/11/2025"
ACTUALIZACION_DEFECTO = "01/11/2025"   # o por ejemplo "01/11/2025"


def ruta_imagen_por_ubicacion(ubicacion: str) -> str:
    """
    Construye la ruta de la imagen a partir de la Ubicación.
    Ejemplo: ubicacion = "A-2"
    → C:\...\imagenes ubicación\A-2.jpg

    Si no existe el archivo en ninguna extensión probada,
    devuelve una ruta genérica.
    """
    if not isinstance(ubicacion, str):
        ubicacion = str(ubicacion)

    nombre = ubicacion.strip()

    # Extensiones que vamos a probar
    extensiones = [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"]

    print(f"  [DEBUG] Buscando imagen para ubicación: '{nombre}'")
    print(f"  [DEBUG] Carpeta imágenes ubicación: {CARPETA_IMAGENES_UBICACION}")

    for ext in extensiones:
        nombre_archivo = nombre + ext
        ruta = os.path.join(CARPETA_IMAGENES_UBICACION, nombre_archivo)
        print(f"  [DEBUG] Probando ruta: {ruta}")
        if os.path.exists(ruta):
            print(f"  [OK] Imagen encontrada: {ruta}")
            return ruta

    # Si no encontró ninguna, avisamos y devolvemos la imagen por defecto
    print(f"  [AVISO] No se encontró imagen para ubicación '{ubicacion}' "
          f"en ninguna de estas extensiones {extensiones}.")
    print(f"  [AVISO] Usando imagen por defecto: {RUTA_IMAGEN_DEFECTO_IZQ}")
    return RUTA_IMAGEN_DEFECTO_IZQ


if __name__ == "__main__":
    # Leemos el Excel
    df = pd.read_excel(RUTA_EXCEL)

    # Normalizamos nombres de columnas (quitamos espacios al inicio y final)
    df.columns = [c.strip() for c in df.columns]

    # Intentamos detectar la columna de ubicación (con o sin tilde)
    if "Ubicación" in df.columns:
        COL_UBICACION = "Ubicación"
    elif "Ubicacion" in df.columns:
        COL_UBICACION = "Ubicacion"
    else:
        raise ValueError("No se encontró la columna 'Ubicación' ni 'Ubicacion' en el Excel.")

    # Comprobamos que existan las columnas mínimas
    for col in ["TAG", COL_UBICACION, "Equipo"]:
        if col not in df.columns:
            raise ValueError(f"Falta la columna '{col}' en el Excel.")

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

        # ==========================
        # Mapeo de columnas del Excel
        # ==========================

        # 1) Identificación = TAG
        tag = "" if pd.isna(fila["TAG"]) else str(fila["TAG"])
        identificacion = tag

        # 2) Ubicación original (tal cual Excel, ej: "A-2")
        ubicacion_excel = "" if pd.isna(fila[COL_UBICACION]) else str(fila[COL_UBICACION]).strip()

        # 3) Equipo
        equipo = "" if pd.isna(fila["Equipo"]) else str(fila["Equipo"])

        # 4) Campos adicionales
        #    👉 Area vacío, como pediste
        area          = ""
        elaboracion   = ELABORACION_DEFECTO
        actualizacion = ACTUALIZACION_DEFECTO
        empresa       = EMPRESA_DEFECTO

        # 5) Ubicación que se enviará a la ficha:
        #    "S.E. PRINCIPAL 47CCM01.1 480V - A-2", etc.
        if ubicacion_excel:
            ubicacion = f"{UBICACION_BASE} - {ubicacion_excel}"
        else:
            ubicacion = UBICACION_BASE

        # ==========================
        # Nombre del PDF a generar
        # ==========================

        # Creamos un nombre de archivo a partir del TAG o, si está vacío, con el índice
        if tag:
            # Limpiamos caracteres problemáticos para nombres de archivo
            safe_tag = (
                tag.replace("/", "-")
                   .replace("\\", "-")
                   .replace(":", "-")
                   .replace("*", "-")
                   .replace("?", "")
                   .replace('"', "")
                   .replace("<", "")
                   .replace(">", "")
                   .replace("|", "")
                   .replace(" ", "_")
            )
        else:
            safe_tag = f"fila_{idx+1}"

        pdf_filename = f"ficha_{safe_tag}.pdf"

        # ==========================
        # Rutas de imágenes para ESTA ficha
        # ==========================

        # La imagen se sigue buscando por la ubicación "pura" del Excel (A-2, A-7-10, etc.)
        ruta_imagen_izq = ruta_imagen_por_ubicacion(ubicacion_excel)

        # Derecha superior e inferior siguen siendo fijas
        ruta_der_sup = RUTA_IMAGEN_DER_SUP
        ruta_der_inf = RUTA_IMAGEN_DER_INF

        print(f"[{idx+1}/{n_a_generar}] Generando PDF: {pdf_filename} ...")
        print(f"  Ubicación Excel: {ubicacion_excel}")
        print(f"  Ubicación en ficha: {ubicacion}")
        print(f"  Área (debe ir vacío): '{area}'")
        print(f"  Imagen izq usada: {ruta_imagen_izq}")

        # ==========================
        # Llamada a la función que crea el PDF
        # ==========================
        generar_ficha_bloqueo(
            pdf_filename=pdf_filename,
            area=area,
            elaboracion=elaboracion,
            equipo=equipo,
            ubicacion=ubicacion,          # ← aquí va el texto largo
            actualizacion=actualizacion,
            identificacion=identificacion,
            empresa=empresa,
            ruta_imagen_izq=ruta_imagen_izq,
            ruta_imagen_der_sup=ruta_der_sup,
            ruta_imagen_der_inf=ruta_der_inf,
            num_imagenes=NUM_IMAGENES,
        )

    print("\nProceso terminado.")
