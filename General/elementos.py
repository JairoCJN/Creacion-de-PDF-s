# elementos.py - Construcción de elementos para fichas de bloqueo
# ===============================================================

from config_elementos import (
    ELEMENTOS_CONFIG,
    TIPO_ELECTRICO,
    TIPO_PLANTA,
)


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


def _procesar_cantidad_nombre(valor, config: dict) -> tuple:
    """
    Procesa el valor de un elemento y retorna cantidad y nombre.
    
    Args:
        valor: Valor de la columna
        config: Configuración del elemento
    
    Returns:
        tuple: (cantidad, nombre)
    """
    if not _es_valor_valido(valor):
        return 0, ""
    
    valor_str = str(valor).strip()
    
    if config.get("genera_nombre", False):
        # Generar nombres automáticos (V1, V2, V3...)
        try:
            cantidad = int(float(valor_str))
            prefijo = config.get("prefijo_nombre", "E")
            nombres = ", ".join([f"{prefijo}{i}" for i in range(1, cantidad + 1)])
            return cantidad, nombres
        except ValueError:
            # No es un número, usar el valor como nombre
            return 1, valor_str
    else:
        # Usar el valor directo como nombre
        return 1, valor_str


def construir_elementos_para_ficha(valores_elementos: dict) -> tuple:
    """
    Construye las listas de elementos en el formato que espera crear_tabla_procedimiento_modular.
    
    La numeración de elementos eléctricos es CONTINUA:
    - Selector: 2, Palanca: 1 → Selector: I1, I2 / Palanca: I3
    
    Args:
        valores_elementos: Diccionario con {clave_elemento: valor_del_excel}
            Ejemplo: {
                "selector": "2",
                "palanca": "1",
                "interruptor": "0",
                "valvulas_neumaticas": "2",
                "valvulas_hidraulicas": "",
                "boton_emergencia": "BE-001"
            }
    
    Returns:
        tuple: (elementos_electricos, elementos_planta)
            - elementos_electricos: Lista de dicts
            - elementos_planta: Lista de dicts
    """
    elementos_electricos = []
    elementos_planta = []
    
    # ===== PROCESAR ELEMENTOS ELÉCTRICOS CON NUMERACIÓN CONTINUA =====
    
    # Obtener elementos eléctricos ordenados por "orden"
    elementos_elec_config = [
        (clave, config) 
        for clave, config in ELEMENTOS_CONFIG.items() 
        if config["tipo"] == TIPO_ELECTRICO
    ]
    elementos_elec_config.sort(key=lambda x: x[1].get("orden", 99))
    
    contador_i = 1  # Contador continuo para I1, I2, I3...
    
    for clave, config in elementos_elec_config:
        valor = valores_elementos.get(clave, "")
        
        if not _es_valor_valido(valor):
            continue
        
        # Obtener cantidad
        try:
            cantidad = int(float(str(valor).strip()))
        except ValueError:
            cantidad = 1  # Si no es número, asumir 1
        
        if cantidad <= 0:
            continue
        
        # Generar nombres con numeración continua
        prefijo = config.get("prefijo_nombre", "I")
        nombres = ", ".join([f"{prefijo}{i}" for i in range(contador_i, contador_i + cantidad)])
        
        # Actualizar contador para el próximo elemento
        contador_i += cantidad
        
        descripcion_formato = config.get("descripcion_formato", "{nombre}")
        descripcion = descripcion_formato.format(nombre=nombres)
        
        elementos_electricos.append({
            'cantidad': cantidad,
            'tipo': clave.replace("_", " ").title(),
            'nombre': nombres,
            'descripcion': descripcion
        })
    
    # ===== PROCESAR ELEMENTOS DE PLANTA =====
    
    elementos_planta_pendientes = []
    
    for clave, config in ELEMENTOS_CONFIG.items():
        if config["tipo"] != TIPO_PLANTA:
            continue
            
        valor = valores_elementos.get(clave, "")
        
        if not _es_valor_valido(valor):
            continue
        
        cantidad, nombre = _procesar_cantidad_nombre(valor, config)
        
        if cantidad == 0:
            continue
        
        elementos_planta_pendientes.append({
            'clave': clave,
            'config': config,
            'cantidad': cantidad,
            'nombre': nombre,
            'prioridad': config.get("prioridad", 99)
        })
    
    # Procesar elementos de planta respetando prioridades
    # (si hay neumáticas e hidráulicas, solo usar las de mayor prioridad)
    
    # Separar válvulas (que tienen prioridad) de otros elementos
    valvulas = [e for e in elementos_planta_pendientes if "valvulas" in e['clave']]
    otros = [e for e in elementos_planta_pendientes if "valvulas" not in e['clave']]
    
    # Si hay múltiples tipos de válvulas, usar solo la de mayor prioridad (menor número)
    if len(valvulas) > 1:
        valvulas.sort(key=lambda x: x['prioridad'])
        valvula_elegida = valvulas[0]
        print(f"  ⚠️ Múltiples tipos de válvulas detectadas. Usando: {valvula_elegida['config'].get('tipo_elemento', 'Válvula')}")
        valvulas = [valvula_elegida]
    
    # Agregar válvulas seleccionadas
    for elem in valvulas:
        config = elem['config']
        elementos_planta.append({
            'cantidad': elem['cantidad'],
            'tipo': config.get("tipo_elemento", "Elemento"),
            'nombre': elem['nombre'],
            'acc2_text': config.get("acc2_text", "Bloquear elemento"),
            'verificacion': config.get("verificacion", "Verificar bloqueo")
        })
    
    # Agregar otros elementos de planta
    for elem in otros:
        config = elem['config']
        elementos_planta.append({
            'cantidad': elem['cantidad'],
            'tipo': config.get("tipo_elemento", "Elemento"),
            'nombre': elem['nombre'],
            'acc2_text': config.get("acc2_text", "Bloquear elemento"),
            'verificacion': config.get("verificacion", "Verificar bloqueo")
        })
    
    return elementos_electricos, elementos_planta


def calcular_puntos_bloqueo(elementos_electricos: list, elementos_planta: list) -> int:
    """
    Calcula el total de puntos de bloqueo.
    
    Args:
        elementos_electricos: Lista de elementos eléctricos
        elementos_planta: Lista de elementos de planta
    
    Returns:
        int: Total de puntos de bloqueo
    """
    total_puntos = 0
    
    for elem in elementos_electricos:
        total_puntos += elem.get('cantidad', 1)
    
    for elem in elementos_planta:
        total_puntos += elem.get('cantidad', 1)
    
    return total_puntos


def hay_elementos_planta(valores_elementos: dict) -> bool:
    """
    Verifica si hay elementos de planta válidos.
    
    Args:
        valores_elementos: Diccionario con {clave_elemento: valor}
    
    Returns:
        bool: True si hay al menos un elemento de planta válido
    """
    for clave, config in ELEMENTOS_CONFIG.items():
        if config["tipo"] == TIPO_PLANTA:
            valor = valores_elementos.get(clave, "")
            if _es_valor_valido(valor):
                return True
    return False


# ===== COMPATIBILIDAD CON VERSIÓN ANTERIOR =====
# Estas funciones mantienen la firma anterior para no romper código existente

def construir_elementos_para_ficha_legacy(
    selector, 
    palanca, 
    interruptor, 
    valv_neumaticas, 
    valv_hidraulicas, 
    boton_emergencia
) -> tuple:
    """
    Versión legacy que acepta parámetros individuales.
    Convierte a la nueva estructura y llama a la función principal.
    """
    valores = {
        "selector": selector,
        "palanca": palanca,
        "interruptor": interruptor,
        "valvulas_neumaticas": valv_neumaticas,
        "valvulas_hidraulicas": valv_hidraulicas,
        "boton_emergencia": boton_emergencia,
    }
    return construir_elementos_para_ficha(valores)


def hay_elementos_planta_legacy(valv_neumaticas, valv_hidraulicas, boton_emergencia) -> bool:
    """
    Versión legacy que acepta parámetros individuales.
    """
    valores = {
        "valvulas_neumaticas": valv_neumaticas,
        "valvulas_hidraulicas": valv_hidraulicas,
        "boton_emergencia": boton_emergencia,
    }
    return hay_elementos_planta(valores)
