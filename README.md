> [!IMPORTANT]
> ## Equipos de proyecto: 4 integrantes
>
> El proyecto final se hace en **equipos de 4 personas**, no en parejas. Lo más
> probable es que se junten **dos parejas de prácticas**.
>
> **Qué tienen que hacer, a más tardar el martes 1 de diciembre:**
>
> 1. Ponerse de acuerdo con otra pareja.
> 2. Escribir en **este README** los **nombres completos de los 4 integrantes,
>    en orden alfabético por apellido**.
> 3. **Los dos repositorios tienen que traer la misma lista de 4 nombres.** La
>    otra pareja escribe los mismos 4 nombres en el README de *su* repositorio.
>    Si la lista aparece en uno solo de los dos, el equipo no queda registrado.
>
> Las **prácticas se siguen entregando en pareja** y en este mismo repositorio;
> esto es solo para el proyecto y la presentación final.

# PCD - Reportes de transito (seed: 55)

> **SEMILLA: 55**

### Equipo de 4:
- Anzures Toriz Valeria Maylin
- Hernández Carrillo Hugo 
- Legaria Mendoza Fernando 
- Santos Quiñones Nadia Lizbeth

## Confusio alguna vez dijo: Todos tenemos dos vidas y la segunda empieza cuando te das cuenta de que solo tienes una

Desarrollo de habilidades para la administración y procesamineto de datos con python

- Persona A: Fernando Legaria Mendoza
- Persona B: Hugo Hernandez Carrillo

Reportes de transito - Analisis de reportes de transito para la mejora en la gestion del trafico

## Estructura del repositorio

- `datos/` - Dataset sintetico compartido por todas las practicas
- `practica1/` a `practica6/` - Codigo y resultados de cada practica
- `proyecto/` - Proyecto final con datos reales

EQUIPO: the sea bros

TEMA: Reportes de Transito

## Resumen de Prácticas

### Práctica 1 — Setup del proyecto y primer reconocimiento del dataset
- **Objetivo:** Configurar la estructura del monorepo y realizar una exploración inicial del dataset `reportes_transito-ruido_100000.csv` utilizando únicamente Python puro (`open()` y `.split("|")`).
- **Implementación (`practica1/src/resumen.py`):** Conteo de dimensiones (filas y columnas), visualización de las primeras 5 filas, identificación de valores únicos y moda en la columna categórica (`zona`), cálculo de valores válidos, mínimo y máximo en la columna numérica principal (`duracion_incidente_min`), y conteo de celdas vacías por columna.
- **Resultado (`practica1/resultados/resumen.txt`):** Reporte en texto plano con las métricas generales y de calidad de datos del archivo completo.

### Práctica 2 — Procesamiento de datos con Python puro
- **Objetivo:** Analizar el dataset completo organizando los registros en una lista de diccionarios y empleando clases (`Categorica` y `Numerica`), funciones reutilizables y herramientas de programación funcional (`lambda`, `map`, `filter`, `sorted`), sin librerías externas.
- **Implementación (`practica2/src/analisis_python.py`):** Obtención de valores únicos, conteo por categoría, categoría más frecuente y top 3 categorías para `zona`; cálculo de estadísticas descriptivas (`min`, `max`, `promedio` y `mediana`) para `duracion_incidente_min` y `vehiculos_afectados`; cruce de columnas en `promedio_por_categoria` y filtrado por encima del percentil 90.
- **Observación sobre ruido en categorías (`promedio_por_categoria`):** Al aplicar únicamente `.strip()` sin normalizar mayúsculas y minúsculas, variantes de escritura de una misma zona (como `Periferico`, `PERIFERICO` y `periferico`, o `Centro`, `CENTRO` y `centro`) aparecen como categorías separadas, cada una con su propio conteo y promedio de duración de incidente. Este ruido en los datos se limpiará en las prácticas posteriores (P4 y P5) con pandas.
- **Resultado (`practica2/resultados/analisis_python.json`):** Archivo JSON estructurado con todos los indicadores calculados sobre el dataset completo.

### Práctica 3 — Estadística descriptiva con NumPy
- **Objetivo:** Analizar de forma vectorizada las dos columnas numéricas del dataset completo (`duracion_incidente_min` y `vehiculos_afectados`) usando NumPy, detectar valores atípicos y medir la diferencia de rendimiento frente a un bucle de Python puro.
- **Implementación (`practica3/src/analisis_numpy.py`):** Localización de columnas por nombre y filtrado de valores inválidos mediante máscaras booleanas (`~np.isnan`) conservando negativos; clase `Numerica` para calcular los 8 estadísticos descriptivos (`n_valores_validos`, `media`, `desviacion_estandar` poblacional, `minimo`, `maximo`, `mediana`, `percentil_25` y `percentil_75`) y detectar outliers con el criterio de ±3 desviaciones estándar; y benchmarking con `time.perf_counter()` comprobando equivalencia numérica mediante `math.isclose`.
- **Resultado (`practica3/resultados/analisis_numpy.json`):** Archivo JSON con el resumen estadístico de ambas columnas, el detalle de outliers (`644` en `duracion_incidente_min` y `948` en `vehiculos_afectados`) y los resultados del benchmark entre Python puro y NumPy.

### Práctica 4 — Exploración y validación con pandas y expresiones regulares
- **Objetivo:** Diagnosticar la calidad del archivo completo de reportes de tránsito (103,000 filas y 9 columnas) utilizando pandas y expresiones regulares, sin modificar los datos originales.
- **Implementación:** En el script de la carpeta de práctica 4 (practica4/src/exploracion_pandas.py) se carga el archivo separado por barras verticales, se contabilizan las dimensiones, los 32,952 valores faltantes por columna y las 3,000 filas duplicadas exactas (2.91%), se agrupan los promedios de duración del incidente por zona conservando las 28 variantes sin limpiar (diferencias de mayúsculas, minúsculas y espacios), se valida el formato de los correos electrónicos y de los teléfonos sobre los valores no nulos mediante expresiones regulares y se compara automáticamente el promedio general contra el resultado de la Práctica 2.
- **Hallazgos del diagnóstico:**
  - **Tamaño del grupo con promedio más alto:** La categoría con el promedio más alto es "centro" (78.89), pero corresponde a un grupo pequeño de 291 filas (280 con duración registrada), a diferencia de la variante principal "Centro" que reúne 13,275 filas (promedio de 65.28). Por su parte, el promedio más bajo corresponde a "zona residencial" (47.96, con 262 filas).
  - **Filas duplicadas frente a identificadores repetidos:** Tanto el conteo de filas completamente duplicadas como el de identificadores repetidos arrojan exactamente 3,000 registros, lo que confirma que todas las repeticiones corresponden a filas idénticas en las 9 columnas y no existen identificadores repetidos con datos distintos.
  - **Validación de formato y comparación con la Práctica 2:** Se identificaron 7,914 correos electrónicos con formato inválido (8.0% de los 98,886 registros no nulos) y 9,890 teléfonos fuera del formato oficial de diez dígitos con guiones (10.0% de los 98,861 registros no nulos). El promedio de duración del incidente obtenido con pandas (63.73) coincide exactamente con el calculado en la Práctica 2 (diferencia de 0.0).
- **Resultado:** Archivo JSON (practica4/resultados/exploracion.json) con el diagnóstico completo de calidad de datos, promedios por categoría, validación de correos y teléfonos con ejemplos reales del conjunto de datos y la comparación con la Práctica 2.

### Práctica 5 — Limpieza integral del dataset
- **Objetivo:** Convertir el archivo con ruido (103,000 filas) en un dataset utilizable, dejando constancia en una bitácora de cada cambio que se le hizo, sin modificar nunca el archivo original de la carpeta de datos.
- **Implementación:** El script de la carpeta de práctica 5 (practica5/src/limpieza.py) tiene una función por paso y los aplica en el orden que pide el enunciado: eliminar duplicados, estandarizar la zona, corregir fechas, corregir teléfonos, marcar correos, corregir el punto decimal recorrido, eliminar outliers y tratar los valores faltantes. Al final agrupa la duración promedio por zona sobre los datos ya limpios y ejecuta las cuatro verificaciones del enunciado (las cuentas cuadran, el CSV se puede volver a leer sin columna `Unnamed: 0`, las numéricas no quedaron como texto y quedan exactamente 7 zonas). Correr el script dos veces produce archivos idénticos.
- **Cuentas de filas:** 103,000 de entrada − 3,000 duplicados − 4,220 outliers de duración − 2,705 outliers de vehículos − 23 filas con demasiados vacíos = **93,052 filas de salida**.
- **Decisiones de limpieza y a cuántas filas afectaron:**
  - **Zona:** se aplicó `strip()` y `title()`, con lo que las 28 variantes de la P4 colapsaron a las 7 zonas reales; cambiaron 5,769 celdas (contando solo las que tenían valor).
  - **Fechas:** en lugar de dejar que pandas adivine con `format="mixed"`, cada formato se reconoce con su expresión regular y se convierte con su formato exacto, porque de lo contrario pandas lee por omisión el mes primero y fechas como `01/08/2023` se convertirían al 8 de enero. Las fechas en español (1,937) se traducen antes con un diccionario de meses. El criterio para las fechas ambiguas, en las que los dos primeros campos son menores o iguales a 12, fue respetar el formato que declara el enunciado para cada patrón: `DD/MM/YYYY` y `DD-MM-YY` se leen con el día primero (732 y 723 fechas ambiguas, respectivamente) y `MM-DD-YYYY` con el mes primero (755 fechas ambiguas). En total se corrigieron 9,630 fechas y ninguna conversión produjo un `NaT` nuevo.
  - **Teléfonos:** se extraen los dígitos y se reconstruye el formato `XX-XXXX-XXXX`; con más de 10 dígitos (el prefijo `+52`) se toman los últimos 10. Se corrigieron 9,614 teléfonos, de los cuales 1,879 estaban truncados (menos de 10 dígitos) y quedaron vacíos porque no se pueden recuperar.
  - **Correos:** no se corrigen, solo se marcan en la nueva columna `email_valido`. Hay 7,666 correos no nulos inválidos, 248 menos que los 7,914 de la P4 (3.1% menos), que es la misma proporción de duplicados que se eliminaron en el primer paso.
  - **Punto decimal y outliers:** con el umbral del enunciado (media + 5 desviaciones) solo se detectaron 117 valores recorridos en la duración y 189 en vehículos afectados. El umbral sale en 850.76 minutos porque los valores extremos del archivo (de −600 a 6,360) inflan la desviación estándar, así que muchos valores que probablemente también tenían el punto recorrido (alrededor de 5,800 entre 200 y 500 minutos) quedaron por debajo del umbral y después se eliminaron como outliers con el criterio de ±3 desviaciones (desviación muestral de pandas). Se respetó el criterio del enunciado tal cual, pero queda documentado que este criterio deja pasar esos valores. Los outliers se eliminaron columna por columna (primero la duración y luego los vehículos, recalculando los límites sobre lo que quedaba) para que ninguna fila se cuente dos veces en la bitácora.
  - **Valores faltantes:** se eliminaron las 23 filas con más de 3 columnas vacías, se imputó la mediana en la duración (3,863 valores) y en los vehículos afectados (3,836 valores), y la moda en la zona (3,701 valores, todos con "Periferico"). Se usó la mediana porque la media se deja arrastrar por los valores extremos que todavía quedan en las columnas.
- **Comparación con la P4:** En la P4 la zona con el promedio más alto era "centro" en minúsculas (78.89 sobre apenas 291 filas) y la más baja "zona residencial" (47.96), ambas variantes mal escritas. Con los datos limpios el ranking cambió por completo: la más alta es **Autopista (43.01)** y la más baja es **Centro (41.97)**, la misma zona que antes encabezaba el ranking a través de una de sus variantes. Además, la distancia entre la zona más alta y la más baja pasó de 30.93 minutos a solo 1.04 minutos, lo que muestra que casi toda la diferencia entre zonas que se veía en la P4 venía del ruido y no de los datos.
- **Resultado:** El dataset limpio (practica5/resultados/reportes_transito-limpio.csv, separado por comas, sin índice y con las 9 columnas originales más `email_valido`) y la bitácora (practica5/resultados/log_limpieza.json) con el conteo de cada paso.

### Práctica 6 — Análisis exploratorio y visualización con Matplotlib
- **Objetivo:** Describir el dataset limpio de la P5 con estadística descriptiva, outliers por IQR, correlación y tendencia temporal, y comunicarlo con cuatro gráficas hechas con Matplotlib.
- **Implementación:** El script de la carpeta de práctica 6 (practica6/src/eda_matplotlib.py) lee el CSV limpio con una ruta relativa al propio script, genera las variables derivadas (mes, día de la semana con 0 = lunes, hora y longitud de la descripción del incidente) y verifica sus rangos. Después calcula los estadísticos de las dos numéricas con su sesgo, los outliers por IQR, la correlación de Pearson (también por zona) y los promedios por mes, día y hora junto con el conteo de cada grupo. Finalmente guarda las cuatro figuras con `dpi=150` sin usar `plt.show()` y comprueba que cada una pese más de 20 KB, que el JSON se pueda volver a leer y que `n_filas` coincida con el `filas_salida` de la P5 (93,052).
- **Hallazgos:**
  1. **La media no es un valor típico de la duración.** La duración promedio es de 42.52 minutos, pero la mediana es de 36.00 minutos (6.52 minutos menos) y el sesgo es de 4.87. Por IQR, 4,567 de los 93,052 reportes (4.91%) quedan fuera del rango de 9 a 65 minutos: 2,955 duran más de 100 minutos y 1,150 tienen duración negativa, valores que sobrevivieron al criterio de ±3 desviaciones de la P5. Este porcentaje no viene de una mezcla de zonas, ya que las 7 zonas tienen la misma mediana (36 minutos) y sus cajas en la `fig2` son prácticamente iguales; por eso el orden por mediana de esa figura es un empate.
  2. **No encontré relación entre la duración y el número de vehículos afectados.** El coeficiente de Pearson global es de 0.01 (débil positiva) y dentro de cada zona va de 0.00 a 0.03, así que no hay una relación lineal que la separación por zonas esté ocultando. La `fig4` lo muestra: para 1, 2, 3 o 20 vehículos la duración se concentra en la misma franja de 20 a 60 minutos.
  3. **Los incidentes del fin de semana duran menos en promedio.** El sábado (39.83 minutos sobre 13,087 reportes) y el domingo (39.14 minutos sobre 13,144 reportes) están cerca de 4 minutos por debajo de cualquier día entre semana (de 43.43 a 43.97 minutos), y los de lunes a viernes promedian 43.72 contra 39.48 del fin de semana. El día pico por promedio es el **lunes**, mientras que el día pico por volumen es el domingo; en el JSON se reporta el del promedio porque la pregunta es cuánto dura un incidente y no cuántos hay. Por hora, el promedio sube a 47.54 minutos a las 18 h (3,370 reportes) y a cerca de 45 minutos de 7 a 9 h, mientras que en el resto del día ronda los 40 a 42 minutos. En cambio, por mes la diferencia entre el más alto (abril, 43.08) y el más bajo (mayo, 41.95) es de apenas 1.13 minutos, así que el mes pico no es una diferencia relevante.
- **Advertencia sobre la hora 0:** la hora 0 reúne 8,896 reportes, contra unos 3,500 en cualquier otra hora, porque los formatos de fecha sin hora de la P5 (`YYYYMMDD`, `MM-DD-YYYY` y las fechas en español) se convierten a las 00:00:00. Por eso la hora 0 no se usó para concluir nada sobre el volumen por hora. Además, 3,716 filas no tienen fecha y quedan fuera de los cálculos temporales.
- **Resultado:** Archivo JSON (practica6/resultados/eda_estadisticas.json) y las cuatro figuras en la misma carpeta: `fig1_histograma.png` (histograma con la media y la mediana marcadas), `fig2_boxplot.png` (duración por zona ordenada por mediana), `fig3_tendencia.png` (promedio por mes y por hora en dos paneles) y `fig4_correlacion.png` (dispersión coloreada por zona, con el coeficiente en el título).

---

## Observaciones del profesor

### Práctica 6 — evaluación (16-dic-2026)

**Calificación: 99 / 100**

Entregada el **15-dic-2026 a las 14:31**, dentro del plazo (la entrega cerraba el lun 15-dic), así que no lleva penalización por retraso.

**Lo que destaca:** Práctica correcta en los doce criterios, con las cuatro figuras y todos los estadísticos cuadrando.

**Criterios cubiertos al 100 %:** Nombres exactos de los entregables; Requisitos de código (4 funciones, matplotlib, sin seaborn); Encabezado del JSON: archivo, pareja, seed; Las cuatro figuras (nombre literal y > 20 KB); `n_filas` (coincide con su propio CSV limpio); `estadisticas_numerica_1` (8 números + sesgo); `estadisticas_numerica_2` (8 números + sesgo); `outliers_iqr` (método IQR en las dos numéricas); `correlacion` (Pearson e interpretación); `tendencia_temporal` (mes, día y hora); `variables_derivadas`.

**Observaciones:**

1. Solo 2 commits tocaron `practica6/` y el mínimo son 3.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Nombres exactos de los entregables | 6 | 6 |
| Requisitos de Git (3+ commits, rama integrada) | 5.8 | 7 |
| Requisitos de código (4 funciones, matplotlib, sin seaborn) | 9 | 9 |
| Encabezado del JSON: archivo, pareja, seed | 4 | 4 |
| Las cuatro figuras (nombre literal y > 20 KB) | 18 | 18 |
| `n_filas` (coincide con su propio CSV limpio) | 4 | 4 |
| `estadisticas_numerica_1` (8 números + sesgo) | 12 | 12 |
| `estadisticas_numerica_2` (8 números + sesgo) | 10 | 10 |
| `outliers_iqr` (método IQR en las dos numéricas) | 12 | 12 |
| `correlacion` (Pearson e interpretación) | 8 | 8 |
| `tendencia_temporal` (mes, día y hora) | 7 | 7 |
| `variables_derivadas` | 3 | 3 |
| **Total** | **99** | **100** |

### Práctica 5 — evaluación (16-dic-2026)

**Calificación: 100 / 100**

Entregada el **15-dic-2026 a las 14:24**, dentro del plazo (la entrega cerraba el lun 15-dic), así que no lleva penalización por retraso.

**Práctica correcta.** Los 14 criterios salieron completos: el resultado coincide campo por campo con la solución de referencia de su tema y su semilla —conteos exactos y valores numéricos dentro de tolerancia— y el código cumple todos los requisitos. Nada que corregir.

**Lo que destaca:** Práctica correcta en los catorce criterios, con 16 funciones y las cuentas de filas cuadrando al primer intento.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Nombres exactos de los 3 entregables | 8 | 8 |
| Requisitos de Git (3+ commits, rama integrada) | 8 | 8 |
| Requisitos de código (5 funciones, pandas) | 8 | 8 |
| Encabezado de la bitácora | 4 | 4 |
| El `{tema}-limpio.csv` releído y verificado | 16 | 16 |
| `filas_entrada` / `filas_salida` y que las cuentas cuadren | 6 | 6 |
| `duplicados` | 3 | 3 |
| `categorica` (paso 2) | 7 | 7 |
| `formatos_fecha` (paso 3) | 7 | 7 |
| `formatos_telefono` (paso 4) | 6 | 6 |
| `emails` (paso 5) | 4 | 4 |
| `outliers` (pasos 6 y 7) | 10 | 10 |
| `valores_faltantes` (paso 8) | 6 | 6 |
| `agrupacion_datos_limpios` (paso 9) | 7 | 7 |
| **Total** | **100** | **100** |

### Práctica 4 — evaluación (9-dic-2026)

**Calificación: 100 / 100**

Entregada el **7-dic-2026 a las 17:36**, dentro del plazo (la entrega cerraba el mar 8-dic), así que no lleva penalización por retraso.

**Práctica correcta.** Los 11 criterios salieron completos: el resultado coincide campo por campo con la solución de referencia de su tema y su semilla —conteos exactos y valores numéricos dentro de tolerancia— y el código cumple todos los requisitos. Nada que corregir.

**Lo que destaca:** Práctica correcta, y el README cumple los dos encargos que el enunciado dejaba fuera de la rúbrica: el contraste entre `df.duplicated()` y `df["id"].duplicated()`, y el `n` del grupo de la categoría con el promedio más alto.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Nombres exactos de los entregables | 8 | 8 |
| Requisitos de Git (3+ commits, rama integrada) | 8 | 8 |
| Requisitos de código (3 funciones, pandas) | 12 | 12 |
| Encabezado del JSON: archivo, pareja, seed | 6 | 6 |
| `dimensiones` (separador `|` correcto) | 6 | 6 |
| `valores_faltantes` (total y por columna) | 10 | 10 |
| `duplicados` | 6 | 6 |
| `agrupacion_por_categoria` (`groupby`) | 12 | 12 |
| `validacion_email` (regex con `.str`) | 14 | 14 |
| `validacion_telefono` (regex con `.str`) | 12 | 12 |
| `comparacion_con_p2` | 6 | 6 |
| **Total** | **100** | **100** |

### Práctica 3 — evaluación (16-nov-2026)

**Calificación: 100 / 100**

Entregada el **13-nov-2026 a las 22:10**, dentro del plazo (la entrega cerraba el vie 13-nov), así que no lleva penalización por retraso.

**Práctica correcta.** Los 9 criterios salieron completos: el resultado coincide campo por campo con la solución de referencia de su tema y su semilla —conteos exactos y valores numéricos dentro de tolerancia— y el código cumple todos los requisitos. Nada que corregir.

**Lo que destaca:** De **90** en la P2 (tras correcciones) a **100** a la primera, con **seis ramas integradas**, el mayor número del grupo. Una clase `Numerica` y una función `redondear_sig()` propia para el formato de salida.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Nombres exactos de los entregables | 8 | 8 |
| Requisitos de Git (3+ commits, rama integrada) | 8 | 8 |
| Requisitos de código (NumPy, sin pandas) | 12 | 12 |
| Encabezado del JSON: archivo, pareja, seed | 6 | 6 |
| `numerica_1` (8 estadísticos) | 20 | 20 |
| `numerica_2` (8 estadísticos) | 16 | 16 |
| `outliers_numerica_1` (±3 desviaciones) | 12 | 12 |
| `outliers_numerica_2` (±3 desviaciones) | 10 | 10 |
| `benchmark` (NumPy vs bucle puro) | 8 | 8 |
| **Total** | **100** | **100** |
### 2-nov-2026 — Correcciones de la Práctica 2

**Calificación de P2: 85 → 90 / 100.**

**Corrigieron sus dos observaciones** (commit del 28-oct, 07:57). Cambiaron `a_float()`
para que devuelva **`None`** en vez de `-1` cuando no puede convertir, y el `filter` ahora
descarta con `a_float(x) is not None` antes del `map`. Esa era la causa raíz: el `-1`
entraba al análisis como si fuera un dato real.

Con eso reportan `minimo` = **−600.0** en `duracion_incidente_min`, **98,877** valores
válidos y promedio **63.73**; `vehiculos_afectados` ya trae **−60.0** de mínimo. El
`promedio_por_categoria` quedó dentro de tolerancia en las 21 categorías y el filtrado
cuadra (umbral **56.0**, **9,832** registros). Los doce criterios coinciden con la
solución de referencia.

Detalle menor, sin efecto en la calificación: el `filter` llama a `a_float()` y luego el
`map` lo vuelve a llamar, así que cada valor se convierte dos veces. Funciona, pero
guardar la conversión una sola vez es más limpio y la mitad del trabajo.

**Cómo se aplicó el reconocimiento.** Los seis equipos que tenían observaciones en la P2 las atendieron entre el 27 y el 28 de octubre. A quien corrigió y tenía 90 o más, su práctica queda en **99**; a quien tenía menos de 90, en **90**. El 100 se reserva para quien entregó bien desde la primera vez. En la tabla de calificaciones del curso su celda aparece como `anterior/vigente`: el primer número es la entrega original y **el segundo es el que cuenta**.

### Práctica 2 — evaluación (27-oct-2026)

**Calificación: 85 / 100**

Entregada el **26-oct-2026 a las 20:29**, dentro del plazo (la entrega cerraba el lun 26-oct), así que no lleva penalización por retraso.

**Lo que destaca:** **Son los únicos que modelaron el problema con clases propias:** `Categorica` y `Numerica`, cada una con sus métodos. Es más de lo que pedía el enunciado (las clases eran opcionales) y es una buena estructura. También son de los que más commits hicieron sobre `practica2/` (9) y vienen de 68 en P1.

**Criterios cubiertos al 100 %:** Nombres exactos de los entregables; Requisitos de Git (3+ commits, rama integrada); Requisitos de código (5 funciones, `lambda`, `map`/`filter`); Encabezado del JSON: archivo, pareja, seed; `valores_unicos_categorica`; `conteo_por_categoria`; `categoria_mas_frecuente`; `top_3_categorias`.

**Observaciones:**

1. Están descartando los **valores negativos** de las columnas numéricas. Reportan `minimo` = 3.0 en `duracion_incidente_min` cuando el mínimo real es **−600.0**, y **97,616** valores válidos en vez de **98,877**. Los outliers negativos son parte del ruido del dataset a propósito y cuentan como válidos: solo se excluye lo vacío y lo no convertible. Eso arrastra el promedio (65.22 en vez de 63.73), la misma situación en `<numerica_2>`, el `promedio_por_categoria` (20 de 21 categorías fuera de tolerancia) y el filtrado (umbral 57.0 en vez de 56.0; 9,313 registros en vez de 9,832). Lo mismo pasa en `vehiculos_afectados`: reportan 1.0 de mínimo cuando el real es **−60.0**.
2. La causa está en `a_float()`, que devuelve **−1** cuando no puede convertir. Ese −1 es un valor numérico, así que entra al análisis como si fuera un dato real. El enunciado pide **descartar** esos valores con `filter()` antes del `map()`, no sustituirlos por un número.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Nombres exactos de los entregables | 10 | 10 |
| Requisitos de Git (3+ commits, rama integrada) | 8 | 8 |
| Requisitos de código (5 funciones, `lambda`, `map`/`filter`) | 12 | 12 |
| Encabezado del JSON: archivo, pareja, seed | 6 | 6 |
| `valores_unicos_categorica` | 10 | 10 |
| `conteo_por_categoria` | 10 | 10 |
| `categoria_mas_frecuente` | 6 | 6 |
| `top_3_categorias` | 8 | 8 |
| `estadisticas_numerica_1` (con mediana) | 6 | 12 |
| `estadisticas_numerica_2` (con mediana) | 4 | 8 |
| `promedio_por_categoria` | 4 | 6 |
| `filtrado` (percentil 90) | 1 | 4 |
| **Total** | **85** | **100** |

### 13-oct-2026 — Correcciones de la Práctica 1

**Calificación de P1: 68 → 90 / 100.**

**Corrigieron sus cuatro observaciones** (commit del 8-oct), el mismo día que recibieron la
retroalimentación:

1. La semilla ya dice **55**.
2. Las primeras 5 filas ya van separadas con la barra con espacios a los lados.
3. La columna categórica ya es **`zona`**, y lo importante: ahora la toman por nombre en el
   código (`columnas.index("zona")`) en vez de detectarla automáticamente. Ese era el fondo
   de la observación, no solo el nombre en la salida.
4. La columna numérica ya es **`duracion_incidente_min`**: 98877 válidos, mínimo -600.0 y
   máximo 6360.0, exacto como la referencia.

De paso quitaron los acentos de los títulos de sección, con lo que el formato quedó igual al
de la solución de referencia.

Su conteo de la columna categórica sigue distinto (14 valores únicos y `Periferico` con
14127, contra 21 y 13831 de la referencia), pero **no se les descuenta**: viene de que en
`resumen.py:51` hacen `.lower().title()` sin `.strip()`, y ese tipo de normalización se dio
por válida para todo el grupo porque el enunciado de P1 no decía cómo normalizar. Ténganlo
presente para P4 y P5.

**Cómo se aplicó el reconocimiento.** Nueve de los diez equipos que tenían observaciones las atendieron entre el 8 y el 12 de octubre. A quien corrigió y tenía 90 o más, su práctica queda en **99**; a quien tenía menos de 90, en **90**. El 100 se reserva para quien entregó bien desde la primera vez. En la tabla de calificaciones del curso su celda aparece como `anterior/vigente`: el primer número es la entrega original y **el segundo es el que cuenta**.

### Práctica 1 — evaluación (8-oct-2026, 00:51 h)

**Calificación: 68 / 100**

Entregada el **6-oct-2026 a las 14:19**, dentro del plazo (la entrega cerraba el mar 6-oct), así que no lleva penalización por retraso.

**Criterios cubiertos al 100%:** Estructura del monorepo (6/6); Nombres exactos de los entregables; Requisitos de Git (3+ commits, rama mergeada); Python puro (sin `csv` ni `pandas`, lectura con `open`); Formato del `resumen.txt` (encabezado y secciones); Dimensiones: filas, columnas, nombres; Calidad de datos (celdas vacías).

**Observaciones:**

1. La semilla reportada es incorrecta: pusieron `Seed: ?` y su semilla es **55**.
2. Las primeras 5 filas deben ir separadas con ` | ` (barra con espacios a los lados), no con `|` pegado.
3. La columna categórica de su tema es **`zona`** (viene en la tabla de referencia del enunciado), no `telefono`. Por el número de valores únicos que reportan, parece que la están detectando automáticamente (la columna con más valores distintos) en vez de tomarla de la tabla.
4. La columna numérica que pide P1 es la `numerica_1` de su tema, **`duracion_incidente_min`**, no `descripcion_incidente`.

**Desglose:**

| Criterio | Obtenido | Máximo |
|---|:---:|:---:|
| Estructura del monorepo (6/6) | 8 | 8 |
| Nombres exactos de los entregables | 10 | 10 |
| Requisitos de Git (3+ commits, rama mergeada) | 10 | 10 |
| Python puro (sin `csv` ni `pandas`, lectura con `open`) | 8 | 8 |
| Formato del `resumen.txt` (encabezado y secciones) | 9 | 9 |
| Encabezado: Archivo, Pareja, Seed | 5 | 10 |
| Dimensiones: filas, columnas, nombres | 10 | 10 |
| Primeras 5 filas (separadas con barra y espacios) | 3 | 5 |
| Columna categórica (nombre, únicos, más frecuente) | 0 | 12 |
| Columna numérica_1 (nombre, válidos, mín, máx) | 0 | 13 |
| Calidad de datos (celdas vacías) | 5 | 5 |
| **Total** | **68** | **100** |

### 26-sep-2026

**Estatus:** 5/6 de la estructura esperada.

Buen avance: completaron `src/` y `resultados/` en las 6 carpetas `practicaN/` (antes estaban vacías). Sigue pendiente terminar `proyecto/`: por ahora solo tiene `datos/`, les falta agregar `src/` y `resultados/` dentro. También sigue la carpeta extra `mi_primer_proyecto/` en la raíz que no forma parte de la estructura esperada.

### 23-sep-2026

**Estatus:** 4/6 de la estructura esperada.

Sigue igual: `practica1` a `practica6` y `proyecto/` siguen vacías, les falta llenarlas con sus subcarpetas `src/` y `resultados/` (`proyecto/` también necesita `datos/`). También notamos una carpeta extra `mi_primer_proyecto/` en la raíz que no forma parte de la estructura esperada.

📖 **Práctica 1 ya está disponible.** La encontrarán en `labs/P1/P1_setup_reconocimiento.md`, dentro del repositorio del profesor: https://github.com/ESCOMLCD/pcd202701/blob/main/labs/P1/P1_setup_reconocimiento.md — léanla completa antes de empezar a programar, ahí está todo lo que deben hacer, el formato exacto de `resumen.txt` y la fecha de entrega (mar 6-oct).

### 22-sep-2026

**Estatus:** 4/6 de la estructura esperada.

Buen avance: agregaron `requirements.txt`, reemplazaron `codigos/` por `datos/`, y crearon las 6 carpetas `practica1` a `practica6` más `proyecto/`. Les falta llenar cada una con sus subcarpetas `src/` y `resultados/` (y `proyecto/` también necesita `datos/`) — por ahora están vacías. También resolvieron el `.DS_Store` que tenían versionado, bien hecho. Ya les dejamos su dataset (`reportes_transito-ruido_100.csv` y `_100000.csv`) dentro de `datos/`.

### 19-sep-2026

Observaciones Repositorio:
1- No tiene requirements.txt
2- No tiene la carpeta datos/
3- No tiene las carpetas practica1 a practica6 (tiene una carpeta "codigos/" en su lugar)
4- No tiene la carpeta proyecto/
5- Tiene un archivo .DS_Store versionado; deberia estar en .gitignore


