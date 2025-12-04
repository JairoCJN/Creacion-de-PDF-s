import os
import re  # para sanitizar nombres de archivo
from typing import Tuple, Dict
import pandas as pd

# IMPORTA LA NUEVA FUNCIÓN (modificado)
from General.ficha_bloqueo_nuevo_formato import generar_ficha_bloqueo

test = False

# ¿Quieres generar los PDFs de fichas por defecto?
# - True  -> genera PDFs + df_general
# - False -> solo genera df_general (NO crea PDFs)
GENERAR_REPORTES = False

# ==========================
# CONFIGURACIÓN
# ==========================

# Carpeta BASE donde están las imágenes de bloqueo en sala eléctrica
CARPETA_IMAGENES_BLOQUEO_ELECTRICO = r"D:\REPSOL_NUEVO\IMAGENES_BLOQUEO_ELECTRICO"
# Variable que se irá actualizando por cada Excel (subcarpeta concreta)
CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = CARPETA_IMAGENES_BLOQUEO_ELECTRICO

# Carpeta BASE donde están las imágenes de BLOQUEO EN PLANTA
# Dentro de esta carpeta habrá subcarpetas por TAG, y dentro de cada TAG sus imágenes.
CARPETA_IMAGENES_BLOQUEO_PLANTA = r"D:\REPSOL_NUEVO\IMAGENES_EN_PLANTA"

# Índice en memoria para las carpetas de planta:
#  PLANTA_INDEX["TAG"] = (ruta_carpeta, tiene_imagenes)
PLANTA_INDEX: Dict[str, Tuple[str, bool]] = {}

# Carpeta BASE donde se guardarán los PDFs
CARPETA_SALIDA_BASE = r"D:\REPSOL_NUEVO\FICHAS\OUTPUT"

# (Opcional) Imagen genérica si NO se encuentra la de la ubicación (izquierda)
RUTA_IMAGEN_DEFECTO_IZQ = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

if test is True:
    # Para modo prueba: solo cambiamos salida e imágenes por defecto a rutas relativas
    CARPETA_SALIDA_BASE = "OUTPUT"
    RUTA_IMAGEN_DEFECTO_IZQ = r"imagenes\Imagen_por_seleccionar.jpg"

    RUTA_FUENTE_REGULAR = r"Fuentes\Carlito-Regular.ttf"
    RUTA_FUENTE_BOLD = r"Fuentes\Carlito-Bold.ttf"
    print("TEST GENERAR FICHAS PRESENTABLE")

# Número de filas del Excel a procesar
NUM_FICHAS_A_GENERAR = None   # None para todas las filas
# UBICACION_BASE se construirá leyendo el Excel (S.E. + código CCM)
UBICACION_BASE = None
EMPRESA_DEFECTO = "RELAPASAA  (REPSOL)"
ELABORACION_DEFECTO = "01/11/2025"
ACTUALIZACION_DEFECTO = "01/11/2025"

# ==========================
# Columnas que tendrá df_general (solo estas)
# ==========================
COLUMNAS_DF_GENERAL = [
    "TAG",
    "Ubicacion",
    "Equipo",
    "Selector",
    "Palanca",
    "Valvulas Neumaticas",
    "Valvulas Hidraulicas",
    "Lugar",
    # Ubicacion y ccm
    "se_principal",
    "codigo_ccm",
    # Analytics
    "Error Columna",
    "Imagen Bloqueo en Sala Electrica",
    "Imagen Bloqueo en Planta",
    "Carpeta Bloqueo en Sala Electrica",
    "Carpeta Bloqueo en Planta",
    "Informe generado",
    "Excel Bloqueo en Sala Electrica",
    "Excel Bloqueo en Planta"
]

# ========= NORMALIZACIÓN DE NOMBRES DE COLUMNAS (SOLO CABECERAS) =========

def normalizar_nombre_columna(nombre: str) -> str:
    """
    Normaliza el nombre de una columna para comparaciones:
    - minúsculas
    - sin espacios extremos
    - sin tildes (áéíóú -> aeiou)
    """
    if nombre is None:
        return ""
    s = str(nombre).strip().lower()
    s = (s.replace("á", "a")
           .replace("é", "e")
           .replace("í", "i")
           .replace("ó", "o")
           .replace("ú", "u"))
    return s


def buscar_columna_flexible(
    df: pd.DataFrame,
    nombres_logicos: list[str],
    nombre_archivo: str | None = None,
    obligatorio: bool = True
) -> str | None:
    """
    Busca en df.columns una columna cuyo nombre, una vez normalizado,
    coincida con alguno de los nombres lógicos indicados.
    Devuelve el nombre REAL de la columna en el DataFrame o None si no la encuentra
    (si obligatorio=False).
    """
    mapa_columnas = {normalizar_nombre_columna(col): col for col in df.columns}

    for nombre_logico in nombres_logicos:
        clave = normalizar_nombre_columna(nombre_logico)
        if clave in mapa_columnas:
            return mapa_columnas[clave]

    if obligatorio:
        columnas = list(df.columns)
        msg = (
            f"No se encontró una columna equivalente a {nombres_logicos} "
            f"en el archivo:\n  {nombre_archivo}\n"
            f"Columnas detectadas: {columnas}"
        )
        raise ValueError(msg)

    return None

# ========= NOMBRES DE ARCHIVO (TAG) =========

def sanitizar_nombre_archivo(nombre: str) -> str:
    """
    Reemplaza caracteres no válidos en nombres de archivo por '_' (igual que en renombrado).
    """
    if nombre is None:
        return ""
    nombre = str(nombre)
    return re.sub(r'[\\/:*?"<>|]', "_", nombre)


def ruta_imagen_por_nombre(imagen: str) -> Tuple[str, bool]:
    """
    Construye la ruta de la imagen a partir del TAG (o nombre) y
    la carpeta CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION.
    Devuelve (ruta_encontrada, status_bool).
    """
    if not isinstance(imagen, str):
        imagen = str(imagen)

    nombre_raw = imagen.strip()
    nombre_sanit = sanitizar_nombre_archivo(nombre_raw)

    extensiones = [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"]

    print(f"  [DEBUG] Buscando imagen para TAG: {repr(nombre_raw)}")
    print(f"  [DEBUG] Nombre sanitizado: {repr(nombre_sanit)}")
    print(f"  [DEBUG] Carpeta imágenes ubicación: {CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION}")

    candidatos = []
    if nombre_raw:
        candidatos.append(nombre_raw)
    if nombre_sanit and nombre_sanit not in candidatos:
        candidatos.append(nombre_sanit)

    for base in candidatos:
        for ext in extensiones:
            nombre_archivo = base + ext
            ruta = os.path.join(CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION, nombre_archivo)
            print(f"  [DEBUG] Probando ruta: {ruta}")
            if os.path.exists(ruta):
                print(f"  [OK] Imagen encontrada: {ruta}")
                return ruta, True

    print(f"  [AVISO] No se encontró imagen para '{imagen}'.")
    print(f"  [AVISO] Usando imagen por defecto: {RUTA_IMAGEN_DEFECTO_IZQ}")
    return RUTA_IMAGEN_DEFECTO_IZQ, False

# ========= ÍNDICE DE CARPETAS DE IMÁGENES EN PLANTA (DERECHA) =========

def construir_indice_planta(base: str) -> Dict[str, Tuple[str, bool]]:
    """
    Recorre una sola vez CARPETA_IMAGENES_BLOQUEO_PLANTA y construye:
        índice[tag_carpeta] = (ruta_carpeta, tiene_imagenes)

    Usa os.scandir (iterador) para ser eficiente.
    """
    indice: Dict[str, Tuple[str, bool]] = {}
    valid_exts = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff")

    if not os.path.isdir(base):
        print(f"[AVISO PLANTA] La carpeta base de imágenes en planta no existe: {base}")
        return indice

    print(f"[INFO PLANTA] Construyendo índice de imágenes en planta en: {base}")

    try:
        with os.scandir(base) as it:  # iterador sobre subcarpetas
            for entry in it:
                if not entry.is_dir():
                    continue
                ruta_carpeta = entry.path

                # ¿Tiene al menos una imagen? Usamos otro os.scandir como iterador
                try:
                    tiene_imagenes = any(
                        child.is_file() and child.name.lower().endswith(valid_exts)
                        for child in os.scandir(ruta_carpeta)
                    )
                except PermissionError:
                    tiene_imagenes = False

                indice[entry.name] = (ruta_carpeta, tiene_imagenes)
    except FileNotFoundError:
        pass

    print(f"[INFO PLANTA] Índice de planta construido con {len(indice)} carpetas.")
    return indice


def carpeta_imagenes_planta_por_tag(tag: str) -> Tuple[str, bool, bool]:
    """
    Devuelve:
      (ruta_carpeta_tag, carpeta_existe, tiene_imagenes)

    Estructura esperada:
      CARPETA_IMAGENES_BLOQUEO_PLANTA/
          TAG/
             img1.jpg
             img2.png
             ...

    Ahora usa un ÍNDICE en memoria (PLANTA_INDEX) en vez de tocar disco por TAG.
    """
    if not tag:
        return "", False, False
    if not PLANTA_INDEX:
        # No hay índice cargado
        return "", False, False

    raw_tag = str(tag).strip()
    sanit = sanitizar_nombre_archivo(raw_tag)

    candidatos = set()
    if raw_tag:
        candidatos.add(raw_tag)
    if sanit:
        candidatos.add(sanit)

    for nombre in candidatos:
        entry = PLANTA_INDEX.get(nombre)
        if entry:
            ruta_carpeta, tiene_imagenes = entry
            print(f"  [OK PLANTA] Carpeta encontrada vía índice: {ruta_carpeta} | Tiene imágenes: {tiene_imagenes}")
            return ruta_carpeta, True, tiene_imagenes

    print(f"  [AVISO PLANTA] No se encontró carpeta de planta para TAG '{tag}' en el índice.")
    return "", False, False

# ========= LECTURA DE EXCELS USANDO ITERADORES =========

def iter_excels():
    """
    Generador que recorre D:\\REPSOL_NUEVO\\TABLAS con os.walk y
    va devolviendo (yield) cada ruta de Excel (*.xlsx / *.xls)
    dentro de carpetas cuyo nombre termina en _EXCEL.
    """
    base_tablas = r"D:\REPSOL_NUEVO\TABLAS"
    for root, dirs, files in os.walk(base_tablas):
        carpeta = os.path.basename(root)
        if not carpeta.upper().endswith("_EXCEL"):
            continue
        for archivo in files:
            if archivo.lower().endswith((".xlsx", ".xls")):
                yield os.path.join(root, archivo)

# ========= MAIN =========

if __name__ == "__main__":
    respuesta = input("¿Deseas generar los PDFs de las fichas? (s/n): ").strip().lower()
    if respuesta == "s":
        GENERAR_REPORTES = True
        print("Se generarán los PDFs de las fichas.\n")
    else:
        GENERAR_REPORTES = False
        print("NO se generarán PDFs; solo se construirá df_general.\n")

    # Construimos el índice de PLANTA una sola vez usando iteradores
    PLANTA_INDEX = construir_indice_planta(CARPETA_IMAGENES_BLOQUEO_PLANTA)

    # Leemos Excels usando generador
    list_excel = list(iter_excels())
    print("Excels encontrados:")
    for e in list_excel:
        print("  -", e)

    df_general = pd.DataFrame(columns=COLUMNAS_DF_GENERAL)

    for RUTA_EXCEL in list_excel:
        print(f"\nLeyendo Excel: {RUTA_EXCEL}")

        df_raw = pd.read_excel(RUTA_EXCEL)

        # ===== Datos básicos de S.E. y CCM =====
        se_principal = str(df_raw.columns[0]).strip()
        codigo_ccm = str(df_raw.iloc[0, 0]).strip()
        print(f"S.E. PRINCIPAL detectado: {se_principal}")
        print(f"Código CCM detectado    : {codigo_ccm}")

        # ========= CONSTRUCCIÓN DE CARPETA DE IMÁGENES (SALA ELÉCTRICA) =========
        # 1) Patrón basado en nombre de Excel: AUXILIAR-1-45CCM04.1-BLOQUEO_ELECTRICO
        nombre_excel = os.path.basename(RUTA_EXCEL)
        nombre_sin_ext, _ = os.path.splitext(nombre_excel)
        carpeta_por_excel = os.path.join(
            CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
            f"{nombre_sin_ext}-BLOQUEO_ELECTRICO"
        )

        # 2) Patrón antiguo basado en S.E. + código CCM
        se_norm = se_principal.replace(" ", "")
        codigo_ccm_norm = codigo_ccm.replace(" ", "")
        nombre_carpeta_img_old = f"{se_norm}-{codigo_ccm_norm}"
        carpeta_por_se_ccm = os.path.join(
            CARPETA_IMAGENES_BLOQUEO_ELECTRICO,
            f"{nombre_carpeta_img_old}-BLOQUEO_ELECTRICO"
        )

        posibles_carpetas = [carpeta_por_excel, carpeta_por_se_ccm]
        CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = None
        for carpeta in posibles_carpetas:
            if os.path.isdir(carpeta):
                CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = carpeta
                break

        if CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION is None:
            CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = carpeta_por_excel
            print("⚠️ Ninguna de las carpetas de imágenes de sala eléctrica existe:")
            print("   -", carpeta_por_excel)
            print("   -", carpeta_por_se_ccm)
        else:
            print(f"Carpeta de imágenes de sala eléctrica usada: {CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION}")

        # Carpeta de salida para PDFs
        CARPETA_SALIDA_PDFS = CARPETA_SALIDA_BASE
        os.makedirs(CARPETA_SALIDA_PDFS, exist_ok=True)
        print(f"Los PDFs se guardarán en: {CARPETA_SALIDA_PDFS}\n")

        # ========= LIMPIEZA ESTRUCTURA EXCEL =========
        tmp = df_raw.iloc[1:].reset_index(drop=True)
        tmp.columns = tmp.iloc[0]
        df = tmp.iloc[1:].reset_index(drop=True)
        df = df.dropna(how="all")
        df = df.loc[:, df.notna().any()]
        df = df.reset_index(drop=True)

        df["se_principal"] = se_principal
        df["codigo_ccm"] = codigo_ccm

        # Limpiar espacios en las cabeceras
        df.columns = [str(c).strip() for c in df.columns]
        print("Columnas originales del Excel (limpias de espacios extremos):")
        print(df.columns)

        # ==========================
        # RENOMBRAR TODAS LAS COLUMNAS CLAVE USANDO BÚSQUEDA FLEXIBLE
        # ==========================

        # TAG
        col_tag_real = buscar_columna_flexible(df, ["tag"], RUTA_EXCEL, obligatorio=True)
        if col_tag_real != "TAG":
            df.rename(columns={col_tag_real: "TAG"}, inplace=True)

        # Ubicación
        col_ubic_real = buscar_columna_flexible(df, ["ubicacion"], RUTA_EXCEL, obligatorio=True)
        if col_ubic_real != "Ubicacion":
            df.rename(columns={col_ubic_real: "Ubicacion"}, inplace=True)
        COL_UBICACION = "Ubicacion"

        # Equipo
        col_equipo_real = buscar_columna_flexible(df, ["equipo"], RUTA_EXCEL, obligatorio=True)
        if col_equipo_real != "Equipo":
            df.rename(columns={col_equipo_real: "Equipo"}, inplace=True)

        # Selector, Palanca, Lugar (opcionales)
        col_selector_real = buscar_columna_flexible(df, ["selector"], RUTA_EXCEL, obligatorio=False)
        if col_selector_real and col_selector_real != "Selector":
            df.rename(columns={col_selector_real: "Selector"}, inplace=True)

        col_palanca_real = buscar_columna_flexible(df, ["palanca"], RUTA_EXCEL, obligatorio=False)
        if col_palanca_real and col_palanca_real != "Palanca":
            df.rename(columns={col_palanca_real: "Palanca"}, inplace=True)

        col_lugar_real = buscar_columna_flexible(df, ["lugar"], RUTA_EXCEL, obligatorio=False)
        if col_lugar_real and col_lugar_real != "Lugar":
            df.rename(columns={col_lugar_real: "Lugar"}, inplace=True)

        # Válvulas neumáticas / hidráulicas (opcionales)
        col_valv_neum_real = buscar_columna_flexible(
            df,
            ["valvulas neumaticas", "valvula neumaticas"],
            RUTA_EXCEL,
            obligatorio=False
        )
        if col_valv_neum_real and col_valv_neum_real != "Valvulas Neumaticas":
            df.rename(columns={col_valv_neum_real: "Valvulas Neumaticas"}, inplace=True)

        col_valv_hid_real = buscar_columna_flexible(
            df,
            ["valvulas hidraulicas", "valvula hidraulicas"],
            RUTA_EXCEL,
            obligatorio=False
        )
        if col_valv_hid_real and col_valv_hid_real != "Valvulas Hidraulicas":
            df.rename(columns={col_valv_hid_real: "Valvulas Hidraulicas"}, inplace=True)

        print("Columnas después de normalización de nombres (cabeceras canónicas):")
        print(df.columns)

        total_filas = len(df)
        print(f"El Excel limpio tiene {total_filas} filas de datos.\n")

        if NUM_FICHAS_A_GENERAR is None or NUM_FICHAS_A_GENERAR <= 0:
            n_a_generar = total_filas
        else:
            n_a_generar = min(NUM_FICHAS_A_GENERAR, total_filas)

        print(f"Se procesarán {n_a_generar} filas.\n")

        # ==========================
        # Preparar datos para df_general
        # ==========================
        df_para_general = df.copy()
        for col in COLUMNAS_DF_GENERAL:
            if col not in df_para_general.columns:
                df_para_general[col] = ""
        df_para_general = df_para_general[COLUMNAS_DF_GENERAL]

        start_idx_general = len(df_general)
        df_general = pd.concat([df_general, df_para_general], ignore_index=True)

        # ==========================
        # RECORRER FILAS (iteración clásica, pero puedes pasar a itertuples si quieres aún más)
        # ==========================
        for idx in range(n_a_generar):
            fila = df.iloc[idx]
            idx_general = start_idx_general + idx

            # TAG tal cual (sin normalización interna)
            raw_tag = fila["TAG"]
            tag = "" if pd.isna(raw_tag) else str(raw_tag).strip()
            identificacion = tag

            ubicacion_excel = "" if pd.isna(fila[COL_UBICACION]) else str(fila[COL_UBICACION]).strip()
            equipo = "" if pd.isna(fila["Equipo"]) else str(fila["Equipo"])

            area = ""
            elaboracion = ELABORACION_DEFECTO
            actualizacion = ACTUALIZACION_DEFECTO
            empresa = EMPRESA_DEFECTO

            # UBICACION_BASE por Excel
            codigo_para_ubicacion = codigo_ccm.replace("-", " ")
            UBICACION_BASE = f"{se_principal} {codigo_para_ubicacion}"

            if ubicacion_excel:
                ubicacion = f"{UBICACION_BASE} - {ubicacion_excel}"
            else:
                ubicacion = UBICACION_BASE

            # Nombre del PDF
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

            # Analytics de carpetas / imágenes
            check_carpeta_bloq_sala = os.path.isdir(CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION)
            df_general.loc[idx_general, "Carpeta Bloqueo en Sala Electrica"] = check_carpeta_bloq_sala

            # Imagen izquierda (sala eléctrica)
            ruta_imagen_izq, status_img_sala = ruta_imagen_por_nombre(tag)
            df_general.loc[idx_general, "Imagen Bloqueo en Sala Electrica"] = status_img_sala

            # Carpeta/imágenes de planta (derecha) usando el ÍNDICE (sin tocar disco por TAG)
            carpeta_planta_tag, carpeta_planta_ok, hay_imgs_planta = carpeta_imagenes_planta_por_tag(tag)
            df_general.loc[idx_general, "Carpeta Bloqueo en Planta"] = carpeta_planta_ok
            df_general.loc[idx_general, "Imagen Bloqueo en Planta"] = hay_imgs_planta

            print(f"[{idx+1}/{n_a_generar}] Procesando TAG: {repr(tag)}")
            print(f"  Ubicación Excel       : {ubicacion_excel}")
            print(f"  Ubicación en ficha    : {ubicacion}")
            print(f"  Imagen sala eléctrica : {ruta_imagen_izq}")
            print(f"  Carpeta planta TAG    : {carpeta_planta_tag if carpeta_planta_ok else 'NO ENCONTRADA'}")

            def get_str_or_empty(fila_ser: pd.Series, col_name: str) -> str:
                if col_name not in fila_ser.index:
                    return ""
                val = fila_ser[col_name]
                return "" if pd.isna(val) else str(val)

            selector = get_str_or_empty(fila, "Selector")
            palanca = get_str_or_empty(fila, "Palanca")
            valv_neumaticas = get_str_or_empty(fila, "Valvulas Neumaticas")
            valv_hidraulicas = get_str_or_empty(fila, "Valvulas Hidraulicas")
            lugar = get_str_or_empty(fila, "Lugar")

            df_general.loc[idx_general, "Selector"] = selector
            df_general.loc[idx_general, "Palanca"] = palanca
            df_general.loc[idx_general, "Valvulas Neumaticas"] = valv_neumaticas
            df_general.loc[idx_general, "Valvulas Hidraulicas"] = valv_hidraulicas
            df_general.loc[idx_general, "Lugar"] = lugar

            df_general.loc[idx_general, "Excel Bloqueo en Sala Electrica"] = not (selector == "" and palanca == "")
            df_general.loc[idx_general, "Excel Bloqueo en Planta"] = not (valv_neumaticas == "" and valv_hidraulicas == "")

            if GENERAR_REPORTES:
                print(f"[{idx+1}/{n_a_generar}] Generando PDF: {pdf_filename} ...")
                try:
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
                        # AQUÍ VA LA CARPETA DEL TAG EN PLANTA (puede ser "" si no existe)
                        ruta_imagen_der_sup=carpeta_planta_tag if carpeta_planta_ok else "",
                        selector=selector,
                        palanca=palanca,
                        valv_neumaticas=valv_neumaticas,
                        valv_hidraulicas=valv_hidraulicas,
                    )
                    df_general.loc[idx_general, "Informe generado"] = True
                except Exception as e:
                    print(f"Error generando PDF para TAG '{tag}': {e}")
                    df_general.loc[idx_general, "Informe generado"] = False
            else:
                print(f"[{idx+1}/{n_a_generar}] Omitiendo generación de PDF (GENERAR_REPORTES = False).")
                df_general.loc[idx_general, "Informe generado"] = False

    # ==========================
    # Limpieza final y flags (TAG sin normalización, solo strip y NaN)
    # ==========================
    def _limpiar_tag_final(x):
        if isinstance(x, float) and pd.isna(x):
            return ""
        return str(x).strip()

    df_general["TAG"] = df_general["TAG"].apply(_limpiar_tag_final).replace("nan", "")
    df_general.loc[(df_general["TAG"].isna()) | (df_general["TAG"] == ""),
                   "Error Columna"] = "FALTA TAG"

    mask_dup = df_general["TAG"].duplicated(keep=False) & (df_general["TAG"] != "")
    df_general.loc[mask_dup, "Error Columna"] = "TAG DUPLICADO"

    cols_bool = [
        "Imagen Bloqueo en Sala Electrica",
        "Imagen Bloqueo en Planta",
        "Carpeta Bloqueo en Sala Electrica",
        "Carpeta Bloqueo en Planta",
        "Informe generado",
        "Excel Bloqueo en Sala Electrica",
        "Excel Bloqueo en Planta"
    ]

    df_general[cols_bool] = df_general[cols_bool].replace("", False)
    df_general[cols_bool] = df_general[cols_bool].fillna(False)

    df_general.to_excel("df_general.xlsx", index=False)
    print("\nProceso terminado. df_general.xlsx generado.")
