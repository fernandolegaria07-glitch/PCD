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
