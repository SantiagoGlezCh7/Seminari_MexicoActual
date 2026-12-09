# Contexto del Proyecto
Investigación cuantitativa y visualización de datos para el **Seminario de México Actual** sobre desigualdad de género, violencia contra las mujeres (en ámbitos comunitario y de pareja), percepción de inseguridad urbana en la Ciudad de México y distribución del trabajo doméstico no remunerado en México, utilizando series históricas oficiales de la API v2.0 del Banco de Indicadores (BISE) del INEGI.

# Estructura del Repositorio
- `AGENTS.md`: Reglas globales de arquitectura, seguridad e integridad científica.
- `.bob/skills/`: Habilidades especializadas del proyecto (`inegi-catalog-mapper`, `inegi-stats-viz`).
- `scripts/`: Pipelines en Python (`mapear_catalogo.py`, `analizar_y_graficar.py`).
- `data/`: Archivos JSON estructurados (`mapa_indicadores.json`, `analisis_inegi.json`).
- `web/`: Interfaz de visualización (`index.html`, `styles.css`, `app.js`) y gráficas generadas en `web/assets/graficas/`.

# Stack Tecnológico Obligatorio
- **Procesamiento, Estadística y Gráficas (ETL):** Python 3.11+, `requests`, `pandas`, `numpy`, `scipy`, `matplotlib`.
- **Intercambio de Datos:** Archivos JSON estáticos y limpios almacenados en `data/`.
- **Frontend:** HTML5 semántico, CSS3 (Grid/Flexbox y variables CSS) y JavaScript Vanilla (ES6+ con `fetch` asíncrono). Prohibido instalar frameworks externos (ni React, Vue, Tailwind o Bootstrap).

# Alcance Actual: Análisis Estadístico y Maquetación Web
1. **Fase 1 (Python - Ciencia de Datos):**
   - Extraer las series históricas completas (`Recientes = false`) de los indicadores validados de ENDIREH, ENSU, ENUT y Estadísticas de Defunciones (EDR).
   - Calcular para cada serie: media ($\mu$), mediana, moda, varianza muestral ($s^2$), desviación estándar ($s$), asimetría, curtosis, prueba de normalidad (Shapiro-Wilk) y regresión lineal simple por Mínimos Cuadrados Ordinarios ($y = mx + b$, $r$, $R^2$ y valor-$p$).
   - Generar gráficas en alta resolución (300 DPI) con `matplotlib` dentro de `web/assets/graficas/` (serie temporal con recta de regresión lineal y distribución/histograma con curva normal, media y moda).
   - Exportar todos los cálculos, ecuaciones, interpretaciones y rutas de imágenes en `data/analisis_inegi.json`.
2. **Fase 2 (Frontend - Maquetación):**
   - Desarrollar `web/index.html`, `web/styles.css` y `web/app.js` leyendo `../data/analisis_inegi.json` mediante `fetch()`.
   - Renderizar tarjetas KPI con las medidas estadísticas, parámetros de regresión lineal y las gráficas `.png` generadas por Python incrustadas en la página.

# Reglas de Seguridad e Integridad Científica
1. **Protección de credenciales:** Nunca escribir el `INEGI_TOKEN` directamente en el código fuente ni en los archivos JSON; leerlo siempre desde la variable de entorno `INEGI_TOKEN`.
2. **Fidelidad de datos:** Nunca inventar, alterar ni interpolar observaciones faltantes del INEGI sin documentarlo explícitamente en los metadatos.
3. **Trazabilidad metodológica:** Toda serie y visualización debe conservar su `id_indicador`, descripción oficial, encuesta de origen (ENDIREH, ENSU, ENUT o EDR), unidad de medida, tamaño de muestra ($n$) y área geográfica (`00` Nacional, `09` Ciudad de México).
4. **Respeto a los archivos de investigación:** No modificar textos teóricos ni documentos externos del seminario sin autorización explícita.
