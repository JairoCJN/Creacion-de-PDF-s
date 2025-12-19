from reportlab.platypus import Table, Paragraph, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm


def versiones(num, letra="I", inicio=1):
    """
    Genera una cadena de versiones según el número dado.
    
    Args:
        num: Número de versiones a generar
        letra: Tipo de versión ("I" para eléctricos, "M" para meneque, etc.)
        inicio: Número inicial (default 1)
    
    Returns:
        str: Cadena con versiones separadas por comas
    
    Ejemplos:
        versiones(3, "I") -> "I1, I2, I3"
        versiones(2, "I", 3) -> "I3, I4"
    """
    if num <= 0:
        return ""
    
    versiones_list = []
    for i in range(inicio, inicio + num):
        versiones_list.append(f"{letra}{i}")
    
    return ", ".join(versiones_list)


def crear_tabla_procedimiento_modular(
    elementos_electricos,      # Lista de dicts con elementos eléctricos
    elementos_planta,          # Lista de dicts con elementos de planta
    ubicacion_sala_electrica,  # Ubicación en sala eléctrica (str)
    ubicacion_planta,          # Ubicación en planta (str)
    ancho_util,               # Ancho útil de la página
    estilos,                  # Diccionario con estilos de la ficha
):
    """
    Crea la tabla de procedimiento para la ficha de bloqueo.
    
    ORDEN DE FILAS:
    ---------------
    1. Eléctrico (Rojo #FF0000) - I1, I2...
    2. Llave Meneque (Naranja #FF6600) - M1, M2...
    3. Eléctrico Planta (Amarillo #FFC000) - S1, S2...
    4. Neumático/Hidráulico (Azul #4472C4) - V1, V2...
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
    # VALIDACIONES INICIALES
    # ===================================================
    
    if not isinstance(elementos_electricos, list):
        elementos_electricos = []
    
    if not isinstance(elementos_planta, list):
        elementos_planta = []

    # ===================================================
    # SECCIÓN 1: ELÉCTRICO (Rojo)
    # ===================================================
    
    num_electrico = sum([e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict)])
    conteo_electrico = versiones(num_electrico, letra="I") if num_electrico > 0 else ""

    # Obtener cantidades para texto de acción
    cant_selector = sum(e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict) and e.get('tipo', '') == 'Selector')
    cant_palanca = sum(e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict) and e.get('tipo', '') == 'Palanca')
    cant_interruptor = sum(e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict) and e.get('tipo', '') == 'Interruptor')
    cant_breaker = sum(e.get('cantidad', 0) for e in elementos_electricos if isinstance(e, dict) and e.get('tipo', '') == 'Breaker')
    
    # Construir texto de acción con artículos, plurales y CÓDIGOS
    # Orden: Selector -> Palanca -> Interruptor -> Breaker
    elementos_texto = []
    contador_i = 1
    
    if cant_selector > 0:
        codigos = versiones(cant_selector, "I", contador_i)
        if cant_selector == 1:
            elementos_texto.append(f"el selector {codigos}")
        else:
            elementos_texto.append(f"los selectores {codigos}")
        contador_i += cant_selector
    
    if cant_palanca > 0:
        codigos = versiones(cant_palanca, "I", contador_i)
        if cant_palanca == 1:
            elementos_texto.append(f"la palanca {codigos}")
        else:
            elementos_texto.append(f"las palancas {codigos}")
        contador_i += cant_palanca
    
    if cant_interruptor > 0:
        codigos = versiones(cant_interruptor, "I", contador_i)
        if cant_interruptor == 1:
            elementos_texto.append(f"el interruptor {codigos}")
        else:
            elementos_texto.append(f"los interruptores {codigos}")
        contador_i += cant_interruptor
    
    if cant_breaker > 0:
        codigos = versiones(cant_breaker, "I", contador_i)
        if cant_breaker == 1:
            elementos_texto.append(f"el breaker {codigos}")
        else:
            elementos_texto.append(f"los breakers {codigos}")
        contador_i += cant_breaker
    
    # Construir texto final
    if len(elementos_texto) == 0:
        acc1_text = "Bloquear y etiquetar los elementos eléctricos"
    elif len(elementos_texto) == 1:
        acc1_text = f"Bloquear y etiquetar {elementos_texto[0]}"
    elif len(elementos_texto) == 2:
        acc1_text = f"Bloquear y etiquetar {elementos_texto[0]} y {elementos_texto[1]}"
    else:
        # 3 o más elementos
        partes = ", ".join(elementos_texto[:-1])
        acc1_text = f"Bloquear y etiquetar {partes} y {elementos_texto[-1]}"
    
    ver1_text = "Verificar la ausencia de energía"

    # ===================================================
    # SECCIÓN 2: LLAVE MENEQUE (Naranja)
    # ===================================================
    
    cant_llave_meneque = sum(e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict) and e.get('tipo', '') == 'Llave Meneque')
    conteo_meneque = versiones(cant_llave_meneque, letra="M") if cant_llave_meneque > 0 else ""
    
    if cant_llave_meneque > 0:
        codigos_meneque = versiones(cant_llave_meneque, "M")
        if cant_llave_meneque == 1:
            acc_meneque = f"Bloquear la llave meneque {codigos_meneque}"
        else:
            acc_meneque = f"Bloquear las llaves meneque {codigos_meneque}"
        ver_meneque = "Verificar que la llave esté bloqueada" if cant_llave_meneque == 1 else "Verificar que las llaves estén bloqueadas"
    else:
        acc_meneque = ""
        ver_meneque = ""

    # ===================================================
    # SECCIÓN 3: ELÉCTRICO PLANTA (Amarillo) - Botón Emergencia + Selector Planta
    # ===================================================
    
    cant_boton_emergencia = sum(e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict) and e.get('tipo', '') == 'Botón de emergencia')
    cant_selector_planta = sum(e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict) and e.get('tipo', '') == 'Selector Planta')
    
    # Total combinado para S1, S2...
    cant_selector_boton = cant_boton_emergencia + cant_selector_planta
    conteo_selector_boton = versiones(cant_selector_boton, letra="S") if cant_selector_boton > 0 else ""
    
    # Construir texto de acción con códigos
    # ORDEN: Botón de emergencia primero (S1...), luego Selector en planta
    elementos_texto_s = []
    contador_s = 1
    
    if cant_boton_emergencia > 0:
        codigos = versiones(cant_boton_emergencia, "S", contador_s)
        if cant_boton_emergencia == 1:
            elementos_texto_s.append(f"el botón de emergencia {codigos}")
        else:
            elementos_texto_s.append(f"los botones de emergencia {codigos}")
        contador_s += cant_boton_emergencia
    
    if cant_selector_planta > 0:
        codigos = versiones(cant_selector_planta, "S", contador_s)
        if cant_selector_planta == 1:
            elementos_texto_s.append(f"el selector en planta {codigos}")
        else:
            elementos_texto_s.append(f"los selectores en planta {codigos}")
        contador_s += cant_selector_planta
    
    # Construir texto final
    if len(elementos_texto_s) == 0:
        acc_selector_boton = ""
        ver_selector_boton = ""
    elif len(elementos_texto_s) == 1:
        acc_selector_boton = f"Bloquear {elementos_texto_s[0]}"
        if cant_boton_emergencia > 0:
            ver_selector_boton = "Verificar que el botón esté bloqueado" if cant_boton_emergencia == 1 else "Verificar que los botones estén bloqueados"
        else:
            ver_selector_boton = "Verificar que el selector en planta esté en posición OFF" if cant_selector_planta == 1 else "Verificar que los selectores en planta estén en posición OFF"
    else:
        acc_selector_boton = f"Bloquear {elementos_texto_s[0]} y {elementos_texto_s[1]}"
        # Construir verificación con singular/plural correcto (botón primero)
        if cant_boton_emergencia == 1:
            ver_boton = "el botón esté bloqueado"
        else:
            ver_boton = "los botones estén bloqueados"
        
        if cant_selector_planta == 1:
            ver_selector = "el selector en planta esté en posición OFF"
        else:
            ver_selector = "los selectores en planta estén en posición OFF"
        
        ver_selector_boton = f"Verificar que {ver_boton} y {ver_selector}"

    # ===================================================
    # SECCIÓN 4: NEUMÁTICO/HIDRÁULICO (Azul)
    # ===================================================
    
    cant_neumatico = sum(e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict) and e.get('tipo', '') == 'Neumático')
    cant_hidraulico = sum(e.get('cantidad', 0) for e in elementos_planta if isinstance(e, dict) and e.get('tipo', '') == 'Hidráulico')
    
    # Total para válvulas
    cant_valvulas = cant_neumatico + cant_hidraulico
    conteo_valvulas = versiones(cant_valvulas, letra="V") if cant_valvulas > 0 else ""
    
    tipo_fluido = ""
    acc_valvulas = ""
    ver_valvulas = ""
    
    if cant_neumatico > 0:
        tipo_fluido = "Neumático"
        codigos = versiones(cant_neumatico, "V")
        if cant_neumatico == 1:
            acc_valvulas = f"Bloquear la válvula neumática {codigos}"
        else:
            acc_valvulas = f"Bloquear las válvulas neumáticas {codigos}"
        ver_valvulas = "Verificar que las válvulas estén cerradas y bloqueadas correctamente"
    elif cant_hidraulico > 0:
        tipo_fluido = "Hidráulico"
        codigos = versiones(cant_hidraulico, "V")
        if cant_hidraulico == 1:
            acc_valvulas = f"Bloquear la válvula hidráulica {codigos}"
        else:
            acc_valvulas = f"Bloquear las válvulas hidráulicas {codigos}"
        ver_valvulas = "Verificar presión hidráulica en cero y válvulas bloqueadas"

    # ===================================================
    # CONSTRUCCIÓN DE LA TABLA
    # ===================================================
    
    data_proc = [
        [proc_title, "", "", "", ""],  # Título (span en 5 columnas)
        [h_num, h_tipo, h_ubi, h_acc, h_ver],  # Headers
    ]
    
    # Lista para trackear filas y colores
    filas_colores = []  # [(indice_fila, color_hex)]
    fila_actual = 2  # Empezamos en fila 2 (después del título y headers)
    numero_seccion = 1
    
    # --- FILA 1: ELÉCTRICO (Rojo) ---
    if num_electrico > 0:
        num1 = Paragraph(
            f"{numero_seccion}. Eléctrico<br/>{conteo_electrico}",
            ParagraphStyle("Num1", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
        )
        
        data_proc.append([
            num1,
            Paragraph("Candado", ParagraphStyle("TipoBloq", parent=st_proc_cell, alignment=TA_CENTER)),
            Paragraph(f"Sala Eléctrica<br/>{ubicacion_sala_electrica}", st_proc_cell),
            Paragraph(acc1_text, st_proc_cell),
            Paragraph(ver1_text, st_proc_cell)
        ])
        
        filas_colores.append((fila_actual, "#FF0000"))  # Rojo
        fila_actual += 1
        numero_seccion += 1
    
    # --- FILA 2: LLAVE MENEQUE (Naranja) ---
    if cant_llave_meneque > 0:
        num_meneque = Paragraph(
            f"{numero_seccion}. Llave Meneque<br/>{conteo_meneque}",
            ParagraphStyle("NumMeneque", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
        )
        
        data_proc.append([
            num_meneque,
            Paragraph("Candado", ParagraphStyle("TipoBloq", parent=st_proc_cell, alignment=TA_CENTER)),
            Paragraph(f"Planta<br/>{ubicacion_planta if ubicacion_planta else 'N/A'}", st_proc_cell),
            Paragraph(acc_meneque, st_proc_cell),
            Paragraph(ver_meneque, st_proc_cell)
        ])
        
        filas_colores.append((fila_actual, "#FF6600"))  # Naranja
        fila_actual += 1
        numero_seccion += 1
    
    # --- FILA 3: ELÉCTRICO PLANTA (Amarillo) ---
    if cant_selector_boton > 0:
        num_sel_planta = Paragraph(
            f"{numero_seccion}. Eléctrico Planta<br/>{conteo_selector_boton}",
            ParagraphStyle("NumSelPlanta", parent=st_header, alignment=TA_CENTER, textColor=colors.black),
        )
        
        data_proc.append([
            num_sel_planta,
            Paragraph("Candado", ParagraphStyle("TipoBloq", parent=st_proc_cell, alignment=TA_CENTER)),
            Paragraph(f"Planta<br/>{ubicacion_planta if ubicacion_planta else 'N/A'}", st_proc_cell),
            Paragraph(acc_selector_boton, st_proc_cell),
            Paragraph(ver_selector_boton, st_proc_cell)
        ])
        
        filas_colores.append((fila_actual, "#FFC000"))  # Amarillo
        fila_actual += 1
        numero_seccion += 1
    
    # --- FILA 4: NEUMÁTICO/HIDRÁULICO (Azul) ---
    if cant_valvulas > 0 and tipo_fluido:
        num_valvulas = Paragraph(
            f"{numero_seccion}. {tipo_fluido}<br/>{conteo_valvulas}",
            ParagraphStyle("NumValvulas", parent=st_header, alignment=TA_CENTER, textColor=colors.white),
        )
        
        data_proc.append([
            num_valvulas,
            Paragraph("Cadena y candado", ParagraphStyle("TipoBloq", parent=st_proc_cell, alignment=TA_CENTER)),
            Paragraph(f"Planta<br/>{ubicacion_planta if ubicacion_planta else 'N/A'}", st_proc_cell),
            Paragraph(acc_valvulas, st_proc_cell),
            Paragraph(ver_valvulas, st_proc_cell)
        ])
        
        filas_colores.append((fila_actual, "#4472C4"))  # Azul
        fila_actual += 1
        numero_seccion += 1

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
    
    # Aplicar colores de fondo a cada fila según su tipo
    for fila_idx, color_hex in filas_colores:
        proc_styles.append(("BACKGROUND", (0, fila_idx), (0, fila_idx), colors.HexColor(color_hex)))
    
    tabla_proc.setStyle(TableStyle(proc_styles))
    
    return tabla_proc


# ===================================================
# FUNCIÓN AUXILIAR PARA DEBUGGING
# ===================================================

def debug_elementos(elementos_electricos, elementos_planta):
    """
    Imprime información de debug sobre los elementos recibidos.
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
    
    print("\n🏭 ELEMENTOS PLANTA:")
    print(f"   Tipo: {type(elementos_planta)}")
    if isinstance(elementos_planta, list):
        print(f"   Cantidad: {len(elementos_planta)}")
        for i, elem in enumerate(elementos_planta):
            print(f"   [{i}] {elem}")
    
    print("="*60 + "\n")
