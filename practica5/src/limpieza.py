import json
import re
from pathlib import Path

import pandas as pd


TEMA = "reportes_transito"
NOMBRE_ENTRADA = "reportes_transito-ruido_100000.csv"
NOMBRE_SALIDA = f"{TEMA}-limpio.csv"
PAREJA = "Hugo Hernández - Fernando Legaria"
SEED = 55

COL_CATEGORICA = "zona"
COL_NUMERICA_1 = "duracion_incidente_min"
COL_NUMERICA_2 = "vehiculos_afectados"
COL_FECHA = "timestamp"
COL_TELEFONO = "telefono"
COL_EMAIL = "email"

PATRON_EMAIL = r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$"
FORMATO_FECHA_DESTINO = "%Y-%m-%d %H:%M:%S"

MESES = {
    "enero": "01", "febrero": "02", "marzo": "03", "abril": "04",
    "mayo": "05", "junio": "06", "julio": "07", "agosto": "08",
    "septiembre": "09", "octubre": "10", "noviembre": "11", "diciembre": "12",
}
PATRON_FECHA_ESPANOL = r"^\s*(\d{1,2})\s+de\s+(\w+)\s+de\s+(\d{4})\s*$"

# Cada formato de fecha del dataset se reconoce con su regex y se convierte con
# su format exacto, asi ninguna fecha depende de que pandas adivine si el primer
# campo es el dia o el mes. Las fechas en espanol se traducen antes a YYYY-MM-DD.
FORMATOS_FECHA = [
    ("YYYY-MM-DD HH:MM:SS", r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", "%Y-%m-%d %H:%M:%S"),
    ("DD/MM/YYYY HH:MM", r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$", "%d/%m/%Y %H:%M"),
    ("MM-DD-YYYY", r"^\d{2}-\d{2}-\d{4}$", "%m-%d-%Y"),
    ("DD de mes de YYYY", r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"),
    ("YYYYMMDD", r"^\d{8}$", "%Y%m%d"),
    ("DD-MM-YY HH:MM:SS", r"^\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", "%d-%m-%y %H:%M:%S"),
]

BASE_DIR = Path(__file__).resolve().parents[2]
RUTA_ENTRADA = BASE_DIR / "datos" / NOMBRE_ENTRADA
RUTA_RESULTADOS = BASE_DIR / "practica5" / "resultados"
RUTA_CSV_SALIDA = RUTA_RESULTADOS / NOMBRE_SALIDA
RUTA_LOG = RUTA_RESULTADOS / "log_limpieza.json"


def cargar_datos(ruta_csv):
    return pd.read_csv(ruta_csv, sep="|")


def contar_cambios(antes, despues):
    """Celdas que tenian valor y quedaron distintas. Excluye los nulos de origen
    porque en pandas NaN != NaN da True."""
    return int(((antes != despues) & antes.notna()).sum())


# ---------------------------------------------------------------- paso 1
def eliminar_duplicados(df):
    n_antes = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    return df, {"n_eliminados": n_antes - len(df)}


# ---------------------------------------------------------------- paso 2
def estandarizar_categorica(df, columna):
    antes = df[columna].copy()
    df[columna] = df[columna].str.strip().str.title()
    return df, {
        "columna": columna,
        "n_valores_estandarizados": contar_cambios(antes, df[columna]),
        "problemas_corregidos": ["MAYUSCULAS", "minusculas", "espacios extra"],
    }


# ---------------------------------------------------------------- paso 3
def traducir_fecha_espanol(valor):
    """'15 de septiembre de 2023' -> '2023-09-15'. Lo demas se devuelve igual."""
    if not isinstance(valor, str):
        return valor
    coincidencia = re.match(PATRON_FECHA_ESPANOL, valor, re.IGNORECASE)
    if coincidencia is None:
        return valor
    dia, mes, anio = coincidencia.groups()
    numero_mes = MESES.get(mes.lower())
    if numero_mes is None:
        return valor
    return f"{anio}-{numero_mes}-{dia.zfill(2)}"


def corregir_fechas(df, columna):
    antes = df[columna].copy()
    traducidas = antes.apply(traducir_fecha_espanol)

    convertidas = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for _, patron, formato in FORMATOS_FECHA:
        mascara = traducidas.str.match(patron, na=False) & convertidas.isna()
        convertidas.loc[mascara] = pd.to_datetime(traducidas[mascara], format=formato, errors="coerce")

    n_nat_nuevos = int((convertidas.isna() & antes.notna()).sum())
    df[columna] = convertidas.dt.strftime(FORMATO_FECHA_DESTINO)
    return df, {
        "n_fechas_corregidas": contar_cambios(antes, df[columna]),
        "formato_destino": "YYYY-MM-DD HH:MM:SS",
        "formatos_encontrados": [nombre for nombre, _, _ in FORMATOS_FECHA[1:]],
        "n_fechas_sin_convertir": n_nat_nuevos,
    }


# ---------------------------------------------------------------- paso 4
def normalizar_telefono(valor):
    """Deja el telefono en XX-XXXX-XXXX. Con mas de 10 digitos toma los ultimos
    10 (el +52); con menos de 10 es un numero truncado y queda vacio."""
    if not isinstance(valor, str):
        return valor
    digitos = re.sub(r"\D", "", valor)
    if len(digitos) < 10:
        return None
    digitos = digitos[-10:]
    return f"{digitos[:2]}-{digitos[2:6]}-{digitos[6:]}"


def corregir_telefonos(df, columna):
    antes = df[columna].copy()
    df[columna] = antes.apply(normalizar_telefono)
    return df, {
        "n_telefonos_corregidos": contar_cambios(antes, df[columna]),
        "formato_destino": "XX-XXXX-XXXX",
        "formatos_encontrados": ["solo digitos", "con espacios", "+52 prefijo",
                                 "(XX) XXXX-XXXX", "truncado"],
        "n_telefonos_truncados_vaciados": int((antes.notna() & df[columna].isna()).sum()),
    }


# ---------------------------------------------------------------- paso 5
def marcar_emails(df, columna):
    df["email_valido"] = df[columna].str.match(PATRON_EMAIL, na=False).astype(bool)
    invalidos = df[columna].notna() & ~df["email_valido"]
    return df, {
        "n_emails_invalidos_marcados": int(invalidos.sum()),
        "columna_agregada": "email_valido",
    }


# ---------------------------------------------------------------- paso 6
def corregir_punto_decimal(df, columna):
    """Los valores arriba de media + 5 desviaciones se capturaron con el punto una
    posicion a la derecha: se dividen entre 10 y se redondean a 2 decimales."""
    umbral = df[columna].mean() + 5 * df[columna].std()
    recorridos = (df[columna] > umbral).fillna(False)
    df.loc[recorridos, columna] = (df.loc[recorridos, columna] / 10).round(2)
    return df, int(recorridos.sum())


# ---------------------------------------------------------------- paso 7
def eliminar_outliers(df, columna):
    """Quita las filas fuera de +-3 desviaciones (std muestral de pandas). Los
    nulos no son outliers: se quedan para el paso 8."""
    media, desv = df[columna].mean(), df[columna].std()
    fuera = ((df[columna] < media - 3 * desv) | (df[columna] > media + 3 * desv)).fillna(False)
    df = df.loc[~fuera].reset_index(drop=True)
    return df, int(fuera.sum())


# ---------------------------------------------------------------- paso 8
def tratar_faltantes(df, col_num_1, col_num_2, col_cat, max_vacias=3):
    vacias_por_fila = df.isna().sum(axis=1)
    irrecuperables = vacias_por_fila > max_vacias
    df = df.loc[~irrecuperables].reset_index(drop=True)

    imputados = {}
    for clave, columna in (("valores_imputados_numerica_1", col_num_1),
                           ("valores_imputados_numerica_2", col_num_2)):
        imputados[clave] = int(df[columna].isna().sum())
        df[columna] = df[columna].fillna(df[columna].median())

    imputados["valores_imputados_categorica"] = int(df[col_cat].isna().sum())
    moda = df[col_cat].mode(dropna=True)
    if not moda.empty:
        df[col_cat] = df[col_cat].fillna(moda.iloc[0])

    return df, {
        "estrategia": (f"eliminar las filas con mas de {max_vacias} columnas vacias, imputar la mediana "
                       f"en {col_num_1} y {col_num_2} y la moda en {col_cat}"),
        "filas_eliminadas_por_nulos": int(irrecuperables.sum()),
        **imputados,
    }


# ---------------------------------------------------------------- paso 9
def agrupar_por_categoria(df, col_cat, col_num):
    promedios = df.groupby(col_cat)[col_num].mean()
    cat_max, cat_min = promedios.idxmax(), promedios.idxmin()
    return {
        "promedio_numerica_1_por_categoria": {
            str(cat): round(float(valor), 2) for cat, valor in promedios.items()
        },
        "categoria_promedio_mas_alto": {"valor": str(cat_max), "promedio": round(float(promedios[cat_max]), 2)},
        "categoria_promedio_mas_bajo": {"valor": str(cat_min), "promedio": round(float(promedios[cat_min]), 2)},
    }


def limpiar_dataset(df):
    """Aplica los pasos en el orden del enunciado. Devuelve (df_limpio, bitacora)."""
    filas_entrada = len(df)
    df = df.copy()

    df, duplicados = eliminar_duplicados(df)
    df, categorica = estandarizar_categorica(df, COL_CATEGORICA)
    df, fechas = corregir_fechas(df, COL_FECHA)
    df, telefonos = corregir_telefonos(df, COL_TELEFONO)
    df, emails = marcar_emails(df, COL_EMAIL)

    df, decimales_1 = corregir_punto_decimal(df, COL_NUMERICA_1)
    df, decimales_2 = corregir_punto_decimal(df, COL_NUMERICA_2)
    df, outliers_1 = eliminar_outliers(df, COL_NUMERICA_1)
    df, outliers_2 = eliminar_outliers(df, COL_NUMERICA_2)

    df, faltantes = tratar_faltantes(df, COL_NUMERICA_1, COL_NUMERICA_2, COL_CATEGORICA)

    bitacora = {
        "archivo_entrada": NOMBRE_ENTRADA,
        "archivo_salida": NOMBRE_SALIDA,
        "pareja": PAREJA,
        "seed": SEED,
        "filas_entrada": filas_entrada,
        "filas_salida": len(df),
        "duplicados": duplicados,
        "valores_faltantes": faltantes,
        "formatos_fecha": fechas,
        "formatos_telefono": telefonos,
        "emails": emails,
        "categorica": categorica,
        "outliers": {
            "estrategia": ("eliminar valores fuera de +-3 desviaciones estandar despues de corregir "
                           "puntos decimales"),
            "numerica_1": {
                "columna": COL_NUMERICA_1,
                "n_puntos_decimales_corregidos": decimales_1,
                "n_outliers_eliminados": outliers_1,
            },
            "numerica_2": {
                "columna": COL_NUMERICA_2,
                "n_puntos_decimales_corregidos": decimales_2,
                "n_outliers_eliminados": outliers_2,
            },
        },
        "agrupacion_datos_limpios": agrupar_por_categoria(df, COL_CATEGORICA, COL_NUMERICA_1),
    }
    return df, bitacora


def verificar(df, bitacora, ruta_csv):
    """Las cuatro verificaciones del enunciado. Lanza AssertionError si alguna falla."""
    eliminadas = (bitacora["duplicados"]["n_eliminados"]
                  + bitacora["outliers"]["numerica_1"]["n_outliers_eliminados"]
                  + bitacora["outliers"]["numerica_2"]["n_outliers_eliminados"]
                  + bitacora["valores_faltantes"]["filas_eliminadas_por_nulos"])
    assert bitacora["filas_entrada"] - eliminadas == bitacora["filas_salida"], "las cuentas no cuadran"

    releido = pd.read_csv(ruta_csv)
    assert releido.shape == df.shape, "el CSV releido no tiene la forma esperada"
    assert not any(col.startswith("Unnamed") for col in releido.columns), "el CSV trae indice"

    for columna in (COL_NUMERICA_1, COL_NUMERICA_2):
        assert pd.api.types.is_numeric_dtype(releido[columna]), f"{columna} quedo como texto"

    n_categorias = releido[COL_CATEGORICA].nunique()
    assert n_categorias == 7, f"se esperaban 7 zonas y hay {n_categorias}"
    return eliminadas


def guardar_resultados(df, bitacora):
    RUTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_CSV_SALIDA, index=False)
    with open(RUTA_LOG, "w", encoding="utf-8") as archivo:
        json.dump(bitacora, archivo, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    datos = cargar_datos(RUTA_ENTRADA)
    limpio, log = limpiar_dataset(datos)
    guardar_resultados(limpio, log)
    total_eliminadas = verificar(limpio, log, RUTA_CSV_SALIDA)
    print(f"CSV limpio : {RUTA_CSV_SALIDA}")
    print(f"Bitacora   : {RUTA_LOG}")
    print(f"Filas: {log['filas_entrada']} - {total_eliminadas} eliminadas = {log['filas_salida']}")
