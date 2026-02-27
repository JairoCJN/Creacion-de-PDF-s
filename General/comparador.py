# comparador.py - Comparación de versiones de df_general
# =======================================================

import hashlib
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

import config


@dataclass
class ResultadoComparacion:
    """Resultado de comparar dos versiones de df_general."""
    
    nuevos: List[dict] = field(default_factory=list)           # Registros nuevos
    modificados: List[dict] = field(default_factory=list)      # Registros con cambios
    eliminados: List[dict] = field(default_factory=list)       # Registros que ya no existen
    sin_cambios: List[dict] = field(default_factory=list)      # Registros iguales
    nuevos_excels: List[dict] = field(default_factory=list)    # Nuevos S.E./CCM
    
    @property
    def total_nuevos(self) -> int:
        return len(self.nuevos)
    
    @property
    def total_modificados(self) -> int:
        return len(self.modificados)
    
    @property
    def total_eliminados(self) -> int:
        return len(self.eliminados)
    
    @property
    def total_sin_cambios(self) -> int:
        return len(self.sin_cambios)
    
    @property
    def total_nuevos_excels(self) -> int:
        return len(self.nuevos_excels)
    
    @property
    def total_pendientes(self) -> int:
        """Total de registros que necesitan PDF nuevo/actualizado."""
        return self.total_nuevos + self.total_modificados
    
    def resumen_por_se_ccm(self) -> Dict[Tuple[str, str], dict]:
        """
        Agrupa el resumen por S.E. y CCM.
        
        Returns:
            dict: {(se, ccm): {nuevos, modificados, eliminados, sin_cambios, total}}
        """
        resumen = {}
        
        def agregar(registro, tipo):
            se = registro.get("se_principal", "")
            ccm = registro.get("codigo_ccm", "")
            clave = (se, ccm)
            
            if clave not in resumen:
                resumen[clave] = {
                    "nuevos": 0,
                    "modificados": 0, 
                    "eliminados": 0,
                    "sin_cambios": 0,
                    "total": 0
                }
            
            resumen[clave][tipo] += 1
            resumen[clave]["total"] += 1
        
        for r in self.nuevos:
            agregar(r, "nuevos")
        for r in self.modificados:
            agregar(r, "modificados")
        for r in self.eliminados:
            agregar(r, "eliminados")
        for r in self.sin_cambios:
            agregar(r, "sin_cambios")
        
        return resumen


def generar_id_registro(se_principal: str, codigo_ccm: str, numero_fila: str) -> str:
    """
    Genera un ID único para un registro.
    
    Args:
        se_principal: Nombre de la S.E.
        codigo_ccm: Código del CCM
        numero_fila: Número de fila (N°) del Excel
    
    Returns:
        str: ID único en formato {S.E.}_{CCM}_{N°}
    """
    se = str(se_principal).strip().replace(" ", "_")
    ccm = str(codigo_ccm).strip().replace(" ", "_")
    n = str(numero_fila).strip()
    
    return f"{se}_{ccm}_{n}"


def calcular_hash_datos(row: pd.Series) -> str:
    """
    Calcula un hash MD5 de las columnas de datos de un registro.
    
    Args:
        row: Fila del DataFrame
    
    Returns:
        str: Hash MD5 de los datos
    """
    valores = []
    
    for col in config.COLUMNAS_DATOS:
        val = row.get(col, "")
        if pd.isna(val):
            val = ""
        valores.append(str(val).strip())
    
    cadena = "|".join(valores)
    return hashlib.md5(cadena.encode()).hexdigest()


def detectar_columnas_cambiadas(row_anterior: dict, row_actual: dict) -> List[str]:
    """
    Detecta qué columnas cambiaron entre dos versiones de un registro.
    
    Args:
        row_anterior: Datos anteriores
        row_actual: Datos actuales
    
    Returns:
        list: Lista de nombres de columnas que cambiaron
    """
    cambios = []
    
    for col in config.COLUMNAS_DATOS:
        val_ant = str(row_anterior.get(col, "")).strip()
        val_act = str(row_actual.get(col, "")).strip()
        
        # Normalizar NaN
        if val_ant.lower() == "nan":
            val_ant = ""
        if val_act.lower() == "nan":
            val_act = ""
        
        if val_ant != val_act:
            cambios.append(col)
    
    return cambios


def comparar_dataframes(df_anterior: Optional[pd.DataFrame], 
                        df_actual: pd.DataFrame) -> ResultadoComparacion:
    """
    Compara dos versiones de df_general y detecta cambios.
    
    Args:
        df_anterior: DataFrame anterior (puede ser None si es primera ejecución)
        df_actual: DataFrame actual
    
    Returns:
        ResultadoComparacion con todos los cambios detectados
    """
    resultado = ResultadoComparacion()
    
    # Si no hay anterior, todo es nuevo
    if df_anterior is None or df_anterior.empty:
        for _, row in df_actual.iterrows():
            resultado.nuevos.append(row.to_dict())
        
        # Detectar todos los Excels como nuevos
        excels_actuales = set()
        for _, row in df_actual.iterrows():
            se = str(row.get("se_principal", "")).strip()
            ccm = str(row.get("codigo_ccm", "")).strip()
            if se and ccm and se.lower() != "nan":
                excels_actuales.add((se, ccm))
        
        for se, ccm in excels_actuales:
            resultado.nuevos_excels.append({"se_principal": se, "codigo_ccm": ccm})
        
        return resultado
    
    # Construir índice del df_anterior por _id_registro
    indice_anterior = {}
    for _, row in df_anterior.iterrows():
        id_reg = row.get("_id_registro", "")
        if not id_reg or pd.isna(id_reg):
            # Generar ID si no existe
            id_reg = generar_id_registro(
                row.get("se_principal", ""),
                row.get("codigo_ccm", ""),
                row.get("N", "")
            )
        indice_anterior[id_reg] = row.to_dict()
    
    # Detectar Excels anteriores vs actuales
    excels_anteriores = set()
    for _, row in df_anterior.iterrows():
        se = str(row.get("se_principal", "")).strip()
        ccm = str(row.get("codigo_ccm", "")).strip()
        if se and ccm and se.lower() != "nan":
            excels_anteriores.add((se, ccm))
    
    excels_actuales = set()
    
    # Comparar cada registro actual con el anterior
    ids_procesados = set()
    
    for _, row in df_actual.iterrows():
        row_dict = row.to_dict()
        
        # Obtener o generar ID
        id_reg = row.get("_id_registro", "")
        if not id_reg or pd.isna(id_reg):
            id_reg = generar_id_registro(
                row.get("se_principal", ""),
                row.get("codigo_ccm", ""),
                row.get("N", "")
            )
            row_dict["_id_registro"] = id_reg
        
        ids_procesados.add(id_reg)
        
        # Rastrear Excels
        se = str(row.get("se_principal", "")).strip()
        ccm = str(row.get("codigo_ccm", "")).strip()
        if se and ccm and se.lower() != "nan":
            excels_actuales.add((se, ccm))
        
        # Buscar en anterior
        if id_reg in indice_anterior:
            # Existe - verificar si cambió
            row_ant = indice_anterior[id_reg]
            
            hash_ant = row_ant.get("_hash_datos", "")
            hash_act = calcular_hash_datos(row)
            
            # Si no había hash anterior, calcularlo
            if not hash_ant or pd.isna(hash_ant):
                hash_ant = calcular_hash_datos(pd.Series(row_ant))
            
            if hash_ant != hash_act:
                # MODIFICADO
                columnas_cambiadas = detectar_columnas_cambiadas(row_ant, row_dict)
                row_dict["_columnas_cambiadas"] = columnas_cambiadas
                row_dict["_tag_anterior"] = row_ant.get("TAG", "")
                row_dict["_estado"] = "MODIFICADO"
                row_dict["_hash_datos"] = hash_act
                row_dict["_fecha_modificacion"] = datetime.now().isoformat()
                row_dict["_pdf_actualizado"] = False
                resultado.modificados.append(row_dict)
            else:
                # SIN CAMBIOS
                row_dict["_estado"] = "SIN_CAMBIOS"
                row_dict["_hash_datos"] = hash_act
                resultado.sin_cambios.append(row_dict)
        else:
            # NUEVO
            row_dict["_estado"] = "NUEVO"
            row_dict["_hash_datos"] = calcular_hash_datos(row)
            row_dict["_fecha_creacion"] = datetime.now().isoformat()
            row_dict["_pdf_generado"] = False
            row_dict["_pdf_actualizado"] = False
            resultado.nuevos.append(row_dict)
    
    # Detectar eliminados (están en anterior pero no en actual)
    for id_reg, row_ant in indice_anterior.items():
        if id_reg not in ids_procesados:
            row_ant["_estado"] = "ELIMINADO"
            resultado.eliminados.append(row_ant)
    
    # Detectar nuevos Excels
    nuevos_excels = excels_actuales - excels_anteriores
    for se, ccm in nuevos_excels:
        resultado.nuevos_excels.append({"se_principal": se, "codigo_ccm": ccm})
    
    return resultado


def aplicar_cambios_a_df(df_actual: pd.DataFrame, 
                         resultado: ResultadoComparacion,
                         df_anterior: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Aplica los metadatos de cambios al DataFrame actual.
    PRESERVA los valores de Informe generado del df_actual.
    
    Args:
        df_actual: DataFrame actual (con los valores True de PDFs generados)
        resultado: Resultado de la comparación
        df_anterior: DataFrame anterior (para preservar fechas de creación)
    
    Returns:
        DataFrame actualizado con columnas de control
    """
    # =========================================================
    # PASO 1: Capturar valores de "Informe generado" y tracking del df_actual
    # (estos son los valores que se asignaron al generar PDFs)
    # =========================================================
    informe_generado_actual = {}
    if "_id_registro" in df_actual.columns:
        for _, row in df_actual.iterrows():
            id_reg = row.get("_id_registro", "")
            if id_reg and not pd.isna(id_reg):
                informe_generado_actual[id_reg] = {
                    "Informe generado": row.get("Informe generado", False),
                    "_pdf_generado": row.get("_pdf_generado", False),
                    "_pdf_actualizado": row.get("_pdf_actualizado", False),
                    "_fecha_modificacion": row.get("_fecha_modificacion", ""),
                    # Columnas de tracking
                    "Usa Texto Por Defecto": row.get("Usa Texto Por Defecto", False),
                    "Usa Imagen Sala Por Defecto": row.get("Usa Imagen Sala Por Defecto", False),
                    "Usa Imagen Planta Por Defecto": row.get("Usa Imagen Planta Por Defecto", False),
                    "Error Columna": row.get("Error Columna", ""),
                }
    
    # DEBUG: Contar valores capturados
    n_true = sum(1 for v in informe_generado_actual.values() if v["Informe generado"] == True)
    n_false = sum(1 for v in informe_generado_actual.values() if v["Informe generado"] == False)
    print(f"  🔍 DEBUG aplicar_cambios: Capturados {len(informe_generado_actual)} registros (True={n_true}, False={n_false})")
    
    # =========================================================
    # PASO 2: Crear diccionario de todos los registros
    # =========================================================
    todos_registros = {}
    
    for reg in resultado.nuevos:
        todos_registros[reg["_id_registro"]] = reg
    
    for reg in resultado.modificados:
        todos_registros[reg["_id_registro"]] = reg
    
    for reg in resultado.sin_cambios:
        # Preservar datos del anterior si existen
        if df_anterior is not None:
            id_reg = reg["_id_registro"]
            mask = df_anterior["_id_registro"] == id_reg
            if mask.any():
                row_ant = df_anterior[mask].iloc[0]
                reg["_fecha_creacion"] = row_ant.get("_fecha_creacion", "")
                # Preservar estado anterior de PDF si no se regeneró
                reg["Informe generado"] = row_ant.get("Informe generado", False)
                reg["_pdf_generado"] = row_ant.get("_pdf_generado", False)
                reg["_pdf_actualizado"] = row_ant.get("_pdf_actualizado", True)
        
        todos_registros[reg["_id_registro"]] = reg
    
    # =========================================================
    # PASO 3: PRESERVAR valores de "Informe generado" del df_actual
    # (SIEMPRE sobrescribe con el valor de esta ejecución)
    # =========================================================
    for id_reg, valores in informe_generado_actual.items():
        if id_reg in todos_registros:
            # SIEMPRE preservar el valor de esta ejecución (True o False)
            todos_registros[id_reg]["Informe generado"] = valores["Informe generado"]
            todos_registros[id_reg]["_pdf_generado"] = valores["_pdf_generado"]
            todos_registros[id_reg]["_pdf_actualizado"] = valores["_pdf_actualizado"]
            if valores["_fecha_modificacion"]:
                todos_registros[id_reg]["_fecha_modificacion"] = valores["_fecha_modificacion"]
            
            # También preservar columnas de tracking
            todos_registros[id_reg]["Usa Texto Por Defecto"] = valores["Usa Texto Por Defecto"]
            todos_registros[id_reg]["Usa Imagen Sala Por Defecto"] = valores["Usa Imagen Sala Por Defecto"]
            todos_registros[id_reg]["Usa Imagen Planta Por Defecto"] = valores["Usa Imagen Planta Por Defecto"]
            todos_registros[id_reg]["Error Columna"] = valores["Error Columna"]
    
    # DEBUG: Verificar valores después de preservar
    n_true_final = sum(1 for v in todos_registros.values() if v.get("Informe generado") == True)
    n_false_final = sum(1 for v in todos_registros.values() if v.get("Informe generado") == False)
    print(f"  🔍 DEBUG aplicar_cambios: Después de preservar (True={n_true_final}, False={n_false_final})")
    
    # =========================================================
    # PASO 4: Reconstruir DataFrame
    # =========================================================
    df_resultado = pd.DataFrame(list(todos_registros.values()))
    
    # Asegurar que todas las columnas existen
    for col in config.COLUMNAS_DF_GENERAL:
        if col not in df_resultado.columns:
            df_resultado[col] = ""
    
    # Reordenar columnas
    columnas_ordenadas = [c for c in config.COLUMNAS_DF_GENERAL if c in df_resultado.columns]
    otras_columnas = [c for c in df_resultado.columns if c not in columnas_ordenadas]
    df_resultado = df_resultado[columnas_ordenadas + otras_columnas]
    
    return df_resultado


def imprimir_resumen_comparacion(resultado: ResultadoComparacion):
    """
    Imprime un resumen de la comparación en consola.
    """
    print("\n" + "="*60)
    print("📊 RESUMEN DE COMPARACIÓN")
    print("="*60)
    print(f"   🆕 Nuevos registros:        {resultado.total_nuevos}")
    print(f"   ✏️  Correcciones pendientes: {resultado.total_modificados}")
    print(f"   🗑️  Eliminados:              {resultado.total_eliminados}")
    print(f"   ✅ Sin cambios:             {resultado.total_sin_cambios}")
    print(f"   📁 Nuevos Excels/CCM:       {resultado.total_nuevos_excels}")
    print("="*60)
    
    if resultado.total_nuevos_excels > 0:
        print("\n📁 NUEVOS EXCELS DETECTADOS:")
        for excel in resultado.nuevos_excels:
            print(f"   • {excel['se_principal']} - {excel['codigo_ccm']}")
    
    if resultado.total_modificados > 0:
        print(f"\n✏️  REGISTROS CON CORRECCIONES ({resultado.total_modificados}):")
        for i, reg in enumerate(resultado.modificados[:10]):  # Mostrar máx 10
            tag_ant = reg.get("_tag_anterior", "")
            tag_act = reg.get("TAG", "")
            cols = reg.get("_columnas_cambiadas", [])
            
            if tag_ant and tag_ant != tag_act:
                print(f"   {i+1}. TAG: {tag_ant} → {tag_act}")
            else:
                print(f"   {i+1}. TAG: {tag_act}")
            
            if cols:
                print(f"      Columnas: {', '.join(cols[:5])}")
        
        if resultado.total_modificados > 10:
            print(f"   ... y {resultado.total_modificados - 10} más")
