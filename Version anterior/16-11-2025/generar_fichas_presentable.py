import os
import pandas as pd
from ficha_bloqueo import generar_ficha_bloqueo


test = True
# ==========================
# CONFIGURACIÓN
# ==========================

# Carpeta donde están las imágenes por ubicación
CARPETA_IMAGENES_UBICACION = r"D:\REPSOL_NUEVO\TABLAS\SE_22_IMAGENES\SE_22_61CMT22.1"
# Ruta del Excel con los datos
RUTA_EXCEL = r"D:\REPSOL_NUEVO\TABLAS\SE_22_EXCEL\SE_22_61CMT22.1.xlsx" 
# Carpeta BASE donde se guardarán los PDFs
CARPETA_SALIDA_BASE = r"D:\REPSOL_NUEVO\FICHAS\SE_22_61CMT22.1"
# (Opcional) Imagen genérica si NO se encuentra la de la ubicación
RUTA_IMAGEN_DEFECTO_IZQ = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
# Imágenes fijas de la derecha
RUTA_IMAGEN_DER_SUP = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"
RUTA_IMAGEN_DER_INF = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

if test == False:
    CARPETA_IMAGENES_UBICACION = "S.E. PRINCIPAL-47CCM01.1-480V"
    RUTA_EXCEL = "S.E. PRINCIPAL-47CCM01.1-480V_NF.xlsx"
    CARPETA_SALIDA_BASE = "OUTPUT"
    RUTA_IMAGEN_DEFECTO_IZQ = "imagenes\Imagen_por_seleccionar.jpg"
    RUTA_IMAGEN_DER_SUP = "imagenes\Imagen_por_seleccionar.jpg"
    RUTA_IMAGEN_DER_INF = "imagenes\Imagen_por_seleccionar.jpg"

    RUTA_FUENTE_REGULAR = "Fuentes\Carlito-Regular.ttf"
    RUTA_FUENTE_BOLD = "Fuentes\Carlito-Bold.ttf"
    print("TEST GENERAR FICHAS PRESENTABLE")


# Número de imágenes que tendrá cada ficha:
NUM_IMAGENES = 2   # cambia a 3 si quieres tres imágenes

# Número de filas del Excel a procesar
NUM_FICHAS_A_GENERAR = None   # None para todas las filas

# UBICACION_BASE se construirá leyendo el Excel (S.E. + código CCM)
UBICACION_BASE        = None
EMPRESA_DEFECTO       = "RELAPASAA  (REPSOL)"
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
    # LECTURA Y LIMPIEZA DEL EXCEL
    # ==========================
    print(f"Leyendo Excel: {RUTA_EXCEL}")
    df_raw = pd.read_excel(RUTA_EXCEL)

    # Valor de la S.E. (nombre de la primera columna)
    se_principal = str(df_raw.columns[0]).strip()     # "S.E. PRINCIPAL"

    # Código CCM (primera fila, primera columna)
    codigo_ccm = str(df_raw.iloc[0, 0]).strip()       # "47CCM01.1-480V"

    print(f"S.E. PRINCIPAL detectado: {se_principal}")
    print(f"Código CCM detectado    : {codigo_ccm}")

    # Estructura típica del Excel:
    # - Cabeceras originales:  S.E. PRINCIPAL | Unnamed: 1 | ...
    # - Fila 0:                 47CCM01.1-480V | NaN | ...
    # - Fila 1:                 N° | TAG | Ubicación | ...

    # Nos quedamos desde la fila 1 hacia abajo (índice 1)
    tmp = df_raw.iloc[1:].reset_index(drop=True)

    # La primera fila de tmp (que era la fila 1 original) contiene:
    # N°, TAG, Ubicación, ...
    tmp.columns = tmp.iloc[0]

    # Datos reales a partir de la siguiente fila
    df = tmp.iloc[1:].reset_index(drop=True)
    df = df.dropna(how="all")

    # Eliminar columnas completamente vacías
    df = df.loc[:, df.notna().any()]

    # Resetear índice y normalizar nombres de columnas
    df = df.reset_index(drop=True)
    df.columns = [str(c).strip() for c in df.columns]

    print("Columnas limpias del Excel:")
    print(df.columns)

    # ==========================
    # CONSTRUIR UBICACION_BASE
    # ==========================
    # EJEMPLO deseado: "S.E. PRINCIPAL 47CCM01.1 480V"
    if UBICACION_BASE is None:
        codigo_para_ubicacion = codigo_ccm.replace("-", " ")
        UBICACION_BASE = f"{se_principal} {codigo_para_ubicacion}"

    print(f"UBICACION_BASE: {UBICACION_BASE}")

    # ==========================
    # CARPETA DE SALIDA (SIN SUBCARPETAS)
    # ==========================
    # Aquí usamos directamente CARPETA_SALIDA_BASE, sin agregar nada más
    CARPETA_SALIDA_PDFS = CARPETA_SALIDA_BASE  # <-- CAMBIO AQUÍ

    # Crear carpeta de salida si no existe
    os.makedirs(CARPETA_SALIDA_PDFS, exist_ok=True)
    print(f"Los PDFs se guardarán en: {CARPETA_SALIDA_PDFS}\n")

    # ==========================
    # DETECCIÓN DE COLUMNAS NECESARIAS
    # ==========================
    if "Ubicación" in df.columns:
        COL_UBICACION = "Ubicación"
    elif "Ubicacion" in df.columns:
        COL_UBICACION = "Ubicacion"
    elif "UBICACION" in df.columns:
        COL_UBICACION = "UBICACION"
    elif "UBICACIÓN" in df.columns:
        COL_UBICACION = "UBICACIÓN"
    else:
        raise ValueError("No se encontró la columna 'Ubicación' ni 'Ubicacion' en el Excel.")

    for col in ["TAG", COL_UBICACION, "Equipo"]:
        if col not in df.columns:
            raise ValueError(f"Falta la columna '{col}' en el Excel.")

    total_filas = len(df)
    print(f"El Excel limpio tiene {total_filas} filas de datos.\n")

    # ==========================
    # CUÁNTAS FICHAS GENERAR
    # ==========================
    if NUM_FICHAS_A_GENERAR is None or NUM_FICHAS_A_GENERAR <= 0:
        n_a_generar = total_filas
    else:
        n_a_generar = min(NUM_FICHAS_A_GENERAR, total_filas)

    print(f"Se generarán {n_a_generar} fichas.\n")

    # ==========================
    # RECORRER FILAS Y GENERAR PDFs
    # ==========================
    for idx in range(n_a_generar):
        fila = df.iloc[idx]

        # 1) Identificación = TAG
        tag = "" if pd.isna(fila["TAG"]) else str(fila["TAG"])
        identificacion = tag

        # 2) Ubicación original (tal cual Excel, p.ej: "A-2")
        ubicacion_excel = "" if pd.isna(fila[COL_UBICACION]) else str(fila[COL_UBICACION]).strip()

        # 3) Equipo
        equipo = "" if pd.isna(fila["Equipo"]) else str(fila["Equipo"])

        # 4) Campos adicionales
        area          = ""
        elaboracion   = ELABORACION_DEFECTO
        actualizacion = ACTUALIZACION_DEFECTO
        empresa       = EMPRESA_DEFECTO

        # 5) Ubicación que se enviará a la ficha (texto del PDF, no carpeta)
        if ubicacion_excel:
            ubicacion = f"{UBICACION_BASE} - {ubicacion_excel}"
        else:
            ubicacion = UBICACION_BASE

        # ==========================
        # Nombre del PDF a generar
        # ==========================
        if tag:
            safe_tag = (
                str(tag)
                .replace("/", "-")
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

        pdf_filename = os.path.join(CARPETA_SALIDA_PDFS, f"ficha_{safe_tag}.pdf")

        # ==========================
        # Rutas de imágenes para ESTA ficha
        # ==========================
        ruta_imagen_izq = ruta_imagen_por_ubicacion(ubicacion_excel)
        ruta_der_sup = RUTA_IMAGEN_DER_SUP
        ruta_der_inf = RUTA_IMAGEN_DER_INF

        print(f"[{idx+1}/{n_a_generar}] Generando PDF: {pdf_filename} ...")
        print(f"  Ubicación Excel    : {ubicacion_excel}")
        print(f"  Ubicación en ficha : {ubicacion}")
        print(f"  Imagen izq usada   : {ruta_imagen_izq}")


        # adjuntar nuevas variables

        selector = "" if pd.isna(fila["Selector"]) else str(fila["Selector"])
        palanca = "" if pd.isna(fila["Palanca"]) else str(fila["Palanca"])
        valv_neumaticas = "" if pd.isna(fila["Valvulas Neumaticas"]) else str(fila["Valvulas Neumaticas"])
        valv_hidraulicas = "" if pd.isna(fila["Valvulas Hidraulicas"]) else str(fila["Valvulas Hidraulicas"])

        lugar = "" if pd.isna(fila["Lugar"]) else str(fila["Lugar"])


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
            selector = selector,
            palanca = palanca,
            valv_neumaticas = valv_neumaticas,
            valv_hidraulicas = valv_hidraulicas,
            lugar = lugar
        )

    print("\nProceso terminado.")
