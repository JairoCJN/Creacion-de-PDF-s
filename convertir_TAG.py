import os
import shutil
import logging
import re
import unicodedata  # 👈 para quitar tildes
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# ========= CONFIGURACIÓN ========= 

# Nombre del archivo de Excel
RUTA_EXCEL = r"D:\REPSOL_NUEVO\TABLAS\PLANTA DE VENTAS_EXCEL\PLANTA DE VENTAS_36CSA06.6-220V.xlsx"

# Carpeta donde están las imágenes originales (CAMBIA ESTO)
CARPETA_ORIGEN = r"D:\REPSOL_NUEVO\TABLAS\PLANTA DE VENTAS_IMAGENES\PLANTA DE VENTAS_36CSA06.6-220V"

# Carpeta donde se guardarán las copias con el nuevo nombre
CARPETA_DESTINO = r"D:\REPSOL_NUEVO\IMAGENES_BLOQUEO_ELECTRICO\PLANTA DE VENTAS_36CSA06.6-BLOQUEO_ELECTRICO"

# Extensión de las imágenes (cámbiala si no es .jpg)
EXTENSION_IMAGEN = ".jpg"

# Posibles nombres lógicos de las columnas (sin tildes, en minúsculas)
# Cualquier variante de UBICACIÓN / UBICACION debe mapear a "ubicacion"
# Cualquier variante de TAG debe mapear a "tag"
NOMBRES_LOGICOS_UBICACION = ["ubicacion"]
NOMBRES_LOGICOS_TAG = ["tag"]

# Configuración de logging
logging.basicConfig(
    filename="renombrado_imagenes.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


# ========= FUNCIONES AUXILIARES =========

def normalizar_texto(s: str) -> str:
    """
    Quita tildes, pasa a minúsculas y elimina espacios al inicio/fin.
    Ejemplos:
    - 'UBICACIÓN' -> 'ubicacion'
    - ' Ubicacion ' -> 'ubicacion'
    - 'TAG' -> 'tag'
    """
    if s is None:
        return ""
    s = str(s).strip()

    # Eliminar tildes
    s_sin_tilde = "".join(
        c for c in unicodedata.normalize("NFKD", s)
        if not unicodedata.combining(c)
    )
    return s_sin_tilde.lower()


def encontrar_columna(df: pd.DataFrame, nombres_logicos: list) -> str | None:
    """
    Busca en df.columns una columna cuyo nombre, una vez normalizado,
    coincida con alguno de los nombres lógicos indicados.
    Devuelve el nombre REAL de la columna en el DataFrame o None si no la encuentra.
    """
    # Diccionario: nombre_normalizado -> nombre_real
    mapa_columnas = {normalizar_texto(col): col for col in df.columns}

    for nombre_logico in nombres_logicos:
        clave = normalizar_texto(nombre_logico)
        if clave in mapa_columnas:
            return mapa_columnas[clave]

    return None


def sanitizar_nombre_archivo(nombre: str) -> str:
    """Reemplaza caracteres no válidos en nombres de archivo por '_'."""
    if nombre is None:
        return ""
    nombre = str(nombre)
    return re.sub(r'[\\/:*?"<>|]', "_", nombre)


def generar_reporte_pdf(filas_error, nombre_pdf, total_filas):
    """
    Genera un PDF de reporte:
    - Si hay filas_error: lista las filas con problemas.
    - Si NO hay filas_error: indica que todas las filas encontraron correspondencia.
    """
    c = canvas.Canvas(nombre_pdf, pagesize=A4)
    width, height = A4

    x_margin = 40
    y = height - 50

    # Título
    c.setFont("Helvetica-Bold", 14)
    c.drawString(x_margin, y, "Reporte de correspondencia de imágenes")
    y -= 25

    # Resumen general
    c.setFont("Helvetica", 10)
    resumen = f"Total de filas procesadas desde el Excel: {total_filas}"
    c.drawString(x_margin, y, resumen)
    y -= 20

    if not filas_error:
        # Caso sin errores
        c.setFont("Helvetica", 11)
        c.drawString(
            x_margin,
            y,
            "Resultado: todas las filas encontraron correspondencia. "
            "No se detectaron errores."
        )
        c.save()
        print(f"📄 Reporte PDF generado (sin errores): {nombre_pdf}")
        return

    # Caso con errores
    c.setFont("Helvetica", 10)
    c.drawString(
        x_margin,
        y,
        f"Resultado: se encontraron {len(filas_error)} filas con problemas."
    )
    y -= 30

    c.setFont("Helvetica", 9)
    df_err = pd.DataFrame(filas_error)

    for _, fila in df_err.iterrows():
        lineas = [
            f"Fila Excel: {fila.get('fila', '')}",
            f"UBICACION (nombre original): {fila.get('UBICACION', '')}",
            f"TAG (nuevo nombre): {fila.get('TAG', '')}",
            f"Motivo: {fila.get('motivo', '')}",
            "",
        ]
        for linea in lineas:
            if y < 40:  # salto de página
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 9)

            c.drawString(x_margin, y, str(linea)[:180])
            y -= 12

    c.save()
    print(f"📄 Reporte PDF generado (con errores): {nombre_pdf}")


# ========= PROCESO PRINCIPAL =========

def main():
    # Crear carpeta destino si no existe
    os.makedirs(CARPETA_DESTINO, exist_ok=True)

    # Leer Excel usando la fila 2 como cabecera (header=2)
    try:
        df = pd.read_excel(RUTA_EXCEL, header=2)
    except Exception as e:
        print(f"❌ Error al leer el Excel '{RUTA_EXCEL}': {e}")
        logging.error(f"No se pudo leer el archivo de Excel '{RUTA_EXCEL}': {e}")
        return

    # Buscar columnas de UBICACION y TAG de forma flexible (mayúsculas, tildes, etc.)
    columna_origen_real = encontrar_columna(df, NOMBRES_LOGICOS_UBICACION)
    columna_tag_real = encontrar_columna(df, NOMBRES_LOGICOS_TAG)

    columnas_no_encontradas = []
    if columna_origen_real is None:
        columnas_no_encontradas.append(
            "Ubicación (variantes: UBICACION, UBICACIÓN, etc.)"
        )
    if columna_tag_real is None:
        columnas_no_encontradas.append(
            "TAG (variantes: tag, Tag, etc.)"
        )

    if columnas_no_encontradas:
        mensaje_error = (
            "No se pudieron detectar las siguientes columnas en el Excel:\n - "
            + "\n - ".join(columnas_no_encontradas)
            + f"\nColumnas disponibles en el archivo: {list(df.columns)}"
        )
        print("❌", mensaje_error)
        logging.error(mensaje_error)
        return

    total_filas = len(df)

    # Nombre del PDF: "reporte de imagenes {nombre_del_excel}.pdf"
    nombre_excel_sin_ruta = os.path.basename(RUTA_EXCEL)
    nombre_excel_sin_ext, _ = os.path.splitext(nombre_excel_sin_ruta)
    nombre_pdf = f"reporte de imagenes {nombre_excel_sin_ext}.pdf"

    filas_con_error = []

    for i, row in df.iterrows():
        try:
            # Usar los nombres REALES detectados en el DataFrame
            nombre_origen = row.get(columna_origen_real, "")
            tag = row.get(columna_tag_real, "")

            nombre_origen = str(nombre_origen).strip()
            tag = str(tag).strip()

            # Validaciones básicas
            if not nombre_origen or nombre_origen.lower() == "nan":
                motivo = "Nombre de imagen (UBICACION) vacío o NaN"
            elif not tag or tag.lower() == "nan":
                motivo = "TAG vacío o NaN"
            else:
                motivo = None

            if motivo is not None:
                print(f"⚠️ Fila {i} omitida: {motivo}")
                logging.warning(f"Fila {i} omitida: {motivo}")
                filas_con_error.append({
                    "fila": i,
                    "UBICACION": nombre_origen,
                    "TAG": tag,
                    "motivo": motivo,
                })
                continue

            # Ruta de la imagen original (misma carpeta para todas)
            archivo_origen = os.path.join(
                CARPETA_ORIGEN, nombre_origen + EXTENSION_IMAGEN
            )

            # Nuevo nombre usando TAG
            nuevo_nombre_sanitizado = sanitizar_nombre_archivo(tag) + EXTENSION_IMAGEN
            archivo_destino = os.path.join(CARPETA_DESTINO, nuevo_nombre_sanitizado)

            # Verificar que la imagen original exista
            if not os.path.exists(archivo_origen):
                motivo = "Archivo de origen no existe"
                print(f"❌ Fila {i}: {motivo} -> {archivo_origen}")
                logging.error(f"Fila {i}: {motivo} -> {archivo_origen}")
                filas_con_error.append({
                    "fila": i,
                    "UBICACION": nombre_origen,
                    "TAG": tag,
                    "motivo": motivo,
                })
                continue

            # Copiar con nuevo nombre
            shutil.copy(archivo_origen, archivo_destino)
            print(f"✅ Copiado fila {i}: {archivo_origen} -> {archivo_destino}")
            logging.info(
                f"Copiado fila {i}: {archivo_origen} -> {archivo_destino}"
            )

        except Exception as e:
            motivo = f"Error inesperado: {e}"
            print(f"❌ Error en fila {i}: {motivo}")
            logging.error(f"{motivo} | Fila {i}: {row.to_dict()}")

            filas_con_error.append({
                "fila": i,
                "UBICACION": row.get(columna_origen_real, ""),
                "TAG": row.get(columna_tag_real, ""),
                "motivo": motivo,
            })

    # Generar el PDF SIEMPRE (tenga o no tenga errores)
    generar_reporte_pdf(filas_con_error, nombre_pdf, total_filas)


if __name__ == "__main__":
    main()
    