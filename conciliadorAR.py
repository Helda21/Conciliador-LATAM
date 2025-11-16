import pandas as pd
import numpy as np
import re
from io import BytesIO
import os
import json
from datetime import datetime

# ======================================================
# 1. FUNCIONES PARA CARGA Y DETECCIÓN DE FORMATO
# ======================================================

def detectar_formato_real(path):
    """
    Detecta el formato real de un archivo (xlsx/csv) a partir del contenido binario.
    Especialmente útil cuando el archivo tiene una extensión incorrecta.
    """
    try:
        with open(path, "rb") as f:
            signature = f.read(4)
        
        # Firmas típicas de archivos XLSX (ZIP)
        if signature == b"PK\x03\x04":
            return "xlsx"
        
        # Firma típica de CSV no existe, se asume si no es XLSX
        return "csv"
    except Exception as e:
        print(f"Error detectando formato real de {path}: {e}")
        return None


def cargar_archivo_seguro(path, **kwargs):
    """
    Carga un archivo detectando el formato real:
    - Si es xlsx: usa pd.read_excel
    - Si es csv: usa pd.read_csv
    """
    formato_real = detectar_formato_real(path)
    print(f"Formato real detectado para {path}: {formato_real}")
    
    if formato_real == "xlsx":
        # Para Excel, solo pasar parámetros compatibles
        excel_kwargs = {k: v for k, v in kwargs.items() if k in ['sheet_name', 'header', 'usecols']}
        return pd.read_excel(path, **excel_kwargs)
    elif formato_real == "csv":
        # Para CSV, pasar todos los parámetros
        return pd.read_csv(path, **kwargs)
    else:
        raise ValueError(f"No se pudo determinar el formato del archivo: {path}")


# ======================================================
# 2. FUNCIONES DE LIMPIEZA Y NORMALIZACIÓN COMÚN
# ======================================================

def normalizar_columna_cuenta(df, col_name):
    """
    Normaliza una columna de cuenta (NetSuite o BBDD) para facilitar joins:
    - Convierte a string
    - Elimina espacios
    - Puede remover caracteres no numéricos si se requiere
    """
    if col_name not in df.columns:
        raise ValueError(f"La columna '{col_name}' no existe en el DataFrame")
    
    # Convertir a string y limpiar
    df[col_name] = df[col_name].astype(str).str.strip().str.upper()
    
    # Crear columna normalizada sin espacios y sin guiones
    col_norm = f"{col_name}_norm"
    df[col_norm] = df[col_name].str.replace(r"[\s\-]", "", regex=True)
    
    return df


def normalizar_montos(df, cols):
    """
    Convierte columnas a tipo numérico, convirtiendo comas a puntos si es necesario.
    """
    for col in cols:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", ".", regex=False)
                .str.replace(" ", "", regex=False)
            )
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        else:
            print(f"Advertencia: columna {col} no encontrada para normalizar montos.")
    return df


# ======================================================
# 3. CARGA DE ARCHIVOS BBDD Y NETSUITE (CHILE / ARGENTINA)
# ======================================================

def cargar_bbdd_chile(path_bbdd):
    """
    Carga y prepara el archivo de BBDD Chile desde un CSV/Excel
    """
    print(f"Cargando BBDD Chile desde {path_bbdd}")
    
    df = cargar_archivo_seguro(path_bbdd, delimiter=";", encoding="latin-1")
    
    # Normalizar nombres de columnas para evitar problemas
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    
    # Renombrar columnas clave si es necesario
    posibles_cuentas = ['cuenta_id', 'payer_bank_account_id', 'id_cuenta', 'cuenta']
    col_cuenta = None
    for c in posibles_cuentas:
        if c in df.columns:
            col_cuenta = c
            break
    
    if not col_cuenta:
        raise ValueError("No se encontró columna de cuenta en BBDD.")
    
    df.rename(columns={col_cuenta: 'cuenta_id'}, inplace=True)
    
    # Normalizar cuenta_id
    df['cuenta_id'] = df['cuenta_id'].astype(str).str.strip()
    df['cuenta_id_norm'] = df['cuenta_id'].str.replace(r"[\s\-]", "", regex=True)
    
    # Normalizar montos relevantes
    montos = ['payer_commission', 'pol_comision', 'total_commision']
    df = normalizar_montos(df, montos)
    
    return df


def cargar_netsuite_chile(path_ns):
    """
    Carga y prepara el archivo de NetSuite Chile
    """
    print(f"Cargando NetSuite Chile desde {path_ns}")
    
    df = cargar_archivo_seguro(path_ns, sheet_name=0)
    
    # Normalizar nombres de columnas
    df.columns = [c.strip() for c in df.columns]
    
    # Validar columnas necesarias
    columnas_requeridas = ['Account', 'PL Medio Pago', 'PL Cuenta Interfaz', 'Sum of Subtotal', 'Memo (Main)']
    for col in columnas_requeridas:
        if col not in df.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada en NetSuite.")
    
    # Normalizar cuentas
    df['PL_Cuenta_Interfaz'] = df['PL Cuenta Interfaz'].astype(str).str.strip()
    df['PL_Cuenta_Interfaz_norm'] = df['PL_Cuenta_Interfaz'].str.replace(r"[\s\-]", "", regex=True)
    
    # Normalizar montos
    df = normalizar_montos(df, ['Sum of Subtotal'])
    
    return df


def cargar_bbdd_argentina(path_bbdd):
    """
    Carga y prepara el archivo de BBDD Argentina
    """
    print(f"Cargando BBDD Argentina desde {path_bbdd}")
    
    # Determinar formato primero
    formato_real = detectar_formato_real(path_bbdd)
    
    if formato_real == "csv":
        df = pd.read_csv(path_bbdd, encoding="utf-8")
    elif formato_real == "xlsx":
        df = pd.read_excel(path_bbdd)
    else:
        raise ValueError(f"Formato no soportado: {formato_real}")
    
    # Resto del código igual...
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    
    if 'cuenta_id' not in df.columns:
        raise ValueError("No se encontró columna 'cuenta_id' en BBDD Argentina.")
    
    df['cuenta_id'] = df['cuenta_id'].astype(str).str.strip()
    df['cuenta_id_norm'] = df['cuenta_id'].str.replace(r"[\s\-]", "", regex=True)
    
    montos = ['payer_commission', 'pol_comision', 'total_commision']
    df = normalizar_montos(df, montos)
    
    return df


def cargar_netsuite_argentina(path_ns):
    """
    Carga y prepara el archivo de NetSuite Argentina
    """
    print(f"Cargando NetSuite Argentina desde {path_ns}")
    
    df = cargar_archivo_seguro(path_ns, sheet_name=0)
    df.columns = [c.strip() for c in df.columns]
    
    columnas_requeridas = ['Account', 'PL Medio Pago', 'PL Cuenta Interfaz', 'Sum of Subtotal', 'Memo (Main)']
    for col in columnas_requeridas:
        if col not in df.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada en NetSuite Argentina.")
    
    df['PL_Cuenta_Interfaz'] = df['PL Cuenta Interfaz'].astype(str).str.strip()
    df['PL_Cuenta_Interfaz_norm'] = df['PL_Cuenta_Interfaz'].str.replace(r"[\s\-]", "", regex=True)
    
    df = normalizar_montos(df, ['Sum of Subtotal'])
    
    return df


# ======================================================
# 4. CLASIFICACIÓN DE CUENTAS CONTABLES CHILE
# ======================================================

def clasificar_cuentas_contables_cl(df_bbdd):
    """
    Clasifica movimientos en cuentas contables NetSuite:
    - 11205  Mandato de Marcas
    - 11108  Otros pendientes por conciliar
    - 42001  Comisión por transacción (según reglas_movimientos.json)
    - 44007  Otros ingresos por recuperaciones
    """
    df_clasificado = df_bbdd.copy()
    
    # Inicializar columnas de cuentas contables
    cuentas = [
        '11205_Mandato_Marcas',
        '11108_Pendientes_Conciliar',
        '42001_Comision_Transaccion',
        '44007_Otros_Ingresos'
    ]
    
    for c in cuentas:
        df_clasificado[c] = 0.0
    
    # Contadores para seguimiento
    registros_42001_aplicados = 0
    
    # Reglas básicas por tipo de movimiento
    for idx, row in df_clasificado.iterrows():
        tipo_mov = str(row.get('tipos_de_movimiento', '')).strip()
        tipo_tx = str(row.get('tipo_de_transaccion', '')).strip()
        modelo = str(row.get('modelo_de_negocio', '')).strip()
        
        # 11205 - Mandato de Marcas
        if tipo_mov in ['Mandato de Marcas', 'Mandato de Marcas 2']:
            df_clasificado.at[idx, '11205_Mandato_Marcas'] = row['total_commision']
        
        # 11108 - Pendientes por conciliar (dummy, ejemplo)
        if tipo_mov in ['Pendiente por conciliar', 'Otros pendientes']:
            df_clasificado.at[idx, '11108_Pendientes_Conciliar'] = row['total_commision']
        
        # 44007 - Otros ingresos por recuperaciones
        if tipo_mov in ['Mandato de Marcas', 'Cobro por Reintentos']:
            df_clasificado.at[idx, '44007_Otros_Ingresos'] = row['total_commision']
        
        # 42001 - Comision Por Transaccion (PSP + combinaciones válidas)
        if modelo == 'PSP' and (tipo_mov, tipo_tx) in reglas_validas:
            valor = row['payer_commission'] + row['pol_comision']
            if valor != 0:
                df_clasificado.at[idx, '42001_Comision_Transaccion'] = valor
                registros_42001_aplicados += 1
    
    print(f"✅ Chile: Clasificación completada. Registros 42001 aplicados: {registros_42001_aplicados}")
    return df_clasificado


from gestion_relaciones import cargar_relaciones, es_cuenta_protegida, _parse_codigo_from_label

def clasificar_cuentas_contables_ns(df, pais):
    # Cargar relaciones desde JSON
    rels = cargar_relaciones(pais)
    
    # Campos de servicio relevantes para coincidencias
    campos_servicio = ["tipos_de_movimiento","tipo_de_transaccion","medio_de_pago","payment_method_type"]
    
    if 'Account' not in df.columns:
        df['Account'] = ''
    
    for r in rels:
        servicio = (r.get("servicio") or "").strip()
        label = (r.get("cuenta_label") or "").strip()
        if not servicio or not label: 
            continue
        if es_cuenta_protegida(label, pais): 
            continue
        
        codigo = _parse_codigo_from_label(label)
        mask_serv = False
        for c in campos_servicio:
            if c in df.columns:
                mask_serv |= df[c].astype(str).str.contains(servicio, case=False, na=False)
        
        # Solo asignar cuenta cuando aún está vacía
        df.loc[mask_serv & (df['Account'] == ''), 'Account'] = codigo
    
    return df


# ======================================================
# 5. VALIDACIÓN Y CARGA DE REGLAS JSON
# ======================================================

def validar_reglas_json():
    """
    Función para validar que las reglas JSON están bien estructuradas
    """
    try:
        print("\n=== VALIDACIÓN DE REGLAS JSON CHILE ===")
        
        # Verificar archivo
        if not os.path.exists("reglas_movimientos.json"):
            print("❌ Archivo reglas_movimientos.json no encontrado")
            return False
        
        # Cargar y validar estructura
        with open("reglas_movimientos.json", "r", encoding="utf-8") as f:
            reglas = json.load(f)
        
        if not isinstance(reglas, list):
            print("❌ El JSON debe ser una lista")
            return False
        
        campos_requeridos = ["tipo de transaccion", "tipos de movimiento", "Tener en cuenta"]
        reglas_si = 0
        reglas_no = 0
        
        for i, regla in enumerate(reglas, 1):
            if not isinstance(regla, dict):
                print(f"❌ La regla {i} no es un objeto JSON")
                return False
            
            # Validar campos requeridos
            for campo in campos_requeridos:
                if campo not in regla:
                    print(f"❌ La regla {i} no tiene el campo requerido: {campo}")
                    return False
            
            # Contar si se tendrá en cuenta o no
            tener_en_cuenta = regla["Tener en cuenta"].strip().lower()
            if tener_en_cuenta == "si":
                reglas_si += 1
            elif tener_en_cuenta == "no":
                reglas_no += 1
            else:
                print(f"❌ La regla {i} tiene un valor inválido en 'Tener en cuenta': {tener_en_cuenta}")
                return False
        
        print(f"✅ JSON válido: {len(reglas)} reglas totales")
        print(f"✅ Reglas a aplicar (Si): {reglas_si}")
        print(f"✅ Reglas a excluir (No): {reglas_no}")
        
        # Mostrar muestra de reglas que se aplicarán
        print("\nReglas que se aplicarán para 42001:")
        for i, regla in enumerate([r for r in reglas if r["Tener en cuenta"].strip().lower() == "si"][:10]):
            print(f"  {i+1}. {regla['tipo de transaccion']} + {regla['tipos de movimiento']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error validando reglas: {e}")
        return False


def cargar_reglas_movimientos(path="reglas_movimientos.json"):
    """
    Carga las combinaciones válidas (tipos_de_movimiento, tipo_de_transaccion)
    desde reglas_movimientos.json donde 'Tener en cuenta' == 'si'.
    Devuelve un set de tuplas.
    """
    reglas_validas_local = set()

    if not os.path.exists(path):
        print(f"⚠️ Archivo '{path}' no encontrado. No se cargarán reglas dinámicas.")
        return reglas_validas_local

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        print("⚠️ reglas_movimientos.json debe ser una lista de objetos.")
        return reglas_validas_local

    for regla in data:
        try:
            tener_en_cuenta = str(regla.get("Tener en cuenta", "")).strip().lower()
            if tener_en_cuenta != "si":
                continue

            tipo_tx = str(regla.get("tipo de transaccion", "")).strip()
            tipo_mov = str(regla.get("tipos de movimiento", "")).strip()

            if tipo_tx and tipo_mov:
                reglas_validas_local.add((tipo_mov, tipo_tx))
        except Exception:
            continue

    print(f"✅ Cargadas {len(reglas_validas_local)} reglas válidas desde '{path}'")
    return reglas_validas_local


try:
    reglas_validas = cargar_reglas_movimientos()
except Exception as e:
    print(f"⚠️ Error cargando reglas_movimientos.json: {e}")
    reglas_validas = set()


def diagnosticar_carga_reglas():
    """
    Diagnóstico rápido de reglas_movimientos.json y de la variable global reglas_validas.
    """
    print("\n=== DIAGNÓSTICO DE CARGA DE REGLAS ===")
    validar_reglas_json()
    global reglas_validas
    if not reglas_validas:
        reglas_validas = cargar_reglas_movimientos()
    print(f"Reglas válidas actualmente en memoria: {len(reglas_validas)}")


# ======================================================
# 6. MAPEO DE MEDIOS DE PAGO (JSON)
# ======================================================

def cargar_mapeo_medios_pago(path="medios_pago.json"):
    """
    Carga el archivo medios_pago.json que contiene el mapeo estático de medios
    de pago y configuraciones de fuzzy matching.
    """
    if not os.path.exists(path):
        print(f"⚠️ Archivo {path} no encontrado. Se usará un mapeo básico.")
        return crear_mapeo_por_defecto()
    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return data


def crear_mapeo_por_defecto():
    """
    Crea mapeo por defecto si no existe el JSON
    """
    return {
        "version": "1.0",
        "ultima_actualizacion": "2024-01-15",
        "mapeos_estaticos": {
            "MASTERCARD": ["MASTER CARD", "MC"],
            "VISA": ["VISA"],
            "AMEX": ["AMEX", "AMERICAN EXPRESS"],
            "MANDATO DE MARCAS": ["MANDATO MARCAS", "MANDATE"],
            "REVENUE_FX": ["REVENUE-FX", "REVENUE FX"],
            "- NONE -": ["NONE", "SIN MEDIO"]
        },
        "config_fuzzy": {
            "umbral_minimo": 80,
            "usar_fuzzy": True,
            "scorer": "token_sort_ratio"
        }
    }


def encontrar_coincidencias_fuzzy(medios_bbdd, medios_ns, umbral=80):
    """
    Encuentra coincidencias fuzzy entre medios de pago no mapeados.
    Requiere el paquete 'thefuzz'. Si no está instalado, se informa claramente.
    """
    try:
        from thefuzz import process, fuzz
    except ImportError:
        raise ImportError(
            "El paquete 'thefuzz' no está instalado. "
            "Instálalo con: pip install \"thefuzz[speedup]\""
        )

    mapeo = {}
    medios_ns_restantes = set(medios_ns)

    print("🔍 Aplicando Fuzzy Matching...")

    for medio_ns in medios_ns:
        if not medio_ns or str(medio_ns).strip() == "":
            continue

        mejor_coincidencia, score = process.extractOne(
            medio_ns,
            medios_bbdd,
            scorer=fuzz.token_sort_ratio
        )

        if score >= umbral and mejor_coincidencia:
            mapeo[medio_ns] = mejor_coincidencia
            medios_ns_restantes.discard(medio_ns)
            print(f"   ✅ '{medio_ns}' → '{mejor_coincidencia}' (score: {score})")

    total = len(medios_ns)
    exitosos = len(mapeo)

    print("📊 Resultados Fuzzy:")
    print(f"   - Coincidencias encontradas: {exitosos}/{total}")
    if total > 0:
        print(f"   - Efectividad: {(exitosos/total*100):.1f}%")
    else:
        print("   - Efectividad: 0%")

    if medios_ns_restantes:
        print(f"   - Medios sin coincidencia: {list(medios_ns_restantes)}")

    return mapeo


def conciliar_medios_pago_con_fuzzy(df_bbdd, df_ns, pais="CL"):
    """
    Concilia medios de pago usando mapeo estático + fuzzy matching
    Mejoras:
    - Normalización robusta de cuenta_id (similar a conciliadorCL.py)
    - Match por cuenta_id + medio de pago
    - Cálculo de diferencias con tolerancia
    - Logging mejorado
    """
    print("=" * 60)
    print(f"CONCILIACIÓN DE MEDIOS DE PAGO - {pais}")
    print("=" * 60)

    # Cargar configuración
    config = cargar_mapeo_medios_pago()
    mapeos_estaticos = config.get("mapeos_estaticos", {})
    config_fuzzy = config.get("config_fuzzy", {})

    umbral_fuzzy = config_fuzzy.get("umbral_minimo", 80)
    usar_fuzzy = config_fuzzy.get("usar_fuzzy", True)

    # ---------------------------
    # FUNCIÓN DE NORMALIZACIÓN DE CUENTA_ID (similar a CL)
    # ---------------------------
    def norm_account(x):
        if pd.isna(x):
            return None
        s = str(x).strip()
        if s.lower() in {"nan", "none", ""}:
            return None
        s = s.replace(",", "").replace("-", "").replace(" ", "")
        if s.endswith(".0"):
            s = s[:-2]
        if s.replace(".", "", 1).isdigit():
            try:
                f = float(s)
                if f.is_integer():
                    s = str(int(f))
            except:
                pass
        return s

    # ---------------------------
    # Detectar columna de medio de pago en BBDD
    # ---------------------------
    col_medio_bbdd = None
    for c in ['medio_de_pago', 'metodo_de_pago', 'payment_method', 'payment_method_type']:
        if c in df_bbdd.columns:
            col_medio_bbdd = c
            break
    if not col_medio_bbdd:
        raise ValueError(
            "No se encontró columna de medio de pago en BBDD. "
            "Agrega 'medio_de_pago' o una de las alternativas "
            "['metodo_de_pago','payment_method','payment_method_type']."
        )
    
    print(f"ℹ️ Usando '{col_medio_bbdd}' como columna de medio de pago en BBDD")

    # ---------------------------
    # 1. NORMALIZACIÓN DE CUENTA_ID EN BBDD
    # ---------------------------
    df_bbdd = df_bbdd.copy()
    df_ns = df_ns.copy()
    
    # Validar que cuenta_id existe en BBDD
    if 'cuenta_id' not in df_bbdd.columns:
        alternativas = ['merchant_id', 'id_merchant', 'cuenta', 'account_id', 'payer_bank_account_id']
        for alt in alternativas:
            if alt in df_bbdd.columns:
                df_bbdd['cuenta_id'] = df_bbdd[alt]
                print(f"ℹ️ Usando '{alt}' como cuenta_id en BBDD")
                break
    
    if 'cuenta_id' not in df_bbdd.columns:
        raise ValueError("❌ No se encontró cuenta_id en BBDD ni alternativas")
    
    # Normalizar cuenta_id en BBDD
    df_bbdd['cuenta_id_norm'] = df_bbdd['cuenta_id'].map(norm_account)
    
    # Validar que total_commision existe
    if 'total_commision' not in df_bbdd.columns:
        alternativas = ['comision', 'commission', 'valor', 'amount', 'monto']
        for alt in alternativas:
            if alt in df_bbdd.columns:
                df_bbdd['total_commision'] = df_bbdd[alt]
                print(f"ℹ️ Usando '{alt}' como total_commision en BBDD")
                break
    
    if 'total_commision' not in df_bbdd.columns:
        raise ValueError("❌ No se encontró total_commision en BBDD ni alternativas")
    
    # Normalizar montos BBDD
    df_bbdd['total_commision'] = pd.to_numeric(df_bbdd['total_commision'], errors='coerce').fillna(0)
    
    # ---------------------------
    # 2. NORMALIZACIÓN DE CUENTA_ID EN NETSUITE
    # ---------------------------
    # Validar columnas NetSuite
    columnas_requeridas = {
        'PL Cuenta Interfaz': ['PL Cuenta Interfaz', 'Cuenta Interfaz', 'Account ID', 'Merchant ID', 'cuenta_id'],
        'PL Medio Pago': ['PL Medio Pago', 'Medio Pago', 'Payment Method', 'Metodo Pago'],
        'Sum of Subtotal': ['Sum of Subtotal', 'Sum of Total', 'Subtotal', 'Total', 'Amount', 'Monto', 'Valor', 'Valor Neto'],
        'Document Number': ['Document Number', 'Número Documento', 'Documento', 'Numero Documento'],
        'Memo (Main)': ['Memo (Main)', 'Memo', 'Description', 'Descripción'], # Añadir Memo (Main)
    }
    
    for target, alternativas in columnas_requeridas.items():
        if target not in df_ns.columns:
            for alt in alternativas:
                if alt in df_ns.columns:
                    df_ns[target] = df_ns[alt]
                    print(f"ℹ️ Usando '{alt}' como '{target}' en NetSuite")
                    break
        if target not in df_ns.columns:
            if target == 'Document Number':
                df_ns[target] = ''
                print(f"ℹ️ Creando columna vacía para '{target}'")
            elif target == 'Memo (Main)':
                df_ns[target] = ''
                print(f"ℹ️ Creando columna vacía para '{target}'")
            else:
                raise ValueError(f"❌ Falta columna '{target}' en NetSuite")
    
    # Filtrar "Overall Total" si existe columna Date
    if 'Date' in df_ns.columns:
        df_ns = df_ns[df_ns['Date'].astype(str).str.strip().str.upper() != "OVERALL TOTAL"]
    
    # ---------------------------
    # 2.1 EXTRACCIÓN DE MEDIOS DE PAGO DESDE MEMO (MAIN)
    # ---------------------------
    print("🔍 Extrayendo medios de pago desde 'Memo (Main)'...")
    
    def extract_medio_from_memo(row):
        # Valor que viene de NetSuite
        pl_medio = str(row.get('PL Medio Pago', '')).strip().upper()

        # Si el medio YA es algo válido, lo respetamos
        # (no tocamos cuando ya viene bien seteado)
        if pl_medio and pl_medio not in {
            "NAN", "NONE", "N/A", "SIN MEDIO", "- NONE -", "-NONE-"
        }:
            return pl_medio

        # Si está vacío o es NONE, miramos el Memo (Main)
        memo = str(row.get('Memo (Main)', '')).strip().upper()

        # Patrones a buscar en Memo
        if "MANDATO DE MARCAS" in memo:
            return "MANDATO DE MARCAS"

        if "COSTO ADMINISTRATIVO" in memo:
            return "COSTO ADMINISTRATIVO"

        # Ingresos FX / Revenue FX
        if "INGRESOS FX" in memo or "REVENUE FX" in memo or "REVENUE_FX" in memo:
            return "REVENUE_FX"

        # Si no se encontró nada, devolvemos lo que venía
        return pl_medio
        
    # Crear una nueva columna temporal para el medio de pago final de NetSuite
    df_ns['PL_Medio_Pago_Extraido'] = df_ns.apply(extract_medio_from_memo, axis=1)
    df_ns['PL Medio Pago'] = df_ns['PL_Medio_Pago_Extraido']
    
    # Normalizar cuenta_id en NetSuite
    df_ns['PL_Cuenta_Interfaz_norm'] = df_ns['PL Cuenta Interfaz'].map(norm_account)
    
    # Normalizar montos NetSuite
    df_ns['Valor_NetSuite'] = pd.to_numeric(df_ns['Sum of Subtotal'], errors='coerce').fillna(0)
    df_ns['Document Number'] = df_ns['Document Number'].fillna('').astype(str)
    
    # ---------------------------
    # 3. NORMALIZACIÓN DE MEDIOS DE PAGO
    # ---------------------------
    def norm_medio(x):
        if pd.isna(x):
            return ""
        s = str(x).strip().upper()
        s = " ".join(s.split())  # Eliminar espacios extras

        # Primero buscar en mapeos estáticos
        for destino, variantes in mapeos_estaticos.items():
            if s in variantes or s == destino:
                return destino

        return s

    df_bbdd['medio_norm'] = df_bbdd[col_medio_bbdd].map(norm_medio)
    df_ns['PL_Medio_Pago_Norm'] = df_ns['PL Medio Pago'].map(norm_medio)
    
    # Asegurarse de que los medios de pago no mapeados se basen en la columna PL Medio Pago (que ahora incluye la extracción de Memo)

    # ---------------------------
    # 4. AGREGAR FUZZY MATCHING PARA MEDIOS NO MAPEADOS
    # ---------------------------
    if usar_fuzzy:
        medios_bbdd_no_mapeados = df_bbdd[
            df_bbdd['medio_norm'] == df_bbdd[col_medio_bbdd].str.upper()
        ]['medio_norm'].unique()

        # La columna 'PL Medio Pago' ya fue actualizada con la extracción de Memo (Main)
        # y contiene el valor final antes de la normalización estática.
        # Por lo tanto, la comparación debe ser contra la columna original 'PL Medio Pago'
        # que ahora contiene el valor extraído.
        medios_ns_no_mapeados = df_ns[
            df_ns['PL_Medio_Pago_Norm'] == df_ns['PL Medio Pago'].str.upper()
        ]['PL_Medio_Pago_Norm'].unique()

        print(f"\n🔍 Fuzzy Matching:")
        print(f"   - Medios no mapeados BBDD: {len(medios_bbdd_no_mapeados)}")
        print(f"   - Medios no mapeados NS: {len(medios_ns_no_mapeados)}")

        # Aplicar fuzzy matching solo a los no mapeados
        mapeo_fuzzy = encontrar_coincidencias_fuzzy(
            medios_bbdd_no_mapeados,
            medios_ns_no_mapeados,
            umbral_fuzzy
        )

        if mapeo_fuzzy:
            df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm'].map(
                lambda x: mapeo_fuzzy.get(x, x)
            )
        else:
            df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm']
    else:
        df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm']

    # ---------------------------
    # 5. AGRUPAR POR CUENTA_ID + MEDIO DE PAGO
    # ---------------------------
    print(f"\n📊 Agrupando datos...")
    
    bbdd_agrupado = (
        df_bbdd
        .groupby(['cuenta_id_norm', 'medio_norm'], dropna=False)
        .agg(Valor_BBDD=('total_commision', 'sum'))
        .reset_index()
        .rename(columns={'cuenta_id_norm': 'cuenta_id', 'medio_norm': 'Medio_Pago_BBDD'})
    )
    
    print(f"   - BBDD agrupado: {len(bbdd_agrupado)} registros")

    ns_agrupado = (
        df_ns
        .groupby(['PL_Cuenta_Interfaz_norm', 'PL_Medio_Pago_Final'], dropna=False)
        .agg(
            Valor_NetSuite=('Valor_NetSuite', 'sum'),
            Document_Number=('Document Number', lambda x: '|'.join([s for s in x if str(s).strip()]))
        )
        .reset_index()
        .rename(columns={
            'PL_Cuenta_Interfaz_norm': 'PL_Cuenta_Interfaz',
            'PL_Medio_Pago_Final': 'PL_Medio_Pago',
            'Document_Number': 'Document Number'
        })
    )
    
    print(f"   - NetSuite agrupado: {len(ns_agrupado)} registros")

    # ---------------------------
    # 6. MERGE CON OUTER JOIN
    # ---------------------------
    print(f"\n🔗 Realizando merge...")
    
    conciliacion = pd.merge(
        bbdd_agrupado, ns_agrupado,
        left_on=['cuenta_id', 'Medio_Pago_BBDD'],
        right_on=['PL_Cuenta_Interfaz', 'PL_Medio_Pago'],
        how='outer', indicator=True
    )
    
    # Logging de resultados de merge
    matches = conciliacion['_merge'].value_counts()
    print(f"   - ✅ Matches exitosos (both): {matches.get('both', 0)}")
    print(f"   - ⚠️ Solo en BBDD (left_only): {matches.get('left_only', 0)}")
    print(f"   - ⚠️ Solo en NetSuite (right_only): {matches.get('right_only', 0)}")

    # ---------------------------
    # 7. CALCULAR DIFERENCIAS CON TOLERANCIA
    # ---------------------------
    conciliacion['Valor_BBDD'] = pd.to_numeric(conciliacion['Valor_BBDD'], errors='coerce').fillna(0)
    conciliacion['Valor_NetSuite'] = pd.to_numeric(conciliacion['Valor_NetSuite'], errors='coerce').fillna(0)
    conciliacion['Diferencia'] = conciliacion['Valor_NetSuite'] - conciliacion['Valor_BBDD']
    
    # Aplicar tolerancia de ±0.6 (similar a CL)
    conciliacion['Diferencia'] = conciliacion['Diferencia'].apply(
        lambda x: 0.0 if -0.6 <= x <= 0.6 else x
    ).round(2)
    
    # ---------------------------
    # 8. ORDENAR Y FORMATEAR SALIDA
    # ---------------------------
    conciliacion = conciliacion.sort_values(
        by=['cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago'],
        na_position='last'
    )
    
    # Seleccionar columnas finales en el orden correcto
    columnas_finales = [
        'cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago',
        'Document Number', 'Valor_BBDD', 'Valor_NetSuite', 'Diferencia'
    ]
    conciliacion = conciliacion[[c for c in columnas_finales if c in conciliacion.columns]]
    
    # Eliminar columna _merge si existe
    if '_merge' in conciliacion.columns:
        conciliacion = conciliacion.drop(columns=['_merge'])
    
    # ---------------------------
    # 9. RESUMEN FINAL
    # ---------------------------
    print(f"\n💰 Resumen de valores:")
    total_bbdd = conciliacion['Valor_BBDD'].sum()
    total_ns = conciliacion['Valor_NetSuite'].sum()
    total_dif = conciliacion['Diferencia'].sum()
    
    print(f"   - Total BBDD: ${total_bbdd:,.2f}")
    print(f"   - Total NetSuite: ${total_ns:,.2f}")
    print(f"   - Diferencia Total: ${total_dif:,.2f}")
    
    con_dif = len(conciliacion[conciliacion['Diferencia'] != 0])
    sin_dif = len(conciliacion[conciliacion['Diferencia'] == 0])
    
    print(f"\n📈 Diferencias:")
    print(f"   - Con diferencias: {con_dif}")
    print(f"   - Sin diferencias: {sin_dif}")
    
    if len(conciliacion) > 0:
        precision = (sin_dif / len(conciliacion)) * 100
        print(f"   - Precisión: {precision:.1f}%")
    
    print(f"\n✅ {pais}: Conciliación de medios de pago completada: {len(conciliacion)} registros")
    print("=" * 60 + "\n")
    
    return conciliacion


# ======================================================
# 7. CONCILIACIÓN CUENTAS CONTABLES Y CONCEPTOS (CHILE)
# ======================================================

def conciliar_medios_pago_cl(df_bbdd, df_ns):
    """
    Conciliación simplificada de medios de pago Chile, usando el mapeo con fuzzy.
    """
    return conciliar_medios_pago_con_fuzzy(df_bbdd, df_ns, pais="CL")


def conciliar_cuentas_contables_cl(df_bbdd_clasificado, df_ns_procesado):
    """
    Concilia cuentas contables (suma de columnas contables BBDD vs NetSuite)
    """
    # Agrupar BBDD por Account
    cols_contables = [
        '11205_Mandato_Marcas',
        '11108_Pendientes_Conciliar',
        '42001_Comision_Transaccion',
        '44007_Otros_Ingresos'
    ]
    
    bbdd_cta = df_bbdd_clasificado.copy()
    bbdd_cta = bbdd_cta.melt(
        id_vars=['cuenta_id_norm'],
        value_vars=cols_contables,
        var_name='Cuenta_Contable',
        value_name='Valor_BBDD'
    )
    
    bbdd_cta = bbdd_cta[bbdd_cta['Valor_BBDD'] != 0]
    bbdd_agrupado = bbdd_cta.groupby('Cuenta_Contable', as_index=False)['Valor_BBDD'].sum()
    
    ns_agrupado = df_ns_procesado.groupby('Account', as_index=False)['Sum of Subtotal'].sum()
    ns_agrupado.rename(columns={'Account': 'Cuenta_Contable'}, inplace=True)
    
    conciliacion = pd.merge(
        bbdd_agrupado,
        ns_agrupado,
        on='Cuenta_Contable',
        how='outer',
        indicator=True
    )
    
    conciliacion['Diferencia'] = conciliacion['Valor_BBDD'].fillna(0) - conciliacion['Sum of Subtotal'].fillna(0)
    
    return conciliacion


def conciliacion_concepto_cl(df_bbdd_clasificado, df_ns_procesado):
    """
    Conciliación por concepto:
    - En BBDD se puede usar tipos_de_movimiento o similar
    - En NS se usa Memo (Main)
    """
    # BBDD: agrupar por tipos_de_movimiento
    col_concepto_bbdd = 'tipos_de_movimiento' if 'tipos_de_movimiento' in df_bbdd_clasificado.columns else None
    if not col_concepto_bbdd:
        raise ValueError("No se encontró columna 'tipos_de_movimiento' en BBDD para conciliación por concepto.")
    
    df_bbdd_clasificado[col_concepto_bbdd] = df_bbdd_clasificado[col_concepto_bbdd].astype(str).str.strip()
    bbdd_concepto = df_bbdd_clasificado.groupby(col_concepto_bbdd, as_index=False)['total_commision'].sum()
    bbdd_concepto.rename(columns={col_concepto_bbdd: 'Concepto', 'total_commision': 'Valor_BBDD'}, inplace=True)
    
    df_ns_procesado['Memo (Main)'] = df_ns_procesado['Memo (Main)'].astype(str).str.strip()
    ns_concepto = df_ns_procesado.groupby('Memo (Main)', as_index=False)['Sum of Subtotal'].sum()
    ns_concepto.rename(columns={'Memo (Main)': 'Concepto', 'Sum of Subtotal': 'Valor_NetSuite'}, inplace=True)
    
    conciliacion = pd.merge(
        bbdd_concepto,
        ns_concepto,
        on='Concepto',
        how='outer',
        indicator=True
    )
    
    conciliacion['Diferencia'] = conciliacion['Valor_BBDD'].fillna(0) - conciliacion['Valor_NetSuite'].fillna(0)
    
    return conciliacion


# ======================================================
# 8. FLUJOS DE ALTO NIVEL: CHILE / ARGENTINA
# ======================================================

def conciliar_archivos_chile(path_bbdd, path_ns):
    """
    Flujo completo de conciliación para Chile
    """
    df_bbdd = cargar_bbdd_chile(path_bbdd)
    df_ns = cargar_netsuite_chile(path_ns)
    
    df_bbdd_clasificado = clasificar_cuentas_contables_cl(df_bbdd)
    df_ns_procesado = clasificar_cuentas_contables_ns(df_ns, pais="CL")
    
    conc_medios = conciliar_medios_pago_cl(df_bbdd_clasificado, df_ns_procesado)
    conc_cuentas = conciliar_cuentas_contables_cl(df_bbdd_clasificado, df_ns_procesado)
    conc_conceptos = conciliacion_concepto_cl(df_bbdd_clasificado, df_ns_procesado)
    
    conc_conceptos = conciliacion_concepto_ar(df_bbdd_clasificado, df_ns_procesado)
    
    return {
        "bbdd_clasificado": df_bbdd_clasificado,
        "ns_procesado": df_ns_procesado,
        "conciliacion_medios_pago": conc_medios,
        "conciliacion_cuentas_contables": conc_cuentas,
        "conciliacion_conceptos": conc_conceptos,
    }


def conciliar_archivos_ar(path_bbdd, path_ns):
    """
    Flujo completo de conciliación para Argentina.

    Devuelve las mismas claves que CL y además incluye el total de
    payer_commission para las cuentas especiales (546194, 809066, 536344).
    """
    print("=== INICIANDO CONCILIACIÓN ARGENTINA ===")

    # 1) Cargar archivos
    df_bbdd = cargar_bbdd_argentina(path_bbdd)
    df_ns = cargar_netsuite_argentina(path_ns)

    # 2) Clasificar / procesar
    df_bbdd_clasificado = clasificar_cuentas_contables_ar(df_bbdd)
    df_ns_procesado = clasificar_cuentas_contables_ns(df_ns, pais="AR")

    # 3) Conciliaciones
    conc_medios = conciliar_medios_pago_ar(df_bbdd_clasificado, df_ns_procesado)
    conc_cuentas = conciliar_cuentas_contables_ar(df_bbdd_clasificado, df_ns_procesado)
    conc_conceptos = conciliacion_concepto_ar(df_bbdd_clasificado, df_ns_procesado)

    # 4) Total payer_commission para cuentas especiales
    cuentas_especiales = ['546194', '809066', '536344']
    total_payer_commission = 0.0

    try:
        df_bbdd_clasificado['cuenta_id'] = df_bbdd_clasificado['cuenta_id'].astype(str).str.strip()
        if 'payer_commission' in df_bbdd_clasificado.columns:
            mask_pc = df_bbdd_clasificado['cuenta_id'].isin(cuentas_especiales)
            total_payer_commission = float(df_bbdd_clasificado.loc[mask_pc, 'payer_commission'].sum())
        else:
            print("⚠️ 'payer_commission' no está en df_bbdd_clasificado; total será 0.")
    except Exception as e:
        print(f"⚠️ Error calculando total payer_commission: {e}")

    # 5) Armar resumen con claves que usa la UI
    resumen = {
        "medios_pago": conc_medios,
        "cuentas_contables": conc_cuentas,
        "conciliacion_concepto": conc_conceptos,
        "bbdd_original": df_bbdd,
        "bbdd_clasificado": df_bbdd_clasificado,
        "netsuite_procesado": df_ns_procesado,

        # info especial payer_commission
        "payer_commission_total": total_payer_commission,
        "payer_commission_cuentas": cuentas_especiales,

        # alias (por si en algún lado se usan aún estos nombres)
        "conciliacion_medios_pago": conc_medios,
        "conciliacion_cuentas_contables": conc_cuentas,
        "conciliacion_conceptos": conc_conceptos,
        "ns_procesado": df_ns_procesado,
    }

    print("=== CONCILIACIÓN ARGENTINA COMPLETADA ===")
    print(f"Payer_commission cuentas especiales: {total_payer_commission:,.2f}")

    return resumen


# ======================================================
# 9. TEST RÁPIDO PARA VALIDAR FLOW CHILE
# ======================================================

def test_conciliacion_cl():
    """
    Test rápido (de ejemplo) para Chile.
    Ajusta rutas según tus archivos locales.
    """
    try:
        path_bbdd = "bbdd_chile.csv"
        path_ns = "netsuite_chile.xlsx"
        
        if not os.path.exists(path_bbdd) or not os.path.exists(path_ns):
            print("⚠️ Archivos de prueba no encontrados. Solo se validará reglas JSON.")
            validar_reglas_json()
            return
        
        resultado = conciliar_archivos_chile(path_bbdd, path_ns)
        
        print("\n=== RESUMEN TEST CHILE ===")
        for k, v in resultado.items():
            if isinstance(v, pd.DataFrame):
                print(f"{k}: {len(v)} filas")
            else:
                print(f"{k}: {type(v)}")
        
        return resultado
    
    except Exception as e:
        print(f"❌ Error en test_conciliacion_cl: {e}")


# ======================================================
# 10. WRAPPERS PARA ARGENTINA (REUTILIZAN LÓGICA CHILE)
# ======================================================

# -------------------------------------------------------------------
# WRAPPERS PARA ARGENTINA (actualmente reutilizan la lógica de Chile)
# -------------------------------------------------------------------

def clasificar_cuentas_contables_ar(df_bbdd):
    """
    Wrapper: reutiliza la lógica de clasificación de Chile para Argentina.
    """
    print("AR: Clasificando cuentas contables (usando lógica CL)...")
    return clasificar_cuentas_contables_cl(df_bbdd)


def conciliar_medios_pago_ar(df_bbdd, df_ns_procesado):
    """
    Concilia medios de pago para Argentina usando fuzzy matching.
    
    Args:
        df_bbdd: DataFrame con datos de BBDD Argentina
        df_ns_procesado: DataFrame con datos de NetSuite Argentina procesado
    
    Returns:
        DataFrame con conciliación de medios de pago con estructura:
        - cuenta_id
        - PL_Cuenta_Interfaz
        - Medio_Pago_BBDD
        - PL_Medio_Pago
        - Document Number
        - Valor_BBDD
        - Valor_NetSuite
        - Diferencia
    """
    print("\n" + "#" * 60)
    print("# ARGENTINA: CONCILIACIÓN DE MEDIOS DE PAGO CON FUZZY MATCHING")
    print("#" * 60 + "\n")
    
    # Llamar a la función mejorada con fuzzy matching
    resultado = conciliar_medios_pago_con_fuzzy(df_bbdd, df_ns_procesado, pais="AR")
    
    return resultado


def conciliar_cuentas_contables_ar(df_bbdd_clasificado, df_ns_procesado):
    """
    Wrapper: reutiliza la conciliación de cuentas contables de Chile para Argentina.
    """
    print("AR: Conciliando cuentas contables (usando lógica CL)...")
    return conciliar_cuentas_contables_cl(df_bbdd_clasificado, df_ns_procesado)


def conciliacion_concepto_ar(df_bbdd_clasificado, df_ns_procesado):
    """
    Wrapper: reutiliza la conciliación por concepto de Chile para Argentina.
    """
    print("AR: Conciliación por concepto (usando lógica CL)...")
    return conciliacion_concepto_cl(df_bbdd_clasificado, df_ns_procesado)


# ======================================================
# 11. MAIN
# ======================================================

if __name__ == "__main__":
    diagnosticar_carga_reglas()
    test_conciliacion_cl()