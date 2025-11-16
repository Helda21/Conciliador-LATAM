import pandas as pd
import numpy as np
import re
from io import BytesIO
from pathlib import Path

def leer_archivo_universal(path):
    """
    Lee archivos de datos automáticamente detectando el formato:
    - CSV (con diferentes separadores)
    - Excel .xlsx (moderno)
    - Excel .xls (97-2003)
    """
    try:
        # Convertir a Path para manejo más fácil
        archivo = Path(path)
        
        # Verificar que el archivo existe
        if not archivo.exists():
            raise FileNotFoundError(f"El archivo no existe: {path}")
        
        # Obtener la extensión del archivo
        extension = archivo.suffix.lower()
        
        print(f"Intentando leer archivo: {archivo.name} (extensión: {extension})")
        
        # Intentar leer según la extensión
        if extension == '.csv':
            return leer_csv(path)
        
        elif extension in ['.xlsx', '.xlsm', '.xlsb']:
            return leer_excel_moderno(path)
        
        elif extension == '.xls':
            return leer_excel_antiguo(path)
        
        else:
            # Si no reconoce la extensión, intentar todos los métodos
            print(f"Extensión no reconocida ({extension}). Intentando detectar formato...")
            return detectar_y_leer(path)
            
    except Exception as e:
        raise ValueError(f"Error al leer el archivo '{path}': {str(e)}")

def leer_csv(path):
    """Lee archivos CSV probando diferentes separadores y codificaciones"""
    separadores = [',', ';', '\t', '|']
    codificaciones = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in codificaciones:
        for sep in separadores:
            try:
                df = pd.read_csv(path, sep=sep, encoding=encoding)
                # Verificar que tiene más de una columna (para evitar falsos positivos)
                if df.shape[1] > 1:
                    print(f"CSV leído exitosamente con separador '{sep}' y codificación '{encoding}'")
                    return df
            except:
                continue
    
    # Si ningún separador funcionó, intentar con detección automática
    try:
        df = pd.read_csv(path, sep=None, engine='python', encoding='utf-8')
        print("CSV leído con detección automática de separador")
        return df
    except:
        pass
    
    raise ValueError("No se pudo leer el archivo CSV con ningún separador o codificación")

def leer_excel_moderno(path):
    """Lee archivos Excel modernos (.xlsx, .xlsm, .xlsb)"""
    try:
        df = pd.read_excel(path, engine='openpyxl')
        print("Excel moderno leído exitosamente con openpyxl")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel moderno: {str(e)}")

def leer_excel_antiguo(path):
    """Lee archivos Excel antiguos (.xls)"""
    try:
        df = pd.read_excel(path, engine='xlrd')
        print("Excel antiguo leído exitosamente con xlrd")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel antiguo: {str(e)}")

def detectar_y_leer(path):
    """Intenta leer el archivo probando todos los métodos disponibles"""
    metodos = [
        ("CSV", leer_csv),
        ("Excel moderno", leer_excel_moderno),
        ("Excel antiguo", leer_excel_antiguo)
    ]
    
    errores = []
    
    for nombre_metodo, metodo in metodos:
        try:
            print(f"Intentando leer como {nombre_metodo}...")
            return metodo(path)
        except Exception as e:
            errores.append(f"{nombre_metodo}: {str(e)}")
            continue
    
    # Si ningún método funcionó, mostrar todos los errores
    raise ValueError(f"No se pudo leer el archivo con ningún método:\n" + "\n".join(errores))

# Función mejorada para leer lista de pagadores
def leer_lista_pagadores_ar(path_lista):
    """
    Lee la lista de cuentas ID para Argentina que determinará qué cuentas tienen pagadores
    VERSIÓN MEJORADA con más validaciones
    """
    try:
        print(f"\n📋 CARGANDO LISTA DE PAGADORES AR desde: {path_lista}")
        
        df_lista = leer_archivo_universal(path_lista)
        
        print(f"✅ Archivo leído exitosamente")
        print(f"📊 Columnas encontradas: {list(df_lista.columns)}")
        print(f"📈 Total de filas: {len(df_lista)}")
        
        # Verificar que tiene la columna cuenta_id
        if 'cuenta_id' not in df_lista.columns:
            raise ValueError(f"El archivo de lista debe tener una columna llamada 'cuenta_id'. Columnas encontradas: {list(df_lista.columns)}")
        
        # Mostrar info antes de limpiar
        print(f"🔍 Valores originales (primeros 5): {df_lista['cuenta_id'].head().tolist()}")
        
        # Limpiar y convertir a string los account_id
        cuentas_pagadores = df_lista['cuenta_id'].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True).tolist()
        
        # Remover valores vacíos o None
        cuentas_pagadores = [c for c in cuentas_pagadores if c and c != 'NAN' and c != 'NONE']
        
        print(f"🧹 Valores después de limpiar (primeros 5): {cuentas_pagadores[:5]}")
        print(f"✅ Lista de pagadores AR cargada: {len(cuentas_pagadores)} cuentas válidas")
        
        return cuentas_pagadores
        
    except Exception as e:
        print(f"❌ Error al leer lista de pagadores AR: {str(e)}")
        raise ValueError(f"Error al leer lista de pagadores AR: {str(e)}")

def calcular_pagadores_ar(df_bbdd, cuentas_pagadores):
    """
    Versión FINAL corregida que:
    1. Identifica correctamente cuentas SIN pagadores
    2. Solo marca como "Tiene pagadores" cuando hay valores > 0
    3. Agrupa medios de pago correctamente
    """
    try:
        # ==============================================
        # PASO 1: LIMPIEZA DE DATOS
        # ==============================================
        df_bbdd['account_id'] = df_bbdd['account_id'].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
        
        def limpiar_payer_interest(valor):
            if pd.isna(valor) or valor == '' or valor is None:
                return 0
            valor_str = str(valor).strip()
            if not valor_str:
                return 0
            valor_limpio = re.sub(r'[^\d.-]', '', valor_str)
            if not valor_limpio:
                return 0
            try:
                return float(valor_limpio)
            except ValueError:
                return 0
        
        df_bbdd['payer_interest'] = df_bbdd['payer_interest'].apply(limpiar_payer_interest)
        
        # ==============================================
        # PASO 2: IDENTIFICACIÓN CORRECTA DE PAGADORES
        # ==============================================
        # Crear DataFrame agrupado por cuenta y medio de pago
        df_agrupado = df_bbdd.groupby(
            ['account_id', 'payment_method_main'], 
            as_index=False
        ).agg({
            'payer_interest': 'sum',
            'nombre': 'first'
        })
        
        # Marcar cuentas que están en el listado
        df_agrupado['en_listado'] = df_agrupado['account_id'].isin(cuentas_pagadores)
        
        # Identificar cuentas que REALMENTE tienen pagadores (valor > 0)
        cuentas_con_pago = df_agrupado[
            (df_agrupado['en_listado']) & 
            (df_agrupado['payer_interest'] > 0)
        ]['account_id'].unique().tolist()
        
        # ==============================================
        # PASO 3: CONSTRUCCIÓN DEL TEXTO FINAL
        # ==============================================
        def generar_etiqueta_pagadores(account_id):
            # Caso 1: No está en listado de pagadores
            if account_id not in cuentas_pagadores:
                return "Sin pagadores"
            
            # Caso 2: Está en listado pero no tiene valores > 0
            if account_id not in cuentas_con_pago:
                return "Sin pagadores"
            
            # Caso 3: Tiene valores > 0 - obtener todos sus medios de pago
            medios = df_agrupado[
                (df_agrupado['account_id'] == account_id) & 
                (df_agrupado['payer_interest'] > 0)
            ]
            
            textos = []
            for _, row in medios.iterrows():
                metodo = str(row['payment_method_main']).strip()
                if metodo in ['', 'nan']:
                    metodo = "N/A"
                valor = row['payer_interest'] * 1.21
                textos.append(f"{metodo} (${valor:,.2f})")
            
            return " | ".join(textos) if textos else "Sin pagadores"
        
        # ==============================================
        # PASO 4: APLICAR AL DATAFRAME ORIGINAL
        # ==============================================
        # Crear mapeo account_id -> texto_pagadores
        mapeo_pagadores = {
            cuenta: generar_etiqueta_pagadores(cuenta) 
            for cuenta in df_bbdd['account_id'].unique()
        }
        
        df_bbdd['pagadores'] = df_bbdd['account_id'].map(mapeo_pagadores)
        
        # ==============================================
        # PASO 5: VALIDACIÓN
        # ==============================================
        print("\n" + "="*50)
        print("VALIDACIÓN FINAL:")
        print(f"Total cuentas en listado: {len(cuentas_pagadores)}")
        print(f"Cuentas con pagadores válidos: {len(cuentas_con_pago)}")
        
        # Ejemplo de cuentas marcadas incorrectamente
        incorrectas = df_bbdd[
            (df_bbdd['account_id'].isin(cuentas_pagadores)) & 
            (df_bbdd['pagadores'] == "Sin pagadores")
        ]
        print(f"\nCuentas en listado marcadas como 'Sin pagadores': {len(incorrectas)}")
        if len(incorrectas) > 0:
            print(incorrectas[['account_id', 'payer_interest']].head())
        
        print("\nEjemplo de salida correcta:")
        print(df_bbdd[df_bbdd['pagadores'].str.contains(r'\$', na=False)].head(3).to_string())
        print("="*50)
        
        return df_bbdd
        
    except Exception as e:
        print(f"Error crítico: {str(e)}")
        df_bbdd['pagadores'] = f"Error: {str(e)}"
        return df_bbdd


# Función adicional para validar la lista de pagadores
def validar_lista_pagadores(path_lista):
    """
    Valida y muestra información sobre la lista de pagadores
    """
    try:
        df_lista = leer_archivo_universal(path_lista)
        
        print(f"\nVALIDACIÓN DE LISTA DE PAGADORES:")
        print(f"Archivo: {path_lista}")
        print(f"Columnas encontradas: {list(df_lista.columns)}")
        print(f"Total de registros: {len(df_lista)}")
        
        if 'cuenta_id' in df_lista.columns:
            print(f"Valores únicos en cuenta_id: {df_lista['cuenta_id'].nunique()}")
            print(f"Primeros 5 valores de cuenta_id: {df_lista['cuenta_id'].head().tolist()}")
            
            # Limpiar los valores como se hace en la función principal
            cuentas_limpias = df_lista['cuenta_id'].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
            print(f"Primeros 5 valores LIMPIADOS: {cuentas_limpias.head().tolist()}")
            
            return True
        else:
            print("ERROR: No se encontró la columna 'cuenta_id'")
            return False
            
    except Exception as e:
        print(f"Error validando lista de pagadores: {e}")
        return False

# FUNCIÓN ORIGINAL MODIFICADA - Mantener compatibilidad hacia atrás
def leer_archivo_excel(path):
    """
    FUNCIÓN LEGACY: Lee archivos Excel tanto .xlsx como .xls (97-2003)
    AHORA TAMBIÉN SOPORTA CSV
    """
    return leer_archivo_universal(path)

def obtener_medios_pago(path_bbdd):
    """
    Obtiene información de medios de pago desde archivo (CSV, Excel .xls o .xlsx)
    """
    try:
        # Usar la función universal en lugar de pd.read_excel
        df = leer_archivo_universal(path_bbdd)
        
        if not {'payment_method_main', 'tpv'}.issubset(df.columns):
            return {
                'total_medios': 0,
                'detalle_medios': 'Columnas no encontradas'
            }
        
        medios = df.groupby('payment_method_main')['tpv'].agg(['sum', 'count'])
        medios = medios.sort_values('sum', ascending=False)
        
        detalle = "\n".join([
            f"{mp}: ${total:,.2f} ({count} trans)"
            for mp, (total, count) in medios.iterrows()
        ])
        
        return {
            'total_medios': len(medios),
            'detalle_medios': detalle
        }
        
    except Exception as e:
        return {
            'total_medios': 0,
            'detalle_medios': f"Error al procesar: {str(e)}"
        }

def conciliar_archivos(path_ns, path_bbdd, pais=None, tasa_conversion=None, tolerancia=0.05, path_lista_pagadores_ar=None):
    """
    Realiza la conciliación entre archivos de NetSuite y Base de Datos con tolerancia para diferencias pequeñas
    AHORA SOPORTA CSV, EXCEL .XLS Y .XLSX AUTOMÁTICAMENTE
    INCLUYE FUNCIONALIDAD DE PAGADORES PARA ARGENTINA
    
    Parámetros:
    path_ns: Ruta del archivo de NetSuite (CSV, .xls o .xlsx)
    path_bbdd: Ruta del archivo de Base de Datos (CSV, .xls o .xlsx)
    pais: Código de país para conversiones de moneda (opcional)
    tasa_conversion: Tasa de conversión para moneda USD (opcional)
    tolerancia: Margen para considerar diferencias como cero (default 0.05)
    path_lista_pagadores_ar: Ruta del archivo con lista de cuentas pagadoras para AR (opcional)
    
    Retorna:
    DataFrame con el resultado de la conciliación
    """
    try:
        # 1. Leer archivos con soporte UNIVERSAL (CSV, .xls y .xlsx)
        print("=" * 60)
        print("LEYENDO ARCHIVO NETSUITE:")
        df_ns = leer_archivo_universal(path_ns)
        
        print("\nLEYENDO ARCHIVO BASE DE DATOS:")
        df_bbdd = leer_archivo_universal(path_bbdd)
        print("=" * 60)

        # Verificar columnas obligatorias
        required_ns_columns = ["PL Cuenta Interfaz", "TOTAL","Date"]
        
        # Columnas requeridas actualizadas para BBDD
        required_bbdd_columns = ["account_id", "tpv", "merchant_id", "nombre", "type"]
        
        # Columnas opcionales para funcionalidad completa
        optional_bbdd_columns = [
            "month", "day", "country", "currency", "model", "payment_method_main", 
            "t_type", "tpt", "comision", "comision_ach", "comision_pol", 
            "merchant_interest", "payer_interest", "payer_commission", 
            "fee_for_promotion_months_without_interest", 
            "months_without_interest_commision", "pm_network_value"
        ]
        
        for col in required_ns_columns:
            if col not in df_ns.columns:
                raise ValueError(f"Columna '{col}' no encontrada en NetSuite")
        
        for col in required_bbdd_columns:
            if col not in df_bbdd.columns:
                raise ValueError(f"Columna '{col}' no encontrada en BBDD")

        # 2. FUNCIONALIDAD ESPECIAL PARA ARGENTINA - PAGADORES
        if pais == "AR" and path_lista_pagadores_ar:
            try:
                print("\n🇦🇷 PROCESANDO LISTA DE PAGADORES PARA ARGENTINA:")
                cuentas_pagadores = leer_lista_pagadores_ar(path_lista_pagadores_ar)
                df_bbdd = calcular_pagadores_ar(df_bbdd, cuentas_pagadores)
                print(f"✅ Información de pagadores procesada para {len(cuentas_pagadores)} cuentas")
            except Exception as e:
                print(f"⚠️ Error al procesar pagadores AR: {str(e)}")
                df_bbdd['pagadores'] = "Error al cargar lista de pagadores"

        # 3. Limpieza de datos
        def safe_strip(value):
            """Limpia espacios en blanco de strings"""
            if isinstance(value, str):
                return value.strip()
            return value

        # Limpieza para NetSuite
        df_ns = df_ns.apply(lambda col: col.map(safe_strip) if col.dtype == object else col)
        df_ns.columns = df_ns.columns.str.strip()
        
        # Limpieza para BBDD
        df_bbdd = df_bbdd.apply(lambda col: col.map(safe_strip) if col.dtype == object else col)
        df_bbdd.columns = df_bbdd.columns.str.strip()

        # 4. Filtrar filas de totales en NetSuite (más robusto)
        def es_fila_total_ns(fila):
            """Identifica filas que son totales o están vacías"""
            try:
                # Verificar si es la última fila con muchos NaN
                nan_count = fila.isna().sum()
                if nan_count >= 3:  # Ajusta este número según tus datos
                    return True
                
                # Verificar si contiene "total" en cualquier campo
                texto = " ".join(str(x).lower() for x in fila.values if pd.notna(x))
                if "total" in texto:
                    return True
                    
                return False
            except Exception as e:
                print(f"Error analizando fila: {e}")
                return False

        # Aplicar filtro
        mask = df_ns.apply(es_fila_total_ns, axis=1)
        df_ns = df_ns[~mask].copy()

        # 5. Conversión CORRECTA de números con comas decimales
        def convertir_numero(valor):
            """Convierte strings numéricos con formatos diversos a float"""
            if isinstance(valor, (int, float)):
                return float(valor)
            if isinstance(valor, str):
                # Reemplazar puntos como separadores de miles y comas como decimales
                valor = valor.replace('.', '').replace(',', '.')
                try:
                    return float(valor)
                except:
                    return 0.0
            return 0.0

        df_ns["PL Cuenta Interfaz"] = df_ns["PL Cuenta Interfaz"].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
        df_ns["TOTAL"] = df_ns["TOTAL"].apply(convertir_numero)

        # 6. Procesar BBDD
        df_bbdd = df_bbdd[df_bbdd.isnull().sum(axis=1) <= 3]  # Filtrar filas con muchos nulos
        df_bbdd["account_id"] = df_bbdd["account_id"].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
        df_bbdd["tpv"] = df_bbdd["tpv"].apply(convertir_numero)

        # 7. Ajuste de moneda para Perú
        if pais == "PE" and tasa_conversion is not None and "currency" in df_bbdd.columns:
            df_bbdd.loc[df_bbdd["currency"] == "USD", "tpv"] *= tasa_conversion

        # 8. Agrupar BBDD por account_id y marcar cuentas con Transactional_Guarantee
        df_bbdd["es_guarantee"] = df_bbdd["type"].str.contains("Transactional_Guarantee", case=False, na=False)
        
        # Preparar columnas para agrupación
        columnas_agrupacion = ["merchant_id", "account_id", "nombre"]
        columnas_agregacion = {
            "tpv": "sum",
            "es_guarantee": "any"  # True si al menos un registro tiene Transactional_Guarantee
        }
        
        # Agregar columna de pagadores si existe (para AR)
        if 'pagadores' in df_bbdd.columns:
            columnas_agregacion["pagadores"] = "first"  # Tomar el primer valor (debería ser igual para todos los registros del mismo account_id)
        
        df_bbdd_grouped = df_bbdd.groupby(
            columnas_agrupacion, 
            as_index=False
        ).agg(columnas_agregacion)

        # 9. Conciliación
        df_merged = pd.merge(
            df_ns,
            df_bbdd_grouped,
            how="outer",
            left_on="PL Cuenta Interfaz",
            right_on="account_id",
            indicator=True
        )

        # 10. Generar resumen con las columnas necesarias
        columnas_base = [
            "Date","merchant_id", "account_id", "nombre", 
            "Document Number", "TOTAL", "tpv", "es_guarantee"
        ]
        
        # Agregar columna de pagadores si existe
        if 'pagadores' in df_merged.columns:
            columnas_base.append("pagadores")
        
        # Seleccionar solo las columnas que existen
        columnas_disponibles = [col for col in columnas_base if col in df_merged.columns]
        resumen = df_merged[columnas_disponibles + ["_merge"]].copy()
        
        # Calcular diferencia con tolerancia
        diferencia = resumen["TOTAL"] - resumen["tpv"]
        resumen["Diferencia"] = np.where(
            abs(diferencia) <= tolerancia,
            0,  # Considerar como conciliado
            diferencia  # Mantener diferencia real
        )
        
        # Traducir origen a español y agregar columna de garantía
        resumen["Origen"] = resumen["_merge"].map({
            "both": "Está en ambos documentos",
            "left_only": "Solo en NetSuite",
            "right_only": "Solo en Base de Datos"
        })
        
        resumen["Tiene Guarantee"] = np.where(
            resumen["es_guarantee"] == True,
            "Sí",
            "No"
        )
        
        # Renombrar columnas
        columnas_renombradas = {
            "Date": "Fecha",
            "merchant_id": "Merchant ID",
            "account_id": "Cuenta ID",
            "nombre": "Nombre",
            "Document Number": "Documento",
            "TOTAL": "Valor NetSuite",
            "tpv": "Valor BBDD"
        }
        
        # Agregar renombrado de pagadores si existe
        if 'pagadores' in resumen.columns:
            columnas_renombradas["pagadores"] = "Pagadores"
        
        resumen = resumen.rename(columns=columnas_renombradas).round(2)

        # Definir el orden deseado de columnas
        orden_columnas = [
            'Fecha','Merchant ID', 'Cuenta ID', 'Nombre', 'Documento',
            'Valor BBDD','Valor NetSuite', 'Diferencia', 
            'Origen', 'Tiene Guarantee'
        ]
        
        # Agregar Pagadores al orden si existe
        if 'Pagadores' in resumen.columns:
            orden_columnas.append('Pagadores')
        
        # Seleccionar solo las columnas que existen en el DataFrame
        orden_columnas = [col for col in orden_columnas if col in resumen.columns]
        
        # Ordenar por diferencia absoluta (mayores primero) y devolver con columnas ordenadas
        return resumen[orden_columnas].sort_values(by="Diferencia", key=abs, ascending=False)

    except Exception as e:
        print(f"Error durante la conciliación: {str(e)}")
        return pd.DataFrame()

# Función adicional para obtener información del archivo
def info_archivo(path):
    """Devuelve información básica sobre el archivo"""
    archivo = Path(path)
    return {
        'nombre': archivo.name,
        'extension': archivo.suffix.lower(),
        'tamaño_mb': round(archivo.stat().st_size / (1024*1024), 2),
        'existe': archivo.exists()
    }

# Ejemplo de uso
if __name__ == "__main__":
    print("SISTEMA DE CONCILIACIÓN UNIVERSAL CON PAGADORES AR")
    print("Soporta: CSV, Excel .xls (97-2003), Excel .xlsx (moderno)")
    print("Nueva funcionalidad: Pagadores para Argentina")
    print("=" * 60)
    
    # Ejemplo de uso
    try:
        # Estos archivos pueden ser .csv, .xls o .xlsx
        path_netsuite = "datos_netsuite.xlsx"  # o .csv, .xls
        path_bbdd = "datos_bbdd.csv"           # o .xlsx, .xls
        path_lista_ar = "lista_pagadores_ar.xlsx"  # Solo para AR
        
        # Información de archivos
        print("Información de archivos:")
        print(f"NetSuite: {info_archivo(path_netsuite)}")
        print(f"BBDD: {info_archivo(path_bbdd)}")
        
        # Realizar conciliación para Argentina con pagadores
        resultado = conciliar_archivos(
            path_ns=path_netsuite,
            path_bbdd=path_bbdd,
            pais="AR",  # Argentina
            tasa_conversion=None,  # No aplica para AR
            tolerancia=0.05,
            path_lista_pagadores_ar=path_lista_ar  # Lista de cuentas pagadoras
        )
        
        if not resultado.empty:
            print(f"\n✅ Conciliación completada exitosamente!")
            print(f"Total de registros procesados: {len(resultado)}")
            if 'Pagadores' in resultado.columns:
                pagadores_si = len(resultado[resultado['Pagadores'].str.contains('Tiene pagadores', na=False)])
                print(f"Cuentas con pagadores: {pagadores_si}")
            print("\nPrimeros 5 registros:")
            print(resultado.head())
        else:
            print("❌ La conciliación falló o no se encontraron datos")
            
    except Exception as e:
        print(f"❌ Error en el ejemplo: {e}")