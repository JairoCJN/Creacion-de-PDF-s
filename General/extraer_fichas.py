import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def extraer_fichas(ruta_raiz, archivo_salida="fichas_resumen.xlsx"):
    """
    Lee la estructura: ruta_raiz / subestacion / ccm / ficha_nombre.pdf
    y genera un Excel con columnas: subestacion, ccm, nombre
    """
    datos = []

    for subestacion in sorted(os.listdir(ruta_raiz)):
        ruta_sub = os.path.join(ruta_raiz, subestacion)
        if not os.path.isdir(ruta_sub):
            continue

        for ccm in sorted(os.listdir(ruta_sub)):
            ruta_ccm = os.path.join(ruta_sub, ccm)
            if not os.path.isdir(ruta_ccm):
                continue

            for archivo in sorted(os.listdir(ruta_ccm)):
                if archivo.lower().endswith(".pdf") and archivo.lower().startswith("ficha_"):
                    # Extraer nombre sin "ficha_" y sin ".pdf"
                    nombre = archivo[6:]           # quita "ficha_"
                    nombre = nombre.rsplit(".", 1)[0]  # quita ".pdf"
                    datos.append({
                        "subestacion": subestacion,
                        "ccm": ccm,
                        "nombre": nombre
                    })

    # --- Crear Excel ---
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Fichas"

    # Estilos
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
    header_align = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Encabezados
    headers = ["Subestación", "CCM", "Nombre"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border

    # Datos
    for i, fila in enumerate(datos, 2):
        ws.cell(row=i, column=1, value=fila["subestacion"]).border = thin_border
        ws.cell(row=i, column=2, value=fila["ccm"]).border = thin_border
        ws.cell(row=i, column=3, value=fila["nombre"]).border = thin_border

    # Ajustar ancho de columnas
    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 25
    ws.column_dimensions["C"].width = 35

    # Autofiltro
    ws.auto_filter.ref = f"A1:C{len(datos) + 1}"

    # Guardar
    ruta_salida = os.path.join(ruta_raiz, archivo_salida)
    wb.save(ruta_salida)
    print(f"✅ Excel generado: {ruta_salida}")
    print(f"   Total fichas encontradas: {len(datos)}")

    return datos


if __name__ == "__main__":
    # ========================================
    # MODIFICAR ESTA RUTA con tu carpeta raíz
    # ========================================
    RUTA = r"D:\REPSOL_NUEVO\FICHAS\INFORMES_REV2"

    extraer_fichas(RUTA)
