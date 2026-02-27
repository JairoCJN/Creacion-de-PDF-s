import pandas as pd
import os

# 1. Configuración de rutas
archivo_excel = r'D:\REPSOL_NUEVO\TABLAS\S.E.CUBETO-SUR_EXCEL\S.E.CUBETO-SUR_31CCM15.1.xlsx'  # Cambia esto por la ruta de tu archivo Excel
# AQUÍ pones la ruta donde quieres que se creen las carpetas
# Ejemplo en Windows: 'C:/Usuarios/Nombre/Documents/MisCarpetas'
# Usa barras normales / o doble barra \\ para evitar errores
ruta_destino = 'C:/Users/jairo/Desktop/REPSOL/PRUEBA_HACER_PDF/Imagenes_Por_Defecto'

# 2. Cargar el archivo (fila 3 es índice 2)
df = pd.read_excel(archivo_excel, header=2)

# 3. Crear la columna combinada
df['combinado'] = df['Tipo'].astype(str) + '_' + df['Clase'].astype(str)
carpetas_a_crear = df['combinado'].unique()

# 4. Crear las carpetas en la ruta especificada
for nombre in carpetas_a_crear:
    if pd.notna(nombre) and nombre != 'nan_nan':
        # Unimos la ruta de destino con el nombre de la subcarpeta
        ruta_completa = os.path.join(ruta_destino, nombre)
        
        try:
            os.makedirs(ruta_completa, exist_ok=True)
            print(f"Creada: {ruta_completa}")
        except Exception as e:
            print(f"Error al crear {nombre}: {e}")

print("\n¡Proceso finalizado con éxito!")