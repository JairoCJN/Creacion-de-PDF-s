import os
import shutil
import logging
import re

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# ========= CONFIGURACIÓN =========

# Nombre del archivo de Excel
RUTA_EXCEL = r"D:\REPSOL_NUEVO\TABLAS\CCM_EXCEL\S.E. PRINCIPAL-47CCM01.5-480V.xlsx"

# Columnas que TIENE tu Excel (tal cual se ven con header=1)
COLUMNA_NOMBRE_ORIGEN = "Ubicación"   # nombre actual del archivo (sin .jpg)
COLUMNA_NUEVO_NOMBRE = "TAG"         # nuevo nombre del archivo

# Carpeta donde están las imágenes originales (CAMBIA ESTO)
CARPETA_ORIGEN = r"D:\REPSOL_NUEVO\TABLAS\CCM_IMAGENES\S.E. PRINCIPAL-47CCM01.5-480V"

# Carpeta donde se guardarán las copias con el nuevo nombre
CARPETA_DESTINO = r"D:\REPSOL_NUEVO\IMAGENES_BLOQUEO_ELECTRICO\S.E. PRINCIPAL-47CCM01.5-480V-BLOQUEO_ELECTRICO"

# Extensión de las imágenes (cámbiala si no es .jpg)
EXTENSION_IMAGEN = ".jpg"

# Configuración de logging
logging.basicConfig(
    filename="renombrado_imagenes.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ========= FUNCIONES AUXILIARES =========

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
            "Resultado: todas las filas encontraron correspondencia. No se detectaron errores."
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
            ""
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

    # Leer Excel usando la fila 1 como cabecera (header=1)
    try:
        df = pd.read_excel(RUTA_EXCEL, header=2)
    except Exception as e:
        print(f"❌ Error al leer el Excel '{RUTA_EXCEL}': {e}")
        logging.error(f"No se pudo leer el archivo de Excel '{RUTA_EXCEL}': {e}")
        return

    # Verificar que existan las columnas requeridas
    columnas_obligatorias = [COLUMNA_NOMBRE_ORIGEN, COLUMNA_NUEVO_NOMBRE]
    faltantes = [col for col in columnas_obligatorias if col not in df.columns]

    if faltantes:
        mensaje_error = (
            "Las siguientes columnas no se encontraron en el archivo de Excel: "
            + ", ".join(faltantes)
            + f". Columnas disponibles: {list(df.columns)}"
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
            nombre_origen = row.get(COLUMNA_NOMBRE_ORIGEN, "")
            tag = row.get(COLUMNA_NUEVO_NOMBRE, "")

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
                    "motivo": motivo
                })
                continue

            # Ruta de la imagen original (misma carpeta para todas)
            archivo_origen = os.path.join(CARPETA_ORIGEN, nombre_origen + EXTENSION_IMAGEN)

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
                    "motivo": motivo
                })
                continue

            # Copiar con nuevo nombre
            shutil.copy(archivo_origen, archivo_destino)
            print(f"✅ Copiado fila {i}: {archivo_origen} -> {archivo_destino}")
            logging.info(f"Copiado fila {i}: {archivo_origen} -> {archivo_destino}")

        except Exception as e:
            motivo = f"Error inesperado: {e}"
            print(f"❌ Error en fila {i}: {motivo}")
            logging.error(f"{motivo} | Fila {i}: {row.to_dict()}")
            filas_con_error.append({
                "fila": i,
                "UBICACION": row.get(COLUMNA_NOMBRE_ORIGEN, ""),
                "TAG": row.get(COLUMNA_NUEVO_NOMBRE, ""),
                "motivo": motivo
            })

    # Generar el PDF SIEMPRE (tenga o no tenga errores)
    generar_reporte_pdf(filas_con_error, nombre_pdf, total_filas)


if __name__ == "__main__":
    main()
