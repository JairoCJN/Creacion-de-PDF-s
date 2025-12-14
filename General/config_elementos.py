# config_elementos.py - Configuración centralizada de elementos de bloqueo
# ========================================================================
#
# CÓMO AGREGAR UN NUEVO ELEMENTO:
# 1. Agregar una entrada en ELEMENTOS_CONFIG
# 2. Agregar la columna en COLUMNAS_ELEMENTOS (al final)
# 3. ¡Listo! No necesitas modificar otros archivos
#

# ==========================
# CONFIGURACIÓN DE IMÁGENES
# ==========================

# Si es True: usa imágenes por defecto cuando no encuentra la real
# Si es False: no genera PDF si no encuentra la imagen
USAR_IMAGENES_POR_DEFECTO = False


# ==========================
# TIPOS DE ELEMENTOS
# ==========================
TIPO_ELECTRICO = "electrico"
TIPO_PLANTA = "planta"


# ==========================
# CONFIGURACIÓN DE ELEMENTOS
# ==========================
# 
# Estructura de cada elemento:
# {
#     "tipo": TIPO_ELECTRICO | TIPO_PLANTA,
#     "columnas_excel": [...],      # Nombres posibles de la columna en Excel
#     "columna_df_general": "...",  # Nombre de la columna en df_general
#     "genera_nombre": True/False,  # Si genera nombres automáticos (V1, V2, V3...)
#     "prefijo_nombre": "V",        # Prefijo para nombres automáticos
#     "descripcion_formato": "...", # Formato para descripción (usa {nombre})
#     
#     # Solo para elementos de planta:
#     "acc2_text": "...",           # Texto de acción secundaria
#     "verificacion": "...",        # Texto de verificación
# }

ELEMENTOS_CONFIG = {
    # ===== ELEMENTOS ELÉCTRICOS =====
    # Todos generan nombres secuenciales: I1, I2, I3...
    # La numeración es CONTINUA entre todos los elementos eléctricos
    
    "selector": {
        "tipo": TIPO_ELECTRICO,
        "columnas_excel": ["Selector", "SELECTOR", "selector"],
        "columna_df_general": "Selector",
        "genera_nombre": True,
        "prefijo_nombre": "I",
        "descripcion_formato": "Selector {nombre}",
        "orden": 1,  # Orden para numeración continua
    },
    
    "palanca": {
        "tipo": TIPO_ELECTRICO,
        "columnas_excel": ["Palanca", "PALANCA", "palanca"],
        "columna_df_general": "Palanca",
        "genera_nombre": True,
        "prefijo_nombre": "I",
        "descripcion_formato": "Palanca {nombre}",
        "orden": 2,
    },
    
    "interruptor": {
        "tipo": TIPO_ELECTRICO,
        "columnas_excel": ["Interruptor", "INTERRUPTOR", "interruptor"],
        "columna_df_general": "Interruptor",
        "genera_nombre": True,
        "prefijo_nombre": "I",
        "descripcion_formato": "Interruptor {nombre}",
        "orden": 3,
    },
    
    "breaker": {
        "tipo": TIPO_ELECTRICO,
        "columnas_excel": ["Breaker", "BREAKER", "breaker"],
        "columna_df_general": "Breaker",
        "genera_nombre": True,
        "prefijo_nombre": "I",
        "descripcion_formato": "Breaker {nombre}",
        "orden": 4,
    },
    
    # ===== ELEMENTOS DE PLANTA =====
    
    "valvulas_neumaticas": {
        "tipo": TIPO_PLANTA,
        "columnas_excel": ["Valvulas Neumaticas", "Válvulas Neumáticas", "VALVULAS NEUMATICAS", "Valvulas Neumaticas"],
        "columna_df_general": "Valvulas Neumaticas",
        "genera_nombre": True,
        "prefijo_nombre": "V",
        "tipo_elemento": "Neumático",
        "acc2_text": "Bloquear las válvulas neumáticas de aspiración y descarga",
        "verificacion": "Verificar que las válvulas estén cerradas y bloqueadas correctamente",
        "prioridad": 1,  # Si hay conflicto con hidráulicas, este tiene prioridad
    },
    
    "valvulas_hidraulicas": {
        "tipo": TIPO_PLANTA,
        "columnas_excel": ["Valvulas Hidraulicas", "Válvulas Hidráulicas", "VALVULAS HIDRAULICAS"],
        "columna_df_general": "Valvulas Hidraulicas",
        "genera_nombre": True,
        "prefijo_nombre": "V",
        "tipo_elemento": "Hidráulico",
        "acc2_text": "Bloquear las válvulas hidráulicas de aspiración y descarga",
        "verificacion": "Verificar presión hidráulica en cero y válvulas bloqueadas",
        "prioridad": 2,  # Menor prioridad que neumáticas
    },
    
    "boton_emergencia": {
        "tipo": TIPO_PLANTA,
        "columnas_excel": ["Boton de emergencia", "Botón de emergencia", "BOTON DE EMERGENCIA", "Boton emergencia"],
        "columna_df_general": "Boton de emergencia",
        "genera_nombre": True,
        "prefijo_nombre": "S",
        "tipo_elemento": "Botón de emergencia",
        "acc2_text": "Bloquear el botón de emergencia",
        "verificacion": "Verificar que el botón esté bloqueado y no se pueda activar",
        "tipo_bloqueo": "Candado",
        "color_hex": "#FFC000",  # Amarillo (mismo que Selector Planta)
        "orden_tabla": 3,
    },
    
    "llave_meneque": {
        "tipo": TIPO_PLANTA,
        "columnas_excel": ["Llave Meneque", "LLAVE MENEQUE", "Llave meneque"],
        "columna_df_general": "Llave Meneque",
        "genera_nombre": True,
        "prefijo_nombre": "M",
        "tipo_elemento": "Llave Meneque",
        "acc2_text": "Bloquear la llave meneque",
        "verificacion": "Verificar que la llave esté bloqueada",
        "tipo_bloqueo": "Candado",
        "color_hex": "#FF6600",  # Naranja
        "orden_tabla": 2,
    },
    
    "selector_planta": {
        "tipo": TIPO_PLANTA,
        "columnas_excel": ["Selector Planta", "SELECTOR PLANTA", "Selector en Planta", "Selector planta"],
        "columna_df_general": "Selector Planta",
        "genera_nombre": True,
        "prefijo_nombre": "S",
        "tipo_elemento": "Selector Planta",
        "acc2_text": "Bloquear el selector en planta",
        "verificacion": "Verificar que el selector esté en posición OFF",
        "tipo_bloqueo": "Candado",
        "color_hex": "#FFC000",  # Amarillo
        "orden_tabla": 3,
    },
    
    # ===== AGREGAR NUEVOS ELEMENTOS AQUÍ =====
    # Ejemplo de nuevo elemento eléctrico:
    # "nuevo_electrico": {
    #     "tipo": TIPO_ELECTRICO,
    #     "columnas_excel": ["NuevoElemento", "NUEVO_ELEMENTO"],
    #     "columna_df_general": "NuevoElemento",
    #     "genera_nombre": True,
    #     "prefijo_nombre": "I",
    #     "descripcion_formato": "Nuevo elemento {nombre}",
    #     "orden": 4,  # Siguiente en la secuencia
    # },
    #
    # Ejemplo de nuevo elemento de planta:
    # "nuevo_planta": {
    #     "tipo": TIPO_PLANTA,
    #     "columnas_excel": ["NuevoPlanta", "NUEVO_PLANTA"],
    #     "columna_df_general": "NuevoPlanta",
    #     "genera_nombre": True,
    #     "prefijo_nombre": "NP",
    #     "tipo_elemento": "Nuevo Tipo",
    #     "acc2_text": "Acción para nuevo elemento",
    #     "verificacion": "Verificación para nuevo elemento",
    # },
}


# ==========================
# COLUMNAS DE ELEMENTOS EN DF_GENERAL
# ==========================
# Esta lista se genera automáticamente desde ELEMENTOS_CONFIG
# pero también puedes agregarlas manualmente si necesitas

COLUMNAS_ELEMENTOS = [
    config["columna_df_general"] 
    for config in ELEMENTOS_CONFIG.values()
]


# ==========================
# FUNCIONES AUXILIARES
# ==========================

def obtener_elementos_electricos() -> dict:
    """Retorna solo los elementos de tipo eléctrico."""
    return {
        k: v for k, v in ELEMENTOS_CONFIG.items() 
        if v["tipo"] == TIPO_ELECTRICO
    }


def obtener_elementos_planta() -> dict:
    """Retorna solo los elementos de tipo planta."""
    return {
        k: v for k, v in ELEMENTOS_CONFIG.items() 
        if v["tipo"] == TIPO_PLANTA
    }


def obtener_columnas_excel(clave_elemento: str) -> list:
    """Retorna las columnas Excel para buscar un elemento."""
    config = ELEMENTOS_CONFIG.get(clave_elemento)
    if config:
        return config.get("columnas_excel", [])
    return []


def obtener_todas_columnas_excel() -> dict:
    """
    Retorna un diccionario con todas las columnas Excel de todos los elementos.
    Formato: {clave_elemento: [columnas_excel]}
    """
    return {
        k: v["columnas_excel"] 
        for k, v in ELEMENTOS_CONFIG.items()
    }


def es_elemento_planta(clave: str) -> bool:
    """Verifica si un elemento es de tipo planta."""
    config = ELEMENTOS_CONFIG.get(clave)
    return config and config["tipo"] == TIPO_PLANTA


def requiere_imagen_planta(valores_elementos: dict) -> bool:
    """
    Determina si se requiere imagen de planta según los valores de elementos.
    
    Args:
        valores_elementos: Dict con {clave_elemento: valor}
    
    Returns:
        bool: True si hay al menos un elemento de planta con valor válido
    """
    for clave, valor in valores_elementos.items():
        config = ELEMENTOS_CONFIG.get(clave)
        if config and config["tipo"] == TIPO_PLANTA:
            if _es_valor_valido(valor):
                return True
    return False


def _es_valor_valido(valor) -> bool:
    """Verifica si un valor es válido (no vacío, no None, no 0)."""
    if valor is None:
        return False
    
    valor_str = str(valor).strip()
    
    if not valor_str:
        return False
    
    if valor_str.lower() in ["nan", "none", "sin definir"]:
        return False
    
    try:
        if float(valor_str) == 0:
            return False
    except ValueError:
        pass
    
    return True
