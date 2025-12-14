from reportlab.platypus import SimpleDocTemplate, PageBreak, Table
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle

# Importación de funciones auxiliares
from ficha_config import registrar_fuentes
from ficha_helpers import _to_int_safe
from ficha_estilos import crear_estilos
from ficha_cabeceras import crear_cabeceras
from ficha_imagenes import crear_tabla_imagenes
from ficha_procedimiento import crear_tabla_procedimiento_modular
from ficha_secuencias import crear_tabla_secuencia_bloqueo, crear_tabla_reestablecimiento


def validar_elementos(elementos_electricos, elementos_planta, tag=""):
    """
    Valida que los elementos tengan la estructura correcta.
    
    Args:
        elementos_electricos: Debe ser una lista de diccionarios
        elementos_planta: Debe ser una lista de diccionarios
        tag: TAG del equipo (para mensajes de error)
    
    Returns:
        tuple: (elementos_electricos_validos, elementos_planta_validos)
    """
    # Validar elementos_electricos
    if not isinstance(elementos_electricos, list):
        print(f"⚠️ TAG '{tag}': elementos_electricos no es una lista. Tipo: {type(elementos_electricos)}")
        print(f"   Valor recibido: {elementos_electricos}")
        elementos_electricos = []
    
    # Validar elementos_planta
    if not isinstance(elementos_planta, list):
        print(f"⚠️ TAG '{tag}': elementos_planta no es una lista. Tipo: {type(elementos_planta)}")
        print(f"   Valor recibido: {elementos_planta}")
        elementos_planta = []
    
    # Validar estructura de cada elemento eléctrico
    elementos_electricos_validos = []
    for i, elem in enumerate(elementos_electricos):
        if not isinstance(elem, dict):
            print(f"⚠️ TAG '{tag}': Elemento eléctrico [{i}] no es un dict: {elem}")
            continue
        
        # Verificar campos requeridos
        if 'cantidad' not in elem:
            elem['cantidad'] = 1
        if 'tipo' not in elem:
            elem['tipo'] = 'Elemento'
        if 'nombre' not in elem:
            elem['nombre'] = f'Elemento {i+1}'
        
        elementos_electricos_validos.append(elem)
    
    # Validar estructura de cada elemento de planta
    elementos_planta_validos = []
    for i, elem in enumerate(elementos_planta):
        if not isinstance(elem, dict):
            print(f"⚠️ TAG '{tag}': Elemento planta [{i}] no es un dict: {elem}")
            continue
        
        # Verificar campos requeridos
        if 'cantidad' not in elem:
            elem['cantidad'] = 1
        if 'tipo' not in elem:
            elem['tipo'] = 'Fluido'
        if 'nombre' not in elem:
            elem['nombre'] = f'Elemento {i+1}'
        if 'acc2_text' not in elem:
            elem['acc2_text'] = 'Bloquear elemento'
        if 'verificacion' not in elem:
            elem['verificacion'] = 'Verificar bloqueo'
        
        elementos_planta_validos.append(elem)
    
    return elementos_electricos_validos, elementos_planta_validos


def generar_ficha_bloqueo(
    pdf_filename,
    elementos_electricos,
    elementos_planta,
    ubicacion_sala_electrica,
    ubicacion_planta,
    ubicacion,
    area,
    elaboracion,
    equipo,
    identificacion,
    empresa,
    ruta_imagen_izq,
    ruta_imagen_der_sup,
    actualizacion,
    puntos_bloqueo,
    tipo=None,
    clase=None
):
    """
    Genera una ficha de bloqueo en formato PDF.
    
    Parámetros:
    -----------
    pdf_filename : str
        Nombre del archivo PDF a generar.
    
    elementos_electricos : list
        Lista de diccionarios con elementos eléctricos a incluir en la ficha.
        Estructura esperada:
        [
            {
                'cantidad': 1,
                'tipo': 'Selector',
                'nombre': 'ABC-123',
                'descripcion': 'Descripción del selector'
            },
            {
                'cantidad': 1,
                'tipo': 'Palanca',
                'nombre': 'PAL-001',
                'descripcion': 'Descripción de la palanca'
            }
        ]
    
    elementos_planta : list
        Lista de diccionarios con elementos de planta a incluir.
        Estructura esperada:
        [
            {
                'cantidad': 1,
                'tipo': 'Neumático',
                'nombre': 'VN-001',
                'acc2_text': 'Bloquear las válvulas neumáticas...',
                'verificacion': 'Verificar que las válvulas estén cerradas'
            },
            {
                'cantidad': 1,
                'tipo': 'Hidráulico',
                'nombre': 'VH-002',
                'acc2_text': 'Bloquear las válvulas hidráulicas...',
                'verificacion': 'Verificar presión en cero'
            }
        ]
    
    ubicacion_sala_electrica : str
        Ubicación de la sala eléctrica (código CCM, por ejemplo).
    
    ubicacion_planta : str
        Ubicación en la planta.
    
    ubicacion : str
        Información general de la ubicación completa.
    
    area : str
        Área asociada al equipo.
    
    elaboracion : str
        Fecha de elaboración del documento (formato: YYYY-MM-DD).
    
    equipo : str
        Nombre del equipo relacionado con el bloqueo.
    
    identificacion : str
        Identificación del equipo (TAG).
    
    empresa : str
        Empresa responsable del bloqueo.
    
    ruta_imagen_izq : str
        Ruta de la imagen izquierda (sala eléctrica).
    
    ruta_imagen_der_sup : str
        Ruta de la imagen derecha (planta) o carpeta con imágenes.
    
    actualizacion : str
        Fecha de la última actualización del documento (formato: YYYY-MM-DD).
    
    puntos_bloqueo : str o int
        Número de puntos de bloqueo (puede ser string "3" o int 3).
    
    tipo : str, opcional
        Tipo del equipo (ej: "Motor", "Bomba"). Se usa para texto de procedimiento.
    
    clase : str, opcional
        Clase del equipo (ej: "BT", "MT"). Se usa para texto de procedimiento.
    
    Raises:
    -------
    ValueError
        Si los elementos no tienen la estructura correcta.
    FileNotFoundError
        Si las rutas de imágenes no existen.
    Exception
        Cualquier otro error durante la generación del PDF.
    
    Examples:
    ---------
    >>> elementos_elec = [
    ...     {'cantidad': 1, 'tipo': 'Selector', 'nombre': 'SEL-001'}
    ... ]
    >>> elementos_pl = [
    ...     {'cantidad': 1, 'tipo': 'Neumático', 'nombre': 'VN-001',
    ...      'acc2_text': 'Bloquear válvula', 'verificacion': 'Verificar cierre'}
    ... ]
    >>> generar_ficha_bloqueo(
    ...     pdf_filename='ficha.pdf',
    ...     elementos_electricos=elementos_elec,
    ...     elementos_planta=elementos_pl,
    ...     ubicacion_sala_electrica='CCM-001',
    ...     ubicacion_planta='Planta Norte',
    ...     ubicacion='SE Principal - CCM 001',
    ...     area='Producción',
    ...     elaboracion='2024-01-15',
    ...     equipo='Bomba Principal',
    ...     identificacion='26G-001A',
    ...     empresa='REPSOL',
    ...     ruta_imagen_izq='img/sala.jpg',
    ...     ruta_imagen_der_sup='img/planta',
    ...     actualizacion='2024-01-20',
    ...     puntos_bloqueo='Punto 1, Punto 2',
    ...     tipo='Motor',
    ...     clase='BT'
    ... )
    """
    
    # ===================================================
    # VALIDACIÓN DE ENTRADA
    # ===================================================
    
    print(f"\n{'='*70}")
    print(f"🔧 Generando ficha de bloqueo: {identificacion}")
    print(f"{'='*70}")
    
    # Validar y corregir estructura de elementos
    elementos_electricos, elementos_planta = validar_elementos(
        elementos_electricos, 
        elementos_planta, 
        tag=identificacion
    )
    
    # Mostrar resumen de elementos
    print(f"📋 Elementos eléctricos: {len(elementos_electricos)}")
    for elem in elementos_electricos:
        print(f"   - {elem.get('tipo', 'N/A')}: {elem.get('nombre', 'N/A')}")
    
    print(f"🏭 Elementos planta: {len(elementos_planta)}")
    for elem in elementos_planta:
        print(f"   - {elem.get('tipo', 'N/A')}: {elem.get('nombre', 'N/A')}")
    
    # Mostrar tipo y clase
    if tipo or clase:
        print(f"🏷️  Tipo: {tipo or 'N/A'}, Clase: {clase or 'N/A'}")
    
    # ===================================================
    # CONFIGURACIÓN DEL DOCUMENTO
    # ===================================================
    
    # Registrar fuentes personalizadas
    try:
        registrar_fuentes()
    except Exception as e:
        print(f"⚠️ Advertencia: No se pudieron registrar fuentes personalizadas: {e}")
    
    # Definir márgenes y tamaño de página
    MARGIN = 15 * mm
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
    )

    page_w, _ = A4
    ancho_util = page_w - 2 * MARGIN
    col_w = ancho_util / 3.0  # Dividir el ancho disponible en tres columnas

    # ===================================================
    # CREAR ESTILOS
    # ===================================================
    
    try:
        estilos = crear_estilos()
    except Exception as e:
        print(f"❌ Error al crear estilos: {e}")
        raise

    # ===================================================
    # CREAR CABECERAS
    # ===================================================
    
    try:
        tabla_cabecera_p1, tabla_cabecera_sin_imgs = crear_cabeceras(
            area=area,
            elaboracion=elaboracion,
            equipo=equipo,
            ubicacion=ubicacion,
            identificacion=identificacion,
            empresa=empresa,
            actualizacion=actualizacion,
            puntos_bloqueo=puntos_bloqueo,
            ancho_util=ancho_util,
            col_w=col_w,
            estilos=estilos
        )
        print("✅ Cabeceras creadas")
    except Exception as e:
        print(f"❌ Error al crear cabeceras: {e}")
        raise

    # ===================================================
    # CREAR TABLA DE IMÁGENES
    # ===================================================
    
    try:
        tabla_imagenes = crear_tabla_imagenes(
            ruta_imagen_izq=ruta_imagen_izq,
            ruta_imagen_der_sup=ruta_imagen_der_sup,
            ancho_util=ancho_util
        )
        print("✅ Tabla de imágenes creada")
    except Exception as e:
        print(f"⚠️ Advertencia al crear tabla de imágenes: {e}")
        # Crear tabla vacía si falla
        from reportlab.platypus import Paragraph
        tabla_imagenes = Table([[Paragraph("<i>Imágenes no disponibles</i>", estilos["normal"])]])

    # ===================================================
    # CREAR TABLA DE PROCEDIMIENTO
    # ===================================================
    
    try:
        tabla_proc = crear_tabla_procedimiento_modular(
            elementos_electricos=elementos_electricos,
            elementos_planta=elementos_planta,
            ubicacion_sala_electrica=ubicacion_sala_electrica,
            ubicacion_planta=ubicacion_planta,
            ancho_util=ancho_util,
            estilos=estilos
        )
        print("✅ Tabla de procedimiento creada")
    except Exception as e:
        print(f"❌ Error al crear tabla de procedimiento: {e}")
        import traceback
        traceback.print_exc()
        raise

    # ===================================================
    # CREAR TABLAS DE SECUENCIA
    # ===================================================
    
    try:
        tabla_secuencia, col_widths_seq = crear_tabla_secuencia_bloqueo(
            ancho_util=ancho_util,
            estilos=estilos,
            tipo=tipo,
            clase=clase
        )
        print("✅ Tabla de secuencia de bloqueo creada")
    except Exception as e:
        print(f"❌ Error al crear tabla de secuencia: {e}")
        raise
    
    try:
        tabla_reest = crear_tabla_reestablecimiento(
            col_widths=col_widths_seq,
            estilos=estilos
        )
        print("✅ Tabla de reestablecimiento creada")
    except Exception as e:
        print(f"❌ Error al crear tabla de reestablecimiento: {e}")
        raise

    # ===================================================
    # CONSTRUIR DOCUMENTO
    # ===================================================
    
    story = [
        tabla_cabecera_p1,
        tabla_imagenes,
        tabla_proc,
        PageBreak(),  # Salto de página
        tabla_cabecera_sin_imgs,
        tabla_secuencia,
        tabla_reest
    ]

    # ===================================================
    # GENERAR PDF
    # ===================================================
    
    try:
        doc.build(story)
        print(f"✅ PDF generado correctamente: {pdf_filename}")
        print(f"{'='*70}\n")
        return True
    except Exception as e:
        print(f"❌ Error al generar PDF: {e}")
        import traceback
        traceback.print_exc()
        raise


# ===================================================
# FUNCIÓN DE PRUEBA
# ===================================================

def test_generar_ficha_bloqueo():
    """
    Función de prueba para verificar que generar_ficha_bloqueo funciona correctamente.
    """
    print("\n" + "="*70)
    print("🧪 EJECUTANDO PRUEBA DE generar_ficha_bloqueo")
    print("="*70)
    
    # Datos de prueba
    elementos_electricos_test = [
        {
            'cantidad': 1,
            'tipo': 'Selector',
            'nombre': 'SEL-TEST-001',
            'descripcion': 'Selector de prueba'
        },
        {
            'cantidad': 1,
            'tipo': 'Palanca',
            'nombre': 'PAL-TEST-001',
            'descripcion': 'Palanca de prueba'
        }
    ]
    
    elementos_planta_test = [
        {
            'cantidad': 1,
            'tipo': 'Neumático',
            'nombre': 'VN-TEST-001',
            'acc2_text': 'Bloquear las válvulas neumáticas de aspiración y descarga',
            'verificacion': 'Verificar que las válvulas estén cerradas y bloqueadas'
        }
    ]
    
    try:
        generar_ficha_bloqueo(
            pdf_filename='test_ficha.pdf',
            elementos_electricos=elementos_electricos_test,
            elementos_planta=elementos_planta_test,
            ubicacion_sala_electrica='CCM-TEST-001',
            ubicacion_planta='Planta de Prueba',
            ubicacion='SE Test - CCM TEST 001',
            area='Testing',
            elaboracion='2024-01-15',
            equipo='Equipo de Prueba',
            identificacion='TEST-001',
            empresa='REPSOL TEST',
            ruta_imagen_izq='',
            ruta_imagen_der_sup='',
            actualizacion='2024-01-20',
            puntos_bloqueo='Punto de prueba 1, Punto de prueba 2',
            tipo='Motor',
            clase='BT'
        )
        print("\n✅ PRUEBA EXITOSA")
    except Exception as e:
        print(f"\n❌ PRUEBA FALLIDA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    """
    Ejecutar prueba si se ejecuta este archivo directamente.
    """
    test_generar_ficha_bloqueo()
