from pathlib import Path
import pandas as pd


NOMBRE_ARCHIVO = "reportes_transito-ruido_100000.csv"
PAREJA = "Hugo Hernández - Fernando Legaria"
SEED = 55

COL_CATEGORICA = "zona"
COL_NUMERICA_1 = "duracion_incidente_min"
COL_EMAIL = "email"
COL_TELEFONO = "telefono"

PATRON_EMAIL = r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$"
PATRON_TELEFONO = r"^\d{2}-\d{4}-\d{4}$"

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


def agrupar_por_categoria(df, col_categorica, col_numerica):
    promedios = df.groupby(col_categorica)[col_numerica].mean()
    promedio_por_categoria = {
        str(categoria): round(float(valor), 2)
        for categoria, valor in promedios.items()
    }
    cat_max = promedios.idxmax()
    cat_min = promedios.idxmin()
    return {
        "columna": col_categorica,
        "promedio_numerica_1_por_categoria": promedio_por_categoria,
        "categoria_promedio_mas_alto": {
            "valor": str(cat_max),
            "promedio": round(float(promedios[cat_max]), 2),
        },
        "categoria_promedio_mas_bajo": {
            "valor": str(cat_min),
            "promedio": round(float(promedios[cat_min]), 2),
        },
    }


def validar_columna_regex(df, columna, patron, n_ejemplos=5):
    no_nulos = df[columna].dropna()
    total_no_nulos = int(len(no_nulos))
    es_valido = no_nulos.str.match(patron)
    validos = int(es_valido.sum())
    invalidos = int((~es_valido).sum())
    porcentaje_invalidos = round((invalidos / total_no_nulos) * 100, 2) if total_no_nulos else 0.0
    ejemplos_invalidos = no_nulos[~es_valido].head(n_ejemplos).tolist()
    return {
        "patron_usado": patron,
        "total_no_nulos": total_no_nulos,
        "validos": validos,
        "invalidos": invalidos,
        "porcentaje_invalidos": porcentaje_invalidos,
        "ejemplos_invalidos": ejemplos_invalidos,
    }


if __name__ == "__main__":
    df = cargar_datos(RUTA_CSV)
    print("Dimensiones:", obtener_dimensiones(df))
    print("Faltantes:", contar_valores_faltantes(df))
    print("Duplicados:", contar_duplicados(df))
    print("IDs duplicados:", int(df["id"].duplicated().sum()))
    print("Agrupacion:", agrupar_por_categoria(df, COL_CATEGORICA, COL_NUMERICA_1))
    print("Email:", validar_columna_regex(df, COL_EMAIL, PATRON_EMAIL))
    print("Telefono:", validar_columna_regex(df, COL_TELEFONO, PATRON_TELEFONO))
