from pathlib import Path
import pandas as pd


NOMBRE_ARCHIVO = "reportes_transito-ruido_100000.csv"
PAREJA = "Hugo Hernández - Fernando Legaria"
SEED = 55

COL_CATEGORICA = "zona"
COL_NUMERICA_1 = "duracion_incidente_min"
COL_EMAIL = "email"
COL_TELEFONO = "telefono"

BASE_DIR = Path(__file__).resolve().parents[2]
RUTA_CSV = BASE_DIR / "datos" / NOMBRE_ARCHIVO


def cargar_datos(ruta_csv):
    return pd.read_csv(ruta_csv, sep="|")


def obtener_dimensiones(df):
    filas, columnas = df.shape
    return {
        "filas": int(filas),
        "columnas": int(columnas),
    }


def contar_valores_faltantes(df):
    faltantes_serie = df.isna().sum()
    por_columna = {col: int(conteo) for col, conteo in faltantes_serie.items()}
    return {
        "total": int(faltantes_serie.sum()),
        "por_columna": por_columna,
    }


def contar_duplicados(df):
    n_duplicadas = int(df.duplicated().sum())
    porcentaje = round((n_duplicadas / len(df)) * 100, 2)
    return {
        "n_filas_duplicadas": n_duplicadas,
        "porcentaje": porcentaje,
    }


if __name__ == "__main__":
    df = cargar_datos(RUTA_CSV)
    print("Dimensiones:", obtener_dimensiones(df))
    print("Faltantes:", contar_valores_faltantes(df))
    print("Duplicados:", contar_duplicados(df))
    print("IDs duplicados:", int(df["id"].duplicated().sum()))
