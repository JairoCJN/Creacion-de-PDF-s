# =====================================
#     planta.py  — VERSIÓN CORREGIDA
#     Con soporte para imágenes por defecto
# =====================================

import os

# --------------------------------------------------------------
# COMPATIBILIDAD CON reportes.py
# --------------------------------------------------------------
CARPETAS_PLANTA_USADAS = set()

# Extensiones de imagen válidas
EXTENSIONES_IMAGEN = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp'}


def _tiene_imagenes(ruta_carpeta: str) -> bool:
    """
    Verifica si una carpeta contiene al menos una imagen.
    """
    if not os.path.isdir(ruta_carpeta):
        return False
    
    for archivo in os.listdir(ruta_carpeta):
        ext = os.path.splitext(archivo)[1].lower()
        if ext in EXTENSIONES_IMAGEN:
            return True
    return False


def construir_indice_planta(ruta_base_planta: str) -> dict:
    """
    Construye un índice:
        TAG -> ruta de carpeta correspondiente en planta.

    Estructura esperada:
        D:\...\IMAGENES_EN_PLANTA\
            U_XX_PLANTA\
                TAG1\
                TAG2\

    Retorna:
        dict: {tag_normalizado: ruta_carpeta}
    """
    indice = {}

    if not ruta_base_planta or not os.path.isdir(ruta_base_planta):
        print(f"[PLANTA] ⚠️ Carpeta base inválida o no existe: {ruta_base_planta}")
        return indice

    print(f"[PLANTA] Construyendo índice desde: {ruta_base_planta}")

    # Nivel 1: carpetas U_xxx_PLANTA
    for carpeta_nivel1 in os.listdir(ruta_base_planta):
        ruta_u = os.path.join(ruta_base_planta, carpeta_nivel1)

        if not os.path.isdir(ruta_u):
            continue

        # Nivel 2: carpetas TAG
        for carpeta_tag in os.listdir(ruta_u):
            ruta_tag = os.path.join(ruta_u, carpeta_tag)

            if not os.path.isdir(ruta_tag):
                continue

            # Normalizar TAG: mayúsculas, sin espacios
            tag_norm = normalizar_tag(carpeta_tag)
            
            # Guardar en índice (solo la ruta, como string)
            indice[tag_norm] = ruta_tag

    print(f"[PLANTA] ✅ Total carpetas TAG indexadas: {len(indice)}")
    
    # Debug: mostrar primeras 5 entradas
    if indice:
        print(f"[PLANTA] 🔍 Muestra del índice (primeras 5):")
        for i, (k, v) in enumerate(list(indice.items())[:5]):
            print(f"         {i+1}. '{k}' → {os.path.basename(v)}")
    
    return indice


def normalizar_tag(tag: str) -> str:
    """
    Normaliza un TAG para búsqueda consistente.
    
    Transformaciones:
    - Convertir a mayúsculas
    - Eliminar espacios
    - Reemplazar / por -
    - Reemplazar \\ por -
    
    Args:
        tag: TAG original
    
    Returns:
        TAG normalizado
    """
    if not tag:
        return ""
    
    resultado = tag.strip().upper()
    resultado = resultado.replace(" ", "")
    resultado = resultado.replace("/", "-")
    resultado = resultado.replace("\\", "-")
    
    return resultado


def carpeta_imagenes_planta_por_tag(tag: str):
    """
    Busca la carpeta de imágenes de planta para un TAG dado.
    
    Args:
        tag: TAG del equipo (ej: "BOM-001")
    
    Returns:
        tuple: (ruta_carpeta, carpeta_encontrada, hay_imagenes)
            - ruta_carpeta (str): Ruta a la carpeta o ""
            - carpeta_encontrada (bool): True si se encontró la carpeta
            - hay_imagenes (bool): True si la carpeta tiene imágenes
    """
    if not tag:
        return "", False, False

    tag_norm = normalizar_tag(tag)

    # Importar el índice desde config
    try:
        from config import PLANTA_INDEX
    except ImportError:
        print("  ⚠️ No se pudo importar PLANTA_INDEX desde config")
        return "", False, False
    
    if PLANTA_INDEX is None or len(PLANTA_INDEX) == 0:
        print("  ⚠️ PLANTA_INDEX está vacío o es None")
        return "", False, False

    # Buscar en el índice
    ruta = PLANTA_INDEX.get(tag_norm, "")

    if ruta:
        CARPETAS_PLANTA_USADAS.add(ruta)
        hay_imgs = _tiene_imagenes(ruta)
        return ruta, True, hay_imgs
    else:
        # 🔍 DEBUG: Buscar coincidencias parciales para diagnosticar
        _debug_buscar_similares(tag_norm, PLANTA_INDEX)
        return "", False, False


def _debug_buscar_similares(tag_buscado: str, indice: dict, max_mostrar: int = 3):
    """
    Función de debug para encontrar TAGs similares cuando no hay coincidencia exacta.
    """
    if not indice:
        return
    
    # Buscar coincidencias parciales
    similares = []
    for tag_idx in indice.keys():
        # Coincidencia parcial en cualquier dirección
        if tag_buscado in tag_idx or tag_idx in tag_buscado:
            similares.append(tag_idx)
        # Coincidencia por prefijo común
        elif len(tag_buscado) >= 5 and len(tag_idx) >= 5 and tag_buscado[:5] == tag_idx[:5]:
            similares.append(tag_idx)
    
    if similares:
        print(f"  🔍 TAG '{tag_buscado}' no encontrado exacto. Similares: {similares[:max_mostrar]}")
    else:
        # Mostrar muestra del índice para comparar formato
        muestra = list(indice.keys())[:max_mostrar]
        print(f"  🔍 TAG '{tag_buscado}' no encontrado. Formato en índice: {muestra}")


def obtener_todas_imagenes_planta(tag: str) -> list:
    """
    Obtiene todas las imágenes de la carpeta de planta para un TAG.
    
    Args:
        tag: TAG del equipo
    
    Returns:
        list: Lista de rutas completas a las imágenes, o lista vacía
    """
    ruta_carpeta, encontrada, _ = carpeta_imagenes_planta_por_tag(tag)
    
    if not encontrada or not ruta_carpeta:
        return []
    
    imagenes = []
    for archivo in os.listdir(ruta_carpeta):
        ext = os.path.splitext(archivo)[1].lower()
        if ext in EXTENSIONES_IMAGEN:
            imagenes.append(os.path.join(ruta_carpeta, archivo))
    
    return sorted(imagenes)  # Ordenar alfabéticamente


# =====================================
#     IMÁGENES POR DEFECTO
# =====================================

def obtener_imagen_por_defecto(tipo: str, clase: str, es_planta: bool = False) -> str:
    """
    Obtiene la ruta de la imagen por defecto según Tipo y Clase.
    
    Lógica de búsqueda:
    1. Si hay Tipo Y Clase → buscar en carpeta "Tipo_Clase"
    2. Si solo hay Tipo → buscar en carpeta "Tipo"
    3. Si solo hay Clase → buscar en carpeta "Clase"
    4. Si no encuentra → retornar imagen genérica
    
    Para PLANTA: busca primero carpeta "planta/", luego archivo "planta.jpg"
    Para SALA ELÉCTRICA: busca archivo "sala_electrica.jpg"
    
    Args:
        tipo: Valor de la columna Tipo (ej: "Bomba")
        clase: Valor de la columna Clase (ej: "Centrifuga")
        es_planta: True para imagen de planta, False para sala eléctrica
    
    Returns:
        str: Ruta a la imagen/carpeta por defecto o imagen genérica
    """
    from config import (
        CARPETA_IMAGENES_DEFECTO,
        NOMBRE_IMG_DEFECTO_SALA,
        NOMBRE_IMG_DEFECTO_PLANTA,
        RUTA_IMAGEN_DEFECTO_GENERICA
    )
    
    # Debug inicial
    tipo_img = "PLANTA" if es_planta else "SALA ELÉCTRICA"
    print(f"  🔍 [DEBUG] obtener_imagen_por_defecto({tipo_img})")
    print(f"     Tipo recibido: {repr(tipo)}")
    print(f"     Clase recibida: {repr(clase)}")
    print(f"     Carpeta base: {CARPETA_IMAGENES_DEFECTO}")
    
    # Verificar que la carpeta base existe
    if not os.path.isdir(CARPETA_IMAGENES_DEFECTO):
        print(f"  ❌ ERROR: La carpeta base NO EXISTE: {CARPETA_IMAGENES_DEFECTO}")
        return RUTA_IMAGEN_DEFECTO_GENERICA
    
    # Limpiar valores y convertir a MAYÚSCULAS para coincidir con nombres de carpetas
    tipo_limpio = tipo.strip().upper() if tipo else ""
    clase_limpia = clase.strip().upper() if clase else ""
    
    print(f"     Tipo limpio (UPPER): {repr(tipo_limpio)}")
    print(f"     Clase limpia (UPPER): {repr(clase_limpia)}")
    
    # Si no hay tipo NI clase, retornar genérica
    if not tipo_limpio and not clase_limpia:
        print(f"  ⚠️ Sin Tipo ni Clase definidos, usando imagen genérica")
        return RUTA_IMAGEN_DEFECTO_GENERICA
    
    # Función auxiliar para buscar imagen en una carpeta base
    def buscar_en_carpeta(carpeta_base: str) -> str:
        """
        Busca la imagen por defecto en una carpeta.
        Para planta: primero carpeta 'planta/', luego 'planta.jpg'
        Para sala: archivo 'sala_electrica.jpg'
        """
        if not os.path.isdir(carpeta_base):
            return ""
        
        if es_planta:
            # Primero buscar carpeta "planta/"
            ruta_carpeta_planta = os.path.join(carpeta_base, "planta")
            if os.path.isdir(ruta_carpeta_planta):
                # Verificar que tenga al menos una imagen
                tiene_imgs = any(
                    f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif'))
                    for f in os.listdir(ruta_carpeta_planta)
                )
                if tiene_imgs:
                    print(f"  ✅ Carpeta planta/ encontrada: {ruta_carpeta_planta}")
                    return ruta_carpeta_planta  # Retornar carpeta
            
            # Si no hay carpeta, buscar archivo planta.jpg
            ruta_archivo = os.path.join(carpeta_base, NOMBRE_IMG_DEFECTO_PLANTA)
            if os.path.isfile(ruta_archivo):
                print(f"  ✅ Archivo planta.jpg encontrado: {ruta_archivo}")
                return ruta_archivo
        else:
            # Sala eléctrica: buscar archivo sala_electrica.jpg
            ruta_archivo = os.path.join(carpeta_base, NOMBRE_IMG_DEFECTO_SALA)
            if os.path.isfile(ruta_archivo):
                print(f"  ✅ Archivo sala_electrica.jpg encontrado: {ruta_archivo}")
                return ruta_archivo
        
        return ""
    
    # Lista de carpetas a probar en orden de prioridad
    carpetas_a_probar = []
    
    if tipo_limpio and clase_limpia:
        carpetas_a_probar.append(f"{tipo_limpio}_{clase_limpia}")
    if tipo_limpio:
        carpetas_a_probar.append(tipo_limpio)
    if clase_limpia:
        carpetas_a_probar.append(clase_limpia)
    
    # Probar cada carpeta
    for nombre_carpeta in carpetas_a_probar:
        ruta_carpeta = os.path.join(CARPETA_IMAGENES_DEFECTO, nombre_carpeta)
        print(f"     Probando carpeta: {nombre_carpeta}/")
        
        resultado = buscar_en_carpeta(ruta_carpeta)
        if resultado:
            return resultado
        else:
            print(f"     🔍 No encontrado en: {nombre_carpeta}/")
    
    # Listar carpetas disponibles para ayudar a diagnosticar
    print(f"  📂 Carpetas disponibles en {CARPETA_IMAGENES_DEFECTO}:")
    try:
        carpetas = [d for d in os.listdir(CARPETA_IMAGENES_DEFECTO) 
                   if os.path.isdir(os.path.join(CARPETA_IMAGENES_DEFECTO, d))]
        for c in carpetas[:10]:
            print(f"     - {c}")
        if len(carpetas) > 10:
            print(f"     ... y {len(carpetas) - 10} más")
    except Exception as e:
        print(f"     Error listando carpetas: {e}")
    
    # Si nada funciona, retornar genérica
    print(f"  ⚠️ No se encontró imagen por defecto para Tipo='{tipo_limpio}', Clase='{clase_limpia}'")
    print(f"  ⚠️ Usando imagen genérica: {RUTA_IMAGEN_DEFECTO_GENERICA}")
    return RUTA_IMAGEN_DEFECTO_GENERICA


def hay_elementos_planta(valv_neumaticas: str, valv_hidraulicas: str, boton_emergencia: str) -> bool:
    """
    Determina si hay elementos de planta definidos.
    
    Args:
        valv_neumaticas: Valor de válvulas neumáticas
        valv_hidraulicas: Valor de válvulas hidráulicas
        boton_emergencia: Valor de botón de emergencia
    
    Returns:
        bool: True si hay al menos un elemento de planta
    """
    tiene_neumaticas = valv_neumaticas and str(valv_neumaticas).strip()
    tiene_hidraulicas = valv_hidraulicas and str(valv_hidraulicas).strip()
    tiene_boton = boton_emergencia and str(boton_emergencia).strip()
    
    return bool(tiene_neumaticas or tiene_hidraulicas or tiene_boton)