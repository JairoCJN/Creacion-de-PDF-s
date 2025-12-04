from reportlab.platypus import Table, Paragraph, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm


def versiones(num, letra="I"):
    """
    Genera una cadena de versiones según el número dado.
    
    Args:
        num: Número de versiones a generar
        letra: Tipo de versión ("I" para eléctricos, "V" para neumático/hidráulico)
    
    Returns:
        str: Cadena con versiones separadas por comas
    
    Ejemplos:
        versiones(3, "I") -> "I1, I2, I3"
        versiones(2, "V") -> "V1, V2"
    """
    if num <= 0:
        return ""
    
    versiones_list = []
    for i in range(1, num + 1):
        versiones_list.append(f"{letra}{i}")
    
    return ", ".join(versiones_list)


def crear_tabla_procedimiento_modular(
    elementos_electricos,      # Lista de dicts con elementos eléctricos (OBLIGATORIO: debe tener al menos 1)
    elementos_planta,          # Lista de dicts con elementos de planta (OPCIONAL: puede estar vacía)
    ubicacion_sala_electrica,  # Ubicación en sala eléctrica (str)
    ubicacion_planta,          # Ubicación en planta (str)
    ancho_util,               # Ancho útil de la página
    estilos,                  # Diccionario con estilos de la ficha
):
    """
    Crea la tabla de procedimiento para la ficha de bloqueo.
    
    REGLAS DE NEGOCIO:
    ------------------
    - SIEMPRE debe haber al menos UN elemento eléctrico (selector, palanca, u otro)
    - Los elementos de planta son OPCIONALES (puede no haber ninguno)
    - Solo puede haber válvulas neumáticas O hidráulicas, nunca ambas
    
    Args:
        elementos_electricos: Lista de diccionarios con estructura:
            [
                {
                    'cantidad': 1,
                    'tipo': 'Selector',
                    'nombre': 'ABC-123',
                    'descripcion': 'Selector ABC-123'
                },
                ...
            ]
            ⚠️ IMPORTANTE: Esta lista NO puede estar vacía
            
        elementos_planta: Lista de diccionarios con estructura:
            [
                {
                    'cantidad': 1,
                    'tipo': 'Neumático',
                    'nombre': 'Válvula X',
                    'acc2_text': 'Bloquear las válvulas...',
                    'verificacion': 'Verificar que...'
                },
                ...
            ]
            ✓ OPCIONAL: Puede ser una lista vacía []
            
        ubicacion_sala_electrica: Código o nombre de la sala eléctrica
        ubicacion_planta: Ubicación en la planta (puede ser vacío si no hay elementos de planta)
        ancho_util: Ancho disponible para la tabla
        estilos: Diccionario con estilos predefinidos
    
    Returns:
        Table: Tabla de ReportLab con el procedimiento
    """
    # Obtener estilos
    st_header = estilos["header"]
    st_proc_cell = estilos["proc_cell"]

    # Configurar anchos de columnas
    col_w_proc = ancho_util / 5.0
    proc_col_widths = [col_w_proc] * 5

    # Título de la tabla
    proc_title = Paragraph("<b>PROCEDIMIENTO</b>", st_header)

    # Headers de las columnas
    h_num = Paragraph("<b>Número</b>", st_header)
    h_tipo = Paragraph("<b>Tipo de Bloqueo</b>", st_header)
    h_ubi = Paragraph("<b>Ubicación</b>", st_header)
    h_acc = Paragraph("<b>Acción</b>", st_header)
    h_ver = Paragraph("<b>Verificación</b>", st_header)

    # ===================================================
    # SECCIÓN 1: ELÉCTRICO
    # ===================================================
    
    # Validar que elementos_electricos sea una lista
    if not isinstance(elementos_electricos, list):
        print(f"⚠️ Advertencia: elementos_electricos no es una lista. Tipo: {type(elementos_electricos)}")
        elementos_electricos = []
    
    # Contar elementos eléctricos
    num_electrico = sum([e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict)])
    
    # Generar conteo de versiones
    conteo_electrico = versiones(num_electrico, letra="I") if num_electrico > 0 else ""

    # Crear celda de número para sección eléctrica
    num1 = Paragraph(
        f"1. Eléctrico<br/>{conteo_electrico}",
        ParagraphStyle("Num1", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
    )

    # Texto de acción y verificación para elementos eléctricos
    # Construir texto dinámico según elementos presentes
    tiene_selector = any(e.get('tipo', '') == 'Selector' for e in elementos_electricos if isinstance(e, dict))
    tiene_palanca = any(e.get('tipo', '') == 'Palanca' for e in elementos_electricos if isinstance(e, dict))
    tiene_interruptor = any(e.get('tipo', '') == 'Interruptor' for e in elementos_electricos if isinstance(e, dict))
    
    # Construir lista de elementos
    elementos_texto = []
    if tiene_selector:
        elementos_texto.append("selector")
    if tiene_palanca:
        elementos_texto.append("palanca")
    if tiene_interruptor:
        elementos_texto.append("interruptor")
    
    if len(elementos_texto) == 0:
        acc1_text = "Bloquear y etiquetar los elementos eléctricos"
    elif len(elementos_texto) == 1:
        acc1_text = f"Bloquear y etiquetar el {elementos_texto[0]}"
    elif len(elementos_texto) == 2:
        acc1_text = f"Bloquear y etiquetar el {elementos_texto[0]} y la {elementos_texto[1]}"
    else:
        # 3 o más elementos
        ultimos_dos = f"{elementos_texto[-2]} y {elementos_texto[-1]}"
        primeros = ", ".join(elementos_texto[:-2])
        acc1_text = f"Bloquear y etiquetar el {primeros}, {ultimos_dos}"
    
    ver1_text = "Verificar la ausencia de energía y el cambio de color del piloto a verde"

    # ===================================================
    # SECCIÓN 2: NEUMÁTICO O HIDRÁULICO (PLANTA)
    # ===================================================
    
    # Validar que elementos_planta sea una lista
    if not isinstance(elementos_planta, list):
        print(f"⚠️ Advertencia: elementos_planta no es una lista. Tipo: {type(elementos_planta)}")
        elementos_planta = []
    
    # Contar elementos de planta
    num_neum_hidra = sum([e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict)])
    
    # Determinar tipo de fluido (SOLO UNO: neumático O hidráulico, o ninguno)
    # También considerar botón de emergencia
    tipo_fluido = ""
    acc2_text = ""
    ver2_text = ""
    
    if num_neum_hidra > 0:
        # Verificar si hay elementos neumáticos
        tiene_neumatico = any(
            e.get('tipo', '') == 'Neumático' 
            for e in elementos_planta 
            if isinstance(e, dict)
        )
        
        # Verificar si hay elementos hidráulicos
        tiene_hidraulico = any(
            e.get('tipo', '') == 'Hidráulico' 
            for e in elementos_planta 
            if isinstance(e, dict)
        )
        
        # Verificar si hay botón de emergencia
        tiene_boton = any(
            e.get('tipo', '') == 'Botón de emergencia' 
            for e in elementos_planta 
            if isinstance(e, dict)
        )
        
        # SOLO puede ser uno de los dos (válvulas)
        if tiene_neumatico:
            tipo_fluido = "Neumático"
            acc2_text = "Bloquear las válvulas neumáticas de aspiración y descarga"
            ver2_text = "Verificar que las válvulas estén cerradas y bloqueadas correctamente"
        elif tiene_hidraulico:
            tipo_fluido = "Hidráulico"
            acc2_text = "Bloquear las válvulas hidráulicas de aspiración y descarga"
            ver2_text = "Verificar presión hidráulica en cero y válvulas bloqueadas"
        elif tiene_boton:
            # Si solo hay botón de emergencia
            tipo_fluido = "Emergencia"
            acc2_text = "Bloquear el botón de emergencia"
            ver2_text = "Verificar que el botón esté bloqueado y no se pueda activar"
        
        # Si hay botón + válvulas, agregar al texto
        if tiene_boton and (tiene_neumatico or tiene_hidraulico):
            acc2_text += " y el botón de emergencia"
            ver2_text += " y que el botón de emergencia esté bloqueado"
    
    # Generar conteo de versiones para planta
    conteo_neum_hidra = versiones(num_neum_hidra, letra="V") if num_neum_hidra > 0 else ""

    # Crear celda de número para sección de planta (solo si hay elementos)
    num2 = None
    if num_neum_hidra > 0 and tipo_fluido:
        num2 = Paragraph(
            f"2. {tipo_fluido}<br/>{conteo_neum_hidra}",
            ParagraphStyle("Num2", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
        )

    # ===================================================
    # CONSTRUCCIÓN DE LA TABLA
    # ===================================================
    
    # Inicializar datos de la tabla
    data_proc = [
        [proc_title, "", "", "", ""],  # Título (span en 5 columnas)
        [h_num, h_tipo, h_ubi, h_acc, h_ver],  # Headers
    ]
    
    # Agregar fila de elementos eléctricos
    if num_electrico > 0:
        acc1 = Paragraph(acc1_text, st_proc_cell)
        ver1 = Paragraph(ver1_text, st_proc_cell)
        
        # UBICACIÓN: Sala Eléctrica / Código CCM
        ubicacion_sala_texto = f"Sala Eléctrica<br/>{ubicacion_sala_electrica}"
        ubi_sala = Paragraph(ubicacion_sala_texto, st_proc_cell)
        
        # TIPO DE BLOQUEO: Centrado
        tipo_bloq_elec = Paragraph(
            "Candado",
            ParagraphStyle("TipoBloqElec", parent=st_proc_cell, alignment=TA_CENTER)
        )
        
        data_proc.append([
            num1,
            tipo_bloq_elec,  # Candado (centrado)
            ubi_sala,  # Sala Eléctrica / CCM-001
            acc1,
            ver1
        ])
    
    # Agregar fila de elementos de planta (solo si hay elementos Y tipo_fluido definido)
    if num_neum_hidra > 0 and tipo_fluido and num2:
        acc2 = Paragraph(acc2_text, st_proc_cell)
        ver2 = Paragraph(ver2_text, st_proc_cell)
        
        # UBICACIÓN: Planta / Ubicación específica
        ubicacion_planta_texto = f"Planta<br/>{ubicacion_planta if ubicacion_planta else 'N/A'}"
        ubi_planta = Paragraph(ubicacion_planta_texto, st_proc_cell)
        
        # TIPO DE BLOQUEO: Centrado
        tipo_bloq_planta = Paragraph(
            "Cadena y candado",
            ParagraphStyle("TipoBloqPlanta", parent=st_proc_cell, alignment=TA_CENTER)
        )
        
        data_proc.append([
            num2,
            tipo_bloq_planta,  # Cadena y candado (centrado)
            ubi_planta,  # Planta / Ubicación
            acc2,
            ver2
        ])

    # Si no hay elementos de planta pero sí eléctricos, o viceversa
    if num_electrico == 0:
        # ⚠️ ADVERTENCIA: Siempre debe haber al menos un elemento eléctrico
        print(f"⚠️ ADVERTENCIA: No hay elementos eléctricos definidos. Esto no debería ocurrir.")
        mensaje = Paragraph(
            "<i>⚠️ No se han definido elementos eléctricos (debe haber al menos uno)</i>",
            st_proc_cell
        )
        data_proc.append([
            "",
            "",
            "",
            mensaje,
            ""
        ])

    # ===================================================
    # APLICAR ESTILOS A LA TABLA
    # ===================================================
    
    tabla_proc = Table(data_proc, colWidths=proc_col_widths)
    
    proc_styles = [
        # Bordes
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),
        
        # Span del título
        ("SPAN", (0, 0), (4, 0)),
        
        # Colores de fondo
        ("BACKGROUND", (0, 0), (4, 0), colors.lightgrey),  # Título
        ("BACKGROUND", (0, 1), (4, 1), colors.whitesmoke),  # Headers
        
        # Alineación vertical
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        
        # Padding
        ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        
        # Fuente
        ("FONTNAME", (0, 0), (-1, -1), "Carlito"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]
    
    # Aplicar colores de fondo a las celdas de número
    if num_electrico > 0:
        # Fila 2 (índice 2) es la primera fila de datos (eléctrico) - COLOR ROJO
        proc_styles.append(("BACKGROUND", (0, 2), (0, 2), colors.HexColor("#FF0000")))  # Rojo
    
    if num_neum_hidra > 0 and tipo_fluido:
        # Fila 3 (índice 3) es para elementos de planta - COLOR AZUL
        proc_styles.append(("BACKGROUND", (0, 3), (0, 3), colors.HexColor("#4472C4")))  # Azul
    
    tabla_proc.setStyle(TableStyle(proc_styles))
    
    return tabla_proc


# ===================================================
# FUNCIÓN AUXILIAR PARA DEBUGGING
# ===================================================

def debug_elementos(elementos_electricos, elementos_planta):
    """
    Imprime información de debug sobre los elementos recibidos.
    Útil para verificar que la estructura es correcta.
    """
    print("\n" + "="*60)
    print("DEBUG: Estructura de elementos")
    print("="*60)
    
    print("\n📋 ELEMENTOS ELÉCTRICOS:")
    print(f"   Tipo: {type(elementos_electricos)}")
    if isinstance(elementos_electricos, list):
        print(f"   Cantidad: {len(elementos_electricos)}")
        for i, elem in enumerate(elementos_electricos):
            print(f"   [{i}] {elem}")
    else:
        print(f"   ⚠️ No es una lista: {elementos_electricos}")
    
    print("\n🏭 ELEMENTOS PLANTA:")
    print(f"   Tipo: {type(elementos_planta)}")
    if isinstance(elementos_planta, list):
        print(f"   Cantidad: {len(elementos_planta)}")
        for i, elem in enumerate(elementos_planta):
            print(f"   [{i}] {elem}")
    else:
        print(f"   ⚠️ No es una lista: {elementos_planta}")
    
    print("="*60 + "\n")


# ===================================================
# EJEMPLO DE USO
# ===================================================

if __name__ == "__main__":
    """
    Ejemplo de cómo usar la función crear_tabla_procedimiento_modular.
    """
    
    # Ejemplo de elementos eléctricos
    elementos_electricos_ejemplo = [
        {
            'cantidad': 1,
            'tipo': 'Selector',
            'nombre': '26G-001A-PM-001A',
            'descripcion': 'Selector principal'
        },
        {
            'cantidad': 1,
            'tipo': 'Palanca',
            'nombre': 'PAL-001',
            'descripcion': 'Palanca de desconexión'
        }
    ]
    
    # Ejemplo de elementos de planta
    elementos_planta_ejemplo = [
        {
            'cantidad': 1,
            'tipo': 'Neumático',
            'nombre': 'VN-001',
            'acc2_text': 'Bloquear las válvulas neumáticas de aspiración y descarga',
            'verificacion': 'Verificar que las válvulas estén cerradas y bloqueadas'
        },
        {
            'cantidad': 1,
            'tipo': 'Hidráulico',
            'nombre': 'VH-002',
            'acc2_text': 'Bloquear las válvulas hidráulicas de aspiración y descarga',
            'verificacion': 'Verificar presión hidráulica en cero'
        }
    ]
    
    print("Ejemplo de estructura correcta de elementos:")
    debug_elementos(elementos_electricos_ejemplo, elementos_planta_ejemplo)