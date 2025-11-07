import os
import pandas as pd
from ficha_bloqueo import generar_ficha_bloqueo

# ==========================
# CONFIGURACIÓN
# ==========================

# Carpeta donde están las imágenes por ubicación
CARPETA_IMAGENES_UBICACION = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes_ubicacion"

# (Opcional) Imagen genérica si NO se encuentra la de la ubicación
RUTA_IMAGEN_DEFECTO_IZQ = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

# Imágenes fijas de la derecha
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

# Ruta del Excel con los datos (tu archivo real)

RUTA_EXCEL = r"D:\REPSOL_NUEVO\TABLAS\CCM_EXCEL\S.E. PRINCIPAL-47CCM01.1-480V.xlsx"
# ==========================
# NUEVO: Carpeta donde se guardarán los PDFs
# ==========================
CARPETA_SALIDA_PDFS = r"D:\REPSOL_NUEVO\FICHAS\S.E. PRINCIPAL 47CCM01.1 480V"

# Número de imágenes que tendrá cada ficha:
NUM_IMAGENES = 2   # cambia a 3 si quieres tres imágenes

# Número de filas del Excel a procesar
NUM_FICHAS_A_GENERAR = None   # pon aquí cuántas quieres generar, o None para todas

# Base fija para la ubicación
UBICACION_BASE        = "S.E. PRINCIPAL 47CCM01.1 480V"
EMPRESA_DEFECTO       = "REPSOL"
ELABORACION_DEFECTO   = "01/11/2025"
ACTUALIZACION_DEFECTO = "01/11/2025"


def ruta_imagen_por_ubicacion(ubicacion: str) -> str:
    """
    Construye la ruta de la imagen a partir de la Ubicación.
    """
    if not isinstance(ubicacion, str):
        ubicacion = str(ubicacion)

    nombre = ubicacion.strip()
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

    print(f"  [AVISO] No se encontró imagen para ubicación '{ubicacion}' "
          f"en ninguna de estas extensiones {extensiones}.")
    print(f"  [AVISO] Usando imagen por defecto: {RUTA_IMAGEN_DEFECTO_IZQ}")
    return RUTA_IMAGEN_DEFECTO_IZQ


if __name__ == "__main__":
    # ==========================
    # NUEVO: Crear carpeta de salida si no existe
    # ==========================
    os.makedirs(CARPETA_SALIDA_PDFS, exist_ok=True)
    print(f"Los PDFs se guardarán en: {CARPETA_SALIDA_PDFS}\n")

    # Leemos el Excel
    df = pd.read_excel(RUTA_EXCEL)

    # Normalizamos nombres de columnas
    df.columns = [c.strip() for c in df.columns]

    # Detectar columna de ubicación
    if "Ubicación" in df.columns:
        COL_UBICACION = "Ubicación"
    elif "Ubicacion" in df.columns:
        COL_UBICACION = "Ubicacion"
    else:
        raise ValueError("No se encontró la columna 'Ubicación' ni 'Ubicacion' en el Excel.")

    # Comprobar columnas mínimas
    for col in ["TAG", COL_UBICACION, "Equipo"]:
        if col not in df.columns:
            raise ValueError(f"Falta la columna '{col}' en el Excel.")

    total_filas = len(df)
    print(f"El Excel tiene {total_filas} filas.")

    # Cuántas fichas generar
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
        area          = ""
        elaboracion   = ELABORACION_DEFECTO
        actualizacion = ACTUALIZACION_DEFECTO
        empresa       = EMPRESA_DEFECTO

        # 5) Ubicación que se enviará a la ficha
        if ubicacion_excel:
            ubicacion = f"{UBICACION_BASE} - {ubicacion_excel}"
        else:
            ubicacion = UBICACION_BASE

        # ==========================
        # Nombre del PDF a generar
        # ==========================

        if tag:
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

        # NUEVO: Unimos el nombre con la carpeta de salida
        pdf_filename = os.path.join(CARPETA_SALIDA_PDFS, f"ficha_{safe_tag}.pdf")

        # ==========================
        # Rutas de imágenes para ESTA ficha
        # ==========================

        ruta_imagen_izq = ruta_imagen_por_ubicacion(ubicacion_excel)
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
            ubicacion=ubicacion,
            actualizacion=actualizacion,
            identificacion=identificacion,
            empresa=empresa,
            ruta_imagen_izq=ruta_imagen_izq,
            ruta_imagen_der_sup=ruta_der_sup,
            ruta_imagen_der_inf=ruta_der_inf,
            num_imagenes=NUM_IMAGENES,
        )

    print("\nProceso terminado.")
