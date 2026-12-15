import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


TEMA = "reportes_transito"
NOMBRE_ARCHIVO = f"{TEMA}-limpio.csv"
PAREJA = "Hugo Hernández - Fernando Legaria"
SEED = 55

COL_CATEGORICA = "zona"
COL_NUMERICA_1 = "duracion_incidente_min"
COL_NUMERICA_2 = "vehiculos_afectados"
COL_TEXTO = "descripcion_incidente"
COL_FECHA = "timestamp"

UNIDADES = {
    COL_NUMERICA_1: "Duracion del incidente (minutos)",
    COL_NUMERICA_2: "Vehiculos afectados (numero de vehiculos)",
}

# day_name() de pandas devuelve el dia en ingles; el JSON lo pide en espanol y sin acentos.
DIAS_ES = {
    "Monday": "lunes", "Tuesday": "martes", "Wednesday": "miercoles", "Thursday": "jueves",
    "Friday": "viernes", "Saturday": "sabado", "Sunday": "domingo",
}

BASE_DIR = Path(__file__).resolve().parents[2]
RUTA_CSV = BASE_DIR / "practica5" / "resultados" / NOMBRE_ARCHIVO
RUTA_LOG_P5 = BASE_DIR / "practica5" / "resultados" / "log_limpieza.json"
RUTA_RESULTADOS = BASE_DIR / "practica6" / "resultados"
RUTA_JSON = RUTA_RESULTADOS / "eda_estadisticas.json"


def r2(valor):
    return round(float(valor), 2)


# ---------------------------------------------------------------- 1. lectura y derivadas
def cargar_y_derivar(ruta_csv):
    df = pd.read_csv(ruta_csv)
    df[COL_FECHA] = pd.to_datetime(df[COL_FECHA], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    df["mes"] = df[COL_FECHA].dt.month.astype("Int64")
    df["dia_semana"] = df[COL_FECHA].dt.dayofweek.astype("Int64")
    df["nombre_dia"] = df[COL_FECHA].dt.day_name().map(DIAS_ES)
    df["hora"] = df[COL_FECHA].dt.hour.astype("Int64")
    df["longitud_texto"] = df[COL_TEXTO].str.len()
    return df


def verificar_derivadas(df):
    assert df["mes"].dropna().between(1, 12).all(), "mes fuera de 1-12"
    assert df["dia_semana"].dropna().between(0, 6).all(), "dia_semana fuera de 0-6"
    assert df["hora"].dropna().between(0, 23).all(), "hora fuera de 0-23"
    # 15-dic-2024 fue domingo: comprueba que 0 = lunes y 6 = domingo.
    assert pd.Timestamp("2024-12-15").dayofweek == 6
    assert DIAS_ES[pd.Timestamp("2024-12-15").day_name()] == "domingo"


# ---------------------------------------------------------------- 2. descriptiva
def estadisticas_descriptivas(serie):
    return {
        "columna": serie.name,
        "media": r2(serie.mean()),
        "desviacion_estandar": r2(serie.std()),
        "minimo": r2(serie.min()),
        "percentil_25": r2(serie.quantile(0.25)),
        "mediana": r2(serie.median()),
        "percentil_75": r2(serie.quantile(0.75)),
        "maximo": r2(serie.max()),
        "sesgo": r2(serie.skew()),
    }


# ---------------------------------------------------------------- 3. outliers por IQR
def outliers_iqr(serie, k=1.5):
    q1, q3 = serie.quantile(0.25), serie.quantile(0.75)
    iqr = q3 - q1
    inferior, superior = q1 - k * iqr, q3 + k * iqr
    fuera = (serie < inferior) | (serie > superior)
    validos = serie.notna().sum()
    return {
        "Q1": r2(q1), "Q3": r2(q3), "IQR": r2(iqr),
        "limite_inferior": r2(inferior), "limite_superior": r2(superior),
        "n_outliers": int(fuera.sum()),
        "porcentaje": r2(fuera.sum() / validos * 100),
    }


# ---------------------------------------------------------------- 4. correlacion
def interpretar_correlacion(r):
    magnitud = abs(r)
    if magnitud < 0.3:
        fuerza = "debil"
    elif magnitud <= 0.7:
        fuerza = "moderada"
    else:
        fuerza = "fuerte"
    signo = "positiva" if r >= 0 else "negativa"
    return f"{fuerza} {signo}"


def correlacion(df, col_x, col_y):
    r = df[col_x].corr(df[col_y], method="pearson")
    return {
        "columnas": [col_x, col_y],
        "coeficiente_pearson": r2(r),
        "interpretacion": interpretar_correlacion(r),
    }


def correlacion_por_categoria(df, col_x, col_y, col_cat):
    """No va en el JSON: sirve para saber si la correlacion global es real o si
    solo refleja que las categorias estan en niveles distintos."""
    return {
        str(cat): r2(grupo[col_x].corr(grupo[col_y]))
        for cat, grupo in df.groupby(col_cat)
    }


# ---------------------------------------------------------------- 5. tendencia temporal
def tabla_por(df, clave, col_num):
    return df.groupby(clave)[col_num].agg(["count", "mean"])


def tendencia_temporal(df, col_num):
    por_mes = tabla_por(df, "mes", col_num)
    por_hora = tabla_por(df, "hora", col_num)
    por_dia = tabla_por(df, "dia_semana", col_num)
    nombres_dia = list(DIAS_ES.values())  # lunes .. domingo, en el orden 0..6
    por_dia.index = [nombres_dia[int(i)] for i in por_dia.index]

    tendencia = {
        "promedio_por_mes": {str(int(k)): r2(v) for k, v in por_mes["mean"].items()},
        "mes_pico": int(por_mes["mean"].idxmax()),
        "promedio_por_dia_semana": {k: r2(v) for k, v in por_dia["mean"].items()},
        "dia_pico": str(por_dia["mean"].idxmax()),
        "promedio_por_hora": {str(int(k)): r2(v) for k, v in por_hora["mean"].items()},
        "hora_pico": int(por_hora["mean"].idxmax()),
    }
    conteos = {"mes": por_mes, "dia_semana": por_dia, "hora": por_hora}
    return tendencia, conteos


# ---------------------------------------------------------------- 6. figuras
def guardar_figura(fig, nombre):
    ruta = RUTA_RESULTADOS / nombre
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return ruta


def fig_histograma(df, col_num):
    serie = df[col_num]
    media, mediana = serie.mean(), serie.median()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(serie, bins=80, color="steelblue", edgecolor="white", linewidth=0.4)
    ax.axvline(media, color="crimson", linestyle="--", linewidth=2, label=f"media = {media:,.2f} min")
    ax.axvline(mediana, color="darkorange", linestyle=":", linewidth=2, label=f"mediana = {mediana:,.2f} min")
    ax.set_title(f"Distribucion de la duracion de los incidentes (n = {len(serie):,} reportes limpios)")
    ax.set_xlabel(UNIDADES[col_num])
    ax.set_ylabel("Numero de reportes")
    ax.legend()
    ax.grid(alpha=0.3)
    return guardar_figura(fig, "fig1_histograma.png")


def fig_boxplot(df, col_num, col_cat):
    grupos = df.groupby(col_cat)[col_num]
    orden = grupos.median().sort_values(kind="stable").index.tolist()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.boxplot([grupos.get_group(k).values for k in orden], tick_labels=orden,
               flierprops={"marker": ".", "markersize": 2, "alpha": 0.3})
    ax.set_title(f"Duracion del incidente por zona ({len(orden)} zonas, ordenadas por mediana)")
    ax.set_xlabel("Zona")
    ax.set_ylabel(UNIDADES[col_num])
    ax.tick_params(axis="x", rotation=20)
    ax.grid(alpha=0.3, axis="y")
    return guardar_figura(fig, "fig2_boxplot.png")


def fig_tendencia(conteos):
    por_mes, por_hora = conteos["mes"], conteos["hora"]
    fig, (ax_mes, ax_hora) = plt.subplots(2, 1, figsize=(10, 8))

    ax_mes.plot(por_mes.index.astype(int), por_mes["mean"], marker="o", color="crimson")
    ax_mes.set_title("Duracion promedio del incidente por mes")
    ax_mes.set_xlabel("Mes (1 = enero, 12 = diciembre)")
    ax_mes.set_ylabel("Duracion promedio (min)")
    ax_mes.set_xticks(range(1, 13))

    ax_hora.plot(por_hora.index.astype(int), por_hora["mean"], marker="o", color="darkorange")
    ax_hora.set_title("Duracion promedio del incidente por hora del dia")
    ax_hora.set_xlabel("Hora del dia (0 - 23 h)")
    ax_hora.set_ylabel("Duracion promedio (min)")
    ax_hora.set_xticks(range(0, 24))

    for ax in (ax_mes, ax_hora):
        ax.grid(alpha=0.3)
    fig.tight_layout()
    return guardar_figura(fig, "fig3_tendencia.png")


def fig_correlacion(df, col_x, col_y, col_cat, r):
    # vehiculos_afectados es casi entero: un desplazamiento horizontal pequeno
    # (+-0.2, semilla fija) separa los puntos que caerian exactamente encimados.
    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(10, 6))
    for cat, grupo in df.groupby(col_cat):
        x = grupo[col_x] + rng.uniform(-0.2, 0.2, len(grupo))
        ax.scatter(x, grupo[col_y], s=3, alpha=0.15, label=str(cat))
    ax.set_title(f"Duracion del incidente contra vehiculos afectados (Pearson r = {r:.2f})")
    ax.set_xlabel(UNIDADES[col_x] + ", con desplazamiento horizontal de +-0.2")
    ax.set_ylabel(UNIDADES[col_y])
    leyenda = ax.legend(title="Zona", markerscale=4, fontsize=8)
    for marcador in leyenda.legend_handles:
        marcador.set_alpha(1)
    ax.grid(alpha=0.3)
    return guardar_figura(fig, "fig4_correlacion.png")


def graficar_todo(df, conteos, r):
    RUTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    return [
        fig_histograma(df, COL_NUMERICA_1),
        fig_boxplot(df, COL_NUMERICA_1, COL_CATEGORICA),
        fig_tendencia(conteos),
        fig_correlacion(df, COL_NUMERICA_2, COL_NUMERICA_1, COL_CATEGORICA, r),
    ]


# ---------------------------------------------------------------- reporte
def construir_reporte(df):
    tendencia, conteos = tendencia_temporal(df, COL_NUMERICA_1)
    reporte = {
        "archivo": NOMBRE_ARCHIVO,
        "pareja": PAREJA,
        "seed": SEED,
        "n_filas": int(len(df)),
        "estadisticas_numerica_1": estadisticas_descriptivas(df[COL_NUMERICA_1]),
        "estadisticas_numerica_2": estadisticas_descriptivas(df[COL_NUMERICA_2]),
        "outliers_iqr": {
            "numerica_1": outliers_iqr(df[COL_NUMERICA_1]),
            "numerica_2": outliers_iqr(df[COL_NUMERICA_2]),
        },
        "correlacion": correlacion(df, COL_NUMERICA_1, COL_NUMERICA_2),
        "tendencia_temporal": tendencia,
        "variables_derivadas": {
            "hora_extraida_de": COL_FECHA,
            "dia_semana_extraido_de": COL_FECHA,
            "mes_extraido_de": COL_FECHA,
            "longitud_texto_de": COL_TEXTO,
        },
    }
    return reporte, conteos


def guardar_reporte(reporte):
    RUTA_RESULTADOS.mkdir(parents=True, exist_ok=True)
    with open(RUTA_JSON, "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)


def verificar_entregables(figuras):
    for ruta in figuras:
        assert ruta.stat().st_size > 20_000, f"{ruta.name} pesa menos de 20 KB"
        assert plt.imread(ruta).size > 0, f"{ruta.name} no se puede volver a abrir"
    with open(RUTA_JSON, encoding="utf-8") as archivo:
        releido = json.load(archivo)
    with open(RUTA_LOG_P5, encoding="utf-8") as archivo:
        filas_p5 = json.load(archivo)["filas_salida"]
    assert releido["n_filas"] == filas_p5, "n_filas no coincide con filas_salida de la P5"


def imprimir_resumen(df, reporte, conteos):
    print(f"Filas analizadas: {reporte['n_filas']} (fechas validas: {df[COL_FECHA].notna().sum()})")
    print("Correlacion por zona:", correlacion_por_categoria(df, COL_NUMERICA_1, COL_NUMERICA_2, COL_CATEGORICA))
    for nombre, tabla in conteos.items():
        print(f"\nPor {nombre}: pico de promedio = {tabla['mean'].idxmax()}, "
              f"pico de volumen = {tabla['count'].idxmax()}")
        print(tabla.round(2).to_string())


if __name__ == "__main__":
    datos = cargar_y_derivar(RUTA_CSV)
    verificar_derivadas(datos)
    reporte_eda, tablas = construir_reporte(datos)
    guardar_reporte(reporte_eda)
    archivos = graficar_todo(datos, tablas, reporte_eda["correlacion"]["coeficiente_pearson"])
    verificar_entregables(archivos)
    imprimir_resumen(datos, reporte_eda, tablas)
    for ruta in [RUTA_JSON, *archivos]:
        print(f"{ruta.name:<26} {ruta.stat().st_size:>9,} bytes")
