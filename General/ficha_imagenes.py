# ficha_imagenes.py
import os
from reportlab.platypus import Table, TableStyle, Image as RLImage
from reportlab.lib.units import mm
from reportlab.lib import colors

from ficha_config import IMG_MARGIN
from ficha_helpers import cargar_imagen_corrigida_en_buffer

GAP_COL = 4 * mm  # separación entre las dos columnas de imágenes


def crear_tabla_imagenes(ruta_imagen_izq, ruta_imagen_der_sup, ancho_util):
    """
    Lógica:
    - 1 imagen  -> centrada, ocupando el ancho de un solo slot.
    - 2 imágenes -> 2 columnas (izq/der) con un gap central.
    - 3 imágenes -> 2 arriba + 1 abajo centrada.
    - 4 imágenes -> 2 filas de 2.
    - N imágenes -> filas de 2; si sobra 1, centrada.
    
    Nota: ruta_imagen_der_sup puede ser:
    - Una carpeta con múltiples imágenes
    - Un archivo de imagen individual (ej: imagen por defecto)
    """

    # ============================
    # 1. Recolectar imágenes
    # ============================
    imagenes_buffers = []

    # Imagen izquierda (sala eléctrica)
    if ruta_imagen_izq and os.path.isfile(ruta_imagen_izq):
        try:
            imagenes_buffers.append(cargar_imagen_corrigida_en_buffer(ruta_imagen_izq))
        except Exception as e:
            print(f"⚠️ Error cargando imagen izquierda: {e}")

    # Imagen(es) derecha (planta) - puede ser carpeta o archivo individual
    if ruta_imagen_der_sup:
        if os.path.isdir(ruta_imagen_der_sup):
            # Es una carpeta: cargar todas las imágenes dentro
            for nombre in sorted(os.listdir(ruta_imagen_der_sup)):
                if nombre.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff")):
                    ruta = os.path.join(ruta_imagen_der_sup, nombre)
                    try:
                        imagenes_buffers.append(cargar_imagen_corrigida_en_buffer(ruta))
                    except Exception as e:
                        print(f"⚠️ Error cargando imagen {nombre}: {e}")
        elif os.path.isfile(ruta_imagen_der_sup):
            # Es un archivo individual (imagen por defecto)
            try:
                imagenes_buffers.append(cargar_imagen_corrigida_en_buffer(ruta_imagen_der_sup))
            except Exception as e:
                print(f"⚠️ Error cargando imagen derecha: {e}")

    if not imagenes_buffers:
        return Table([[""]], colWidths=[ancho_util])

    # ============================
    # 2. Cálculo de anchos y escalado
    # ============================
    img_col_w = (ancho_util - GAP_COL) / 2.0

    max_img_w = img_col_w - 2 * IMG_MARGIN
    if max_img_w <= 0:
        max_img_w = img_col_w * 0.9

    MAX_IMG_HEIGHT = 60 * mm

    imagenes = []
    for buf, w_px, h_px in imagenes_buffers:
        scale = min(
            1.0,
            max_img_w / float(w_px),
            MAX_IMG_HEIGHT / float(h_px),
        )
        w = w_px * scale
        h = h_px * scale
        imagenes.append(RLImage(buf, width=w, height=h))

    # ============================
    # 3. Construir filas (2 en 2, y 1 centrada si sobra)
    # ============================
    filas_externas = []
    i = 0
    n = len(imagenes)

    while i < n:
        if i + 1 < n:
            # -------- Fila con 2 imágenes --------
            img_left = imagenes[i]
            img_right = imagenes[i + 1]

            inner = Table(
                [[img_left, "", img_right]],
                colWidths=[img_col_w, GAP_COL, img_col_w],
            )
            inner.setStyle(TableStyle([
                # línea central entre las dos imágenes
                ("LINEAFTER", (0, 0), (0, 0), 1.2, colors.black),

                # padding imágenes
                ("LEFTPADDING",  (0, 0), (0, 0), IMG_MARGIN),
                ("RIGHTPADDING", (0, 0), (0, 0), IMG_MARGIN),
                ("TOPPADDING",   (0, 0), (0, 0), IMG_MARGIN),
                ("BOTTOMPADDING",(0, 0), (0, 0), IMG_MARGIN),

                ("LEFTPADDING",  (1, 0), (1, 0), 0),
                ("RIGHTPADDING", (1, 0), (1, 0), 0),
                ("TOPPADDING",   (1, 0), (1, 0), 0),
                ("BOTTOMPADDING",(1, 0), (1, 0), 0),

                ("LEFTPADDING",  (2, 0), (2, 0), IMG_MARGIN),
                ("RIGHTPADDING", (2, 0), (2, 0), IMG_MARGIN),
                ("TOPPADDING",   (2, 0), (2, 0), IMG_MARGIN),
                ("BOTTOMPADDING",(2, 0), (2, 0), IMG_MARGIN),

                # >>> AQUÍ CAMBIO: centrar ambas imágenes en sus celdas
                ("ALIGN",  (0, 0), (0, 0), "CENTER"),
                ("ALIGN",  (2, 0), (2, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))

            filas_externas.append([inner])
            i += 2

        else:
            # -------- Última fila con 1 sola imagen centrada --------
            img = imagenes[i]

            ancho_slot = img_col_w
            espacio_restante = ancho_util - ancho_slot
            lado = espacio_restante / 2.0

            inner = Table(
                [["", img, ""]],
                colWidths=[lado, ancho_slot, lado],
            )
            inner.setStyle(TableStyle([
                ("LEFTPADDING",  (1, 0), (1, 0), IMG_MARGIN),
                ("RIGHTPADDING", (1, 0), (1, 0), IMG_MARGIN),
                ("TOPPADDING",   (1, 0), (1, 0), IMG_MARGIN),
                ("BOTTOMPADDING",(1, 0), (1, 0), IMG_MARGIN),

                # Centrar la imagen en la columna central
                ("ALIGN",  (1, 0), (1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))

            filas_externas.append([inner])
            i += 1

    # ============================
    # 4. Tabla externa con GRID completo
    # ============================
    tabla_imagenes = Table(
        filas_externas,
        colWidths=[ancho_util],
    )

    tabla_imagenes.setStyle(TableStyle([
        # >>> AQUÍ CAMBIO: grid completo como en tu código original
        ("GRID", (0, 0), (-1, -1), 1.2, colors.black),

        ("LEFTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING",   (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",  (0, 0), (-1, -1), "CENTER"),
    ]))

    return tabla_imagenes