import json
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
RUTA_P2_JSON = BASE_DIR / "practica2" / "resultados" / "analisis_python.json"
RUTA_SALIDA_JSON = BASE_DIR / "practica4" / "resultados" / "exploracion.json"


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


def comparar_con_p2(df, col_numerica, ruta_p2_json):
    with open(ruta_p2_json, "r", encoding="utf-8") as archivo_p2:
        datos_p2 = json.load(archivo_p2)

    promedio_p2 = round(float(datos_p2["estadisticas_numerica_1"]["promedio"]), 2)
    promedio_p4 = round(float(df[col_numerica].mean()), 2)
    diferencia = round(promedio_p4 - promedio_p2, 2)

    if diferencia == 0.0:
        nota = (
            "Coinciden exactamente (diferencia de 0.0) porque tanto la Practica 2 en Python puro "
            "como la Practica 4 con pandas procesan el mismo dataset completo "
            "reportes_transito-ruido_100000.csv conservando los valores negativos validos y "
            "descartando unicamente las celdas vacias; pandas obtiene el mismo resultado con mucho menos codigo."
        )
    else:
        nota = (
            f"Existe una diferencia de {diferencia} entre el promedio calculado con pandas ({promedio_p4}) "
            f"y el reportado en la Practica 2 ({promedio_p2}), lo cual indica una discrepancia en el filtrado o parseo."
        )

    return {
        "promedio_numerica_1_p2_python": promedio_p2,
        "promedio_numerica_1_p4_pandas": promedio_p4,
        "diferencia": diferencia,
        "nota": nota,
    }


def construir_reporte(df, ruta_p2_json):
    return {
        "archivo": NOMBRE_ARCHIVO,
        "pareja": PAREJA,
        "seed": SEED,
        "dimensiones": obtener_dimensiones(df),
        "valores_faltantes": contar_valores_faltantes(df),
        "duplicados": contar_duplicados(df),
        "agrupacion_por_categoria": agrupar_por_categoria(df, COL_CATEGORICA, COL_NUMERICA_1),
        "validacion_email": validar_columna_regex(df, COL_EMAIL, PATRON_EMAIL),
        "validacion_telefono": validar_columna_regex(df, COL_TELEFONO, PATRON_TELEFONO),
        "comparacion_con_p2": comparar_con_p2(df, COL_NUMERICA_1, ruta_p2_json),
    }


def guardar_reporte(reporte, ruta_salida):
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8") as archivo_salida:
        json.dump(reporte, archivo_salida, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    df = cargar_datos(RUTA_CSV)
    reporte = construir_reporte(df, RUTA_P2_JSON)
    guardar_reporte(reporte, RUTA_SALIDA_JSON)
    cat_max = reporte["agrupacion_por_categoria"]["categoria_promedio_mas_alto"]["valor"]
    n_cat_max = int((df[COL_CATEGORICA] == cat_max).sum())
    print(f"Reporte generado en: {RUTA_SALIDA_JSON}")
    print("IDs duplicados:", int(df["id"].duplicated().sum()))
    print(f"Filas en grupo con promedio mas alto ({cat_max!r}): {n_cat_max}")
