---
name: inegi-stats-viz
description: Ejecuta análisis estadístico en Python (media, mediana, moda, varianza, desviación estándar, distribuciones y regresión lineal) con Matplotlib y genera una interfaz web moderna, responsiva, accesible (WCAG 2.1 AA) con paleta feminista UNAM, aviso de privacidad y pestaña de principios universitarios.
user-invocable: true
---
# Protocolo de Análisis Estadístico y Maquetación Web

## Fase 1: Procesamiento Estadístico y Gráficas 
1. Leer los indicadores validados en `data/mapa_indicadores.json` y descargar sus series históricas completas (`Recientes = false`) desde la API v2.0 del INEGI usando `INEGI_TOKEN`.
2. Calcular con `numpy`, `pandas` y `scipy.stats`:
   - **Tendencia central:** Media ($\mu$), mediana y moda.
   - **Dispersión:** Varianza muestral ($s^2$), desviación estándar ($s$), mínimo, máximo y coeficiente de variación ($CV$).
   - **Distribución:** Asimetría (*skewness*), curtosis, prueba de normalidad Shapiro-Wilk y curva normal teórica ($\mathcal{N}(\mu, \sigma^2)$).
   - **Regresión lineal simple ($y = mx + b$):** Con el tiempo ($t$) en el eje X y el valor del indicador ($y$) en el eje Y mediante `scipy.stats.linregress` (pendiente $m$, intercepto $b$, $r$, $R^2$ y valor-$p$).
3. Generar con `matplotlib` (300 DPI, fuentes legibles y paleta morado `#5B2C83`, verde `#1E7E58` y naranja `#C84B11`) en `web/assets/graficas/`:
   - `{id}_regresion.png`: Serie real + recta de regresión lineal + banda $\pm 1\sigma$.
   - `{id}_distribucion.png`: Histograma + curva KDE y distribución normal superpuesta, marcando media y moda.
4. Exportar resultados y textos descriptivos (para atributos `alt` accesibles) en `data/analisis_inegi.json`.

## Fase 2: Maqueta Web Moderna, Responsiva y Accesible (`web/`)
Construir `web/index.html`, `web/styles.css` y `web/app.js` (HTML5 semántico, CSS3 Grid/Flexbox y JS Vanilla sin frameworks externos) cumpliendo estos 5 requisitos obligatorios:

1. **Paleta del Feminismo (CIGU / Cultura UNAM):**
   - Variables CSS basadas en morado (`#5B2C83`), verde (`#1E7E58`) y naranja (`#C84B11`) sobre fondos claros (`#FAF8FC` / `#FFFFFF`) y texto oscuro (`#1A1625`), con significado simbólico documentado en la interfaz.
2. **Accesibilidad Universal (WCAG 2.1 Nivel AA):**
   - Enlace visible al enfocar *"Saltar al contenido principal"* (`#main-content`).
   - Navegación por pestañas (`role="tablist"`, `role="tab"`, `aria-selected`, `aria-controls`, `role="tabpanel"`) operable con ratón y teclado (flechas izquierda/derecha).
   - Barra de herramientas de accesibilidad en el encabezado con botones para: **Aumentar/Restablecer tamaño de texto** y **Activar modo Alto Contraste**.
   - Indicadores de foco visibles (`:focus-visible` con contorno de `3px`), etiquetas `aria-label` y atributos `alt` dinámicos detallados en cada gráfica generada por Python.
3. **Diseño Responsivo (*Mobile-First*):**
   - Tipografía fluida con `clamp()`, cuadrículas adaptables (`grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr))`), tablas con desplazamiento horizontal accesible (`overflow-x: auto` y `tabindex="0"`) y menú de pestañas adaptable a pantallas de 320px hasta monitores de escritorio.
4. **Pestaña Interna "Principios UNAM":**
   - Incluir una pestaña dedicada dentro de la página que explique los principios rectores de los *Lineamientos para la aplicación de los principios de taxatividad y proporcionalidad en la determinación de las sanciones en casos de violencia de género en la UNAM* (cero tolerancia, taxatividad, proporcionalidad, legalidad, debida diligencia, perspectiva de género, interseccionalidad, confidencialidad y no revictimización).
   - Incluir un botón/enlace externo accesible (`target="_blank" rel="noopener noreferrer"`) hacia `https://coordinaciongenero.unam.mx/2021/12/lineamientos-taxatividad-unam/` con aviso de apertura en nueva pestaña.
5. **Aviso de Privacidad Integral y Simplificado:**
   - Incluir un enlace en el pie de página y un modal accesible (`<dialog>`) con el **Aviso de Privacidad** del proyecto académico: declarar que no se recaban datos personales sensibles ni cookies publicitarias, y que toda la información proviene de registros estadísticos públicos y anonimizados del INEGI (Ley General de Protección de Datos Personales en Posesión de Sujetos Obligados).
