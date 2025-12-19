# config_textos.py - Textos configurables según Tipo y Clase
# ===========================================================
#
# CÓMO USAR:
# 1. Primero se busca la combinación "Tipo_Clase" (ej: "Motor_BT")
# 2. Si no existe, se busca solo "Tipo" (ej: "Motor")
# 3. Si tampoco existe, se usa el texto por defecto
#

# ==========================
# TEXTO DEL PASO 3 - REALIZAR PARADA
# ==========================
# Este texto aparece en: "Consulte el procedimiento de operación y maniobra [TEXTO]"

TEXTOS_PROCEDIMIENTO = {
    # ===== COMBINACIONES TIPO + CLASE =====
    # Formato: "Tipo_Clase": "Texto del procedimiento"
    
    # Motores
    "Motor_BT": "Arranque y Parada de motores de BT",

    
    # ===== SOLO TIPO (sin clase) =====
    # Se usa cuando no hay Clase o no se encontró la combinación
    
    "ALIMENTACION":"Maniobra de tableros de distribución de servicios auxiliares ACS",
    "ALUMBRADO":"Operación de Iluminación de emergencia en Salas Eléctricas",
    "ACOMETIDA":"Operación de transformador principal en Subestación electrica",
    "ENLACE":"Maniobra de interruptores de potencia en celdas MT(energización/desenergización)",
    "RESERVA":"Maniobra de tableros de distribución de servicios auxiliares ACS",
    "MOTOR DE BOMBA":"Arranque y parada de motores de  baja tension",
    "MOTOR DE BOMBA_HIDRAULICO":"Arranque y parada de motores de  baja tension",
    "MOTOR DE BOMBA_NEUMATICO":"Arranque y parada de motores de  baja tension",
    "MOTOR DE BOMBA_MT":"Arranque y parada de motores de media tension",          
    "COMPRESOR":"Arranque y parada de motores de  media tension",
    # ===== VERIFICAR =====
    "SALIDA":"Maniobra de tableros de distribución de servicios auxiliares ACS",
    "TABLERO":"Maniobra de tableros de distribución de servicios auxiliares ACS",

    # ===== TEXTO POR DEFECTO =====
    # Se usa cuando no se encuentra ni Tipo_Clase ni Tipo
    "_DEFAULT": "No se encuentra procedimiento, consulte manual del equipo""                                                                           ",
}


def obtener_texto_procedimiento(tipo: str, clase: str = None) -> str:
    """
    Obtiene el texto del procedimiento según Tipo y Clase.
    
    Args:
        tipo: Tipo del equipo (ej: "Motor", "Bomba")
        clase: Clase del equipo (ej: "BT", "MT") - puede ser None o vacío
    
    Returns:
        str: Texto del procedimiento correspondiente
    
    Ejemplos:
        obtener_texto_procedimiento("Motor", "BT") 
        → "Arranque y Parada de motores de BT"
        
        obtener_texto_procedimiento("Motor", None)
        → "Arranque y Parada de motores"
        
        obtener_texto_procedimiento("EquipoRaro", "X")
        → "Arranque y Parada de equipos" (default)
    """
    # Limpiar valores
    tipo = str(tipo).strip() if tipo else ""
    clase = str(clase).strip() if clase else ""
    
    # Ignorar valores inválidos
    if clase.lower() in ["", "nan", "none", "0"]:
        clase = ""
    
    if tipo.lower() in ["", "nan", "none", "0"]:
        return TEXTOS_PROCEDIMIENTO.get("_DEFAULT", "Arranque y Parada de equipos")
    
    # 1. Buscar combinación Tipo_Clase
    if clase:
        clave_combinada = f"{tipo}_{clase}"
        if clave_combinada in TEXTOS_PROCEDIMIENTO:
            return TEXTOS_PROCEDIMIENTO[clave_combinada]
    
    # 2. Buscar solo Tipo
    if tipo in TEXTOS_PROCEDIMIENTO:
        return TEXTOS_PROCEDIMIENTO[tipo]
    
    # 3. Retornar default
    return TEXTOS_PROCEDIMIENTO.get("_DEFAULT", "Arranque y Parada de equipos")
