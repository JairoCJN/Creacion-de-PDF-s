# config.py - VERSIÓN CORREGIDA
# ================================

from typing import Dict

# ==========================
# MODO TEST
# ==========================
test = False

# ¿Generar PDFs por defecto?
GENERAR_REPORTES = False

# ==========================
# RUTAS PRINCIPALES
# ==========================
CARPETA_IMAGENES_BLOQUEO_ELECTRICO = r"D:\REPSOL_NUEVO\IMAGENES_BLOQUEO_ELECTRICO"
# Esta se actualiza por cada Excel
CARPETA_IMAGENES_BLOQUEO_ELECTRICO_UBICACION = CARPETA_IMAGENES_BLOQUEO_ELECTRICO

CARPETA_IMAGENES_BLOQUEO_PLANTA = r"D:\REPSOL_NUEVO\IMAGENES_EN_PLANTA"

# ==========================
# IMÁGENES POR DEFECTO
# ==========================
# Carpeta base donde están las imágenes por defecto organizadas por Tipo y Tipo_Clase
CARPETA_IMAGENES_DEFECTO = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\Imagenes_Por_Defecto"

# Nombres de las imágenes dentro de cada carpeta
NOMBRE_IMG_DEFECTO_SALA = "sala_electrica.jpg"
NOMBRE_IMG_DEFECTO_PLANTA = "planta.jpg"

# Imagen genérica si no existe ni la carpeta Tipo ni Tipo_Clase
RUTA_IMAGEN_DEFECTO_GENERICA = r"C:\Users\jairo\Desktop\REPSOL\PRUEBA_HACER_PDF\imagenes\Imagen_por_seleccionar.jpg"

# Alias para compatibilidad con imagenes.py
RUTA_IMAGEN_DEFECTO_IZQ = RUTA_IMAGEN_DEFECTO_GENERICA

# ==========================
# ÍNDICE DE PLANTA
# ==========================
# Se inicializa vacío. Se llena en main.py al inicio con construir_indice_planta()
# Formato: {tag_normalizado: ruta_carpeta}
PLANTA_INDEX: Dict[str, str] = {}

# ==========================
# RUTAS DE SALIDA
# ==========================
CARPETA_SALIDA_BASE = r"D:\REPSOL_NUEVO\FICHAS\OUTPUT"

# Carpeta base donde se buscan los Excels
CARPETA_TABLAS = r"D:\REPSOL_NUEVO\TABLAS"

# ==========================
# HISTORIAL Y VERSIONES
# ==========================
CARPETA_HISTORIAL = r"D:\REPSOL_NUEVO\FICHAS\HISTORIAL"
CARPETA_INFORMES = r"D:\REPSOL_NUEVO\FICHAS\INFORMES"
CARPETA_DF_GENERAL = r"D:\REPSOL_NUEVO\FICHAS\EXCEL_GENERAL"
RUTA_DF_GENERAL = CARPETA_DF_GENERAL + r"\df_general.xlsx"

# ==========================
# MODO TEST
# ==========================
if test is True:
    CARPETA_SALIDA_BASE = "OUTPUT"
    RUTA_IMAGEN_DEFECTO_GENERICA = r"imagenes\Imagen_por_seleccionar.jpg"
    RUTA_IMAGEN_DEFECTO_IZQ = RUTA_IMAGEN_DEFECTO_GENERICA
    RUTA_FUENTE_REGULAR = r"Fuentes\Carlito-Regular.ttf"
    RUTA_FUENTE_BOLD = r"Fuentes\Carlito-Bold.ttf"
    print("TEST GENERAR FICHAS PRESENTABLE")

# ==========================
# CONFIGURACIÓN DE PROCESAMIENTO
# ==========================
# Número de filas del Excel a procesar (None = todas)
NUM_FICHAS_A_GENERAR = None

# UBICACION_BASE se construye leyendo el Excel (S.E. + código CCM)
UBICACION_BASE = None

# ==========================
# VALORES POR DEFECTO
# ==========================
EMPRESA_DEFECTO = "RELAPASAA  (REPSOL)"
ELABORACION_DEFECTO = "01/11/2025"
ACTUALIZACION_DEFECTO = "01/11/2025"

# ==========================
# COLUMNAS DEL DATAFRAME GENERAL
# ==========================

# Columnas de datos del Excel (usadas para calcular hash de cambios)
COLUMNAS_DATOS = [
    "N",  # Número de fila en Excel
    "TAG",
    "Descripcion",
    "Ubicacion",
    "Equipo",
    "Tipo",
    "Clase",
    "Selector",
    "Palanca",
    "Interruptor",
    "Breaker",
    "Valvulas Neumaticas",
    "Valvulas Hidraulicas",
    "Boton de emergencia",
    "Llave Meneque",
    "Selector Planta",
    "Lugar",
    "Imagen Referencia Planta",  # SI/NO - indica si buscar imagen de planta
]

# Columnas de identificación y ubicación
COLUMNAS_UBICACION = [
    "se_principal",
    "codigo_ccm",
]

# Columnas de analytics (estado de imágenes/carpetas)
COLUMNAS_ANALYTICS = [
    "Error Columna",
    "Imagen Bloqueo en Sala Electrica",
    "Imagen Bloqueo en Planta",
    "Carpeta Bloqueo en Sala Electrica",
    "Carpeta Bloqueo en Planta",
    "Excel Bloqueo en Sala Electrica",
    "Excel Bloqueo en Planta",
    "Usa Texto Por Defecto",
    "Usa Imagen Sala Por Defecto",
    "Usa Imagen Planta Por Defecto",
]

# Columnas de control de versiones (internas)
COLUMNAS_CONTROL = [
    "_id_registro",       # ID único: {S.E.}_{CCM}_{N°}
    "_hash_datos",        # Hash MD5 de columnas de datos
    "_fecha_creacion",    # Primera vez que se vio
    "_fecha_modificacion",# Última modificación
    "_pdf_generado",      # ¿Existe el PDF?
    "_pdf_actualizado",   # ¿PDF refleja datos actuales?
    "_tag_anterior",      # TAG previo si cambió
    "_estado",            # NUEVO / MODIFICADO / SIN_CAMBIOS / ELIMINADO
]

# Todas las columnas del DataFrame general
COLUMNAS_DF_GENERAL = (
    COLUMNAS_DATOS + 
    COLUMNAS_UBICACION + 
    COLUMNAS_ANALYTICS + 
    COLUMNAS_CONTROL +
    ["Informe generado"]  # Mantener compatibilidad
)
