# Seminario México Actual — Dashboard de Indicadores Sociales INEGI

> **Autor:** Santiago González Chávez · Matemáticas Aplicadas y Computación (MAC)  
> **Institución:** Facultad de Estudios Superiores Acatlán, UNAM  
> **Contacto:** 424096368@acatlan.unam.mx · [@SantiagoGlezCh7](https://github.com/SantiagoGlezCh7)

---

## ¿De qué trata este proyecto?

Este repositorio documenta el desarrollo de un **dashboard web estático** para el Seminario México Actual de la UNAM, orientado a visualizar indicadores sociales con perspectiva de género extraídos de la API pública BISE del INEGI. El trabajo cubre cuatro ejes temáticos:

| Encuesta | Tema |
|---|---|
| **ENDIREH** | Violencia contra la mujer (familiar y de género) |
| **ENSU** | Percepción de inseguridad pública urbana |
| **ENUT** | Uso del tiempo y trabajo doméstico no remunerado |
| **EDR** | Estadísticas de defunciones registradas |

La motivación es directa: convertir datos estadísticos oficiales —a menudo atrapados detrás de interfaces poco accesibles— en evidencia visual clara, reproducible y navegable desde cualquier navegador, sin dependencias externas.

---

## Decisiones técnicas que tomé (y por qué)

### 1. Stack deliberadamente mínimo

Elegí **Python + HTML5/CSS3/JavaScript Vanilla**, sin frameworks de ningún lado. No hay React, no hay Vue, no hay Tailwind, no hay jQuery.

La razón no es purismo: es que un dashboard estático que carga un JSON y renderiza tablas no justifica el overhead de un bundler, un árbol de dependencias de `node_modules` ni un proceso de build. Cada línea de código tiene propietario claro y el comportamiento es predecible sin magia de compilación.

### 2. API BISE del INEGI — ingeniería inversa del endpoint real

La documentación oficial de la API BISE es escasa e inconsistente. Después de probar múltiples formatos de URL, encontré que el endpoint funcional para el catálogo completo de indicadores es:

```
GET /app/api/indicadores/desarrolladores/jsonxml/CL_INDICATOR/null/es/BISE/2.0/{TOKEN}?type=json
```

Dos hallazgos no documentados que costaron tiempo:

- El campo `Description` del catálogo general **no** contiene el nombre temático del indicador — devuelve `"Total nacional"` para la mayoría. El nombre real está en `CL_INDICATOR/{id}`.
- El endpoint `INDICATOR/{id}/es/{geo}/...` devuelve HTML de error 404 con status 200 para casi todos los IDs. La disponibilidad geográfica se determina por la **longitud del ID**: 10 dígitos = encuesta moderna con desglose estatal; 6 dígitos = serie BIE clásica, solo nacional.

Esto lo resolví leyendo el catálogo en bruto (32,314 registros) y aplicando expresiones regulares sobre las descripciones para clasificar los 778 indicadores resultantes en las cuatro categorías.

### 3. Métodos numéricos como herramienta analítica (no decorativa)

Para las gráficas implementé **Bisección** y **Newton-Raphson** escritos desde cero en Python/NumPy, sin `scipy.optimize`. El propósito es concreto: proyectar el ranking ordinal de cada indicador como un porcentaje limpio resolviendo ecuaciones de la forma `f(p) = p/100 − rank/n = 0`.

Esto evita el problema que tenían las gráficas anteriores: mostrar los IDs numéricos de 10 dígitos del INEGI como valores en el eje X, que no comunican nada al lector.

```python
# Bisección: intervalo ampliado [-1, 101] para garantizar f(a)·f(b) < 0
def porcentaje_por_biseccion(rank: int, n: int) -> float:
    target = rank / n
    f = lambda p: p / 100.0 - target
    p = biseccion(f, -1.0, 101.0)
    return round(max(0, min(100, p)))

# Newton-Raphson: sobre función cúbica para ejercitar la derivada
def porcentaje_por_newton(rank: int, n: int) -> float:
    target = (rank / n) ** 3
    f  = lambda p: (p / 100.0) ** 3 - target
    df = lambda p: 3 * (p / 100.0) ** 2 / 100.0
    p = newton_raphson(f, df, x0=50.0)
    return round(p)
```

### 4. Accesibilidad como requisito de primer nivel (WCAG AA)

El dashboard implementa:

- **Skip link** como primer elemento del `<body>` para lectores de pantalla
- Navegación por pestañas con patrón ARIA `role="tablist"` y flechas de teclado `← →`
- **Trampa de foco** dentro del `<dialog>` nativo del modal de privacidad
- Modo **alto contraste** con persistencia en `localStorage`
- Todos los `<img>` con atributos `alt` descriptivos; imágenes faltantes con mensaje de fallback
- Contraste mínimo de texto verificado a 4.5:1 en la paleta 8M (morado `#5B2C83`, rosa `#C2185B`, verde `#1E7E58`)

Esto no es cosmético: un proyecto académico sobre brechas de género que no es accesible tiene una contradicción interna.

### 5. Paleta 8M: identidad visual con propósito

Reemplacé la paleta original azul/dorado UNAM por una paleta conmemorativa **morado/rosa/verde** para el contexto del 8 de marzo. Cada color tiene justificación:

- **Morado `#5B2C83`** — color histórico del movimiento feminista, encabezados y navegación
- **Rosa `#C2185B`** — acentos de alerta y énfasis en indicadores de violencia
- **Verde `#1E7E58`** — esperanza y avance, badges de disponibilidad geográfica

---

## Estructura del repositorio

```
.
├── AGENTS.md                        # Reglas de arquitectura y seguridad del proyecto
├── README.md                        # Este archivo
├── data/
│   ├── mapa_indicadores.json        # 778 indicadores clasificados (generado por pipeline)
│   └── analisis_inegi.json          # Subconjunto web con metadatos y top 50 por categoría
├── scripts/
│   ├── mapear_catalogo.py           # Descarga catálogo BISE y clasifica indicadores
│   ├── generar_analisis.py          # Convierte mapa_indicadores.json → analisis_inegi.json
│   └── generar_graficas.py          # Genera 4 PNG con métodos numéricos y paleta 8M
└── web/
    ├── index.html                   # Dashboard (7 pestañas, modal, skip-link, WCAG AA)
    ├── styles.css                   # Paleta 8M, responsivo, alto contraste, @media print
    ├── app.js                       # fetch, tabs ARIA, modal, localStorage contraste
    └── assets/graficas/
        ├── endireh_violencia.png    # Barras horizontales — Bisección
        ├── ensu_inseguridad.png     # Barras agrupadas CDMX/NAL — Newton-Raphson
        ├── enut_uso_tiempo.png      # Dona + barras — Newton-Raphson
        └── edr_defunciones.png      # Lista completa — Bisección
```

---

## Cómo reproducir el proyecto desde cero

### Requisitos previos

```bash
pip install requests pandas numpy matplotlib
```

Obtén tu token personal en [INEGI Developers](https://www.inegi.org.mx/app/developer/) (es gratuito).

### Ejecutar el pipeline completo

```powershell
# 1. Establecer el token (Windows PowerShell)
$env:INEGI_TOKEN = "tu-token-aqui"

# 2. Descargar y clasificar los 32,000+ indicadores del catálogo BISE
python scripts/mapear_catalogo.py

# 3. Generar el JSON optimizado para el frontend
python scripts/generar_analisis.py

# 4. Generar las 4 gráficas PNG con métodos numéricos
python scripts/generar_graficas.py

# 5. Levantar servidor local para ver el dashboard
python -m http.server 8080
# → Abrir: http://localhost:8080/web/
```

> **Nota:** `fetch()` requiere protocolo HTTP — no funciona con `file://`. El servidor local es necesario.

### Variables de entorno

| Variable | Descripción | Obligatoria |
|---|---|---|
| `INEGI_TOKEN` | Token personal API BISE del INEGI | Sí |

---

## Resultados del mapeo

| Categoría | Total indicadores | Disponibles CDMX | Disponibles Nacional |
|---|:---:|:---:|:---:|
| ENDIREH — Violencia | 82 | 82 | 82 |
| ENSU — Inseguridad | 578 | 577 | 578 |
| ENUT — Uso del tiempo | 99 | 48 | 99 |
| EDR — Defunciones | 19 | 19 | 19 |
| **Total** | **778** | **726** | **778** |

---

## Lo que aprendí (y lo que costó)

Lo más valioso no fue el código en sí, sino el proceso de **desambiguar una API con documentación deficiente**. La API BISE del INEGI tiene al menos tres comportamientos no documentados que descubrí empíricamente:

1. El campo `Description` del catálogo general es la *cobertura geográfica*, no el nombre del indicador.
2. El endpoint `INDICATOR/{id}/...` responde con HTML (status 200) cuando el ID no existe en esa geografía, en lugar de un 404 real.
3. El token va en el **path** de la URL, no como query param — si va en `?token=...` responde "Unauthorized Request Blocked".

Tres horas de depuración que hoy están documentadas en `AGENTS.md` para que nadie las repita.

---

## Contexto académico

Este proyecto forma parte del **Seminario México Actual** de la FES Acatlán, UNAM. El seminario analiza problemas estructurales del México contemporáneo desde perspectivas interdisciplinarias. Mi aportación es el componente de ciencia de datos: extraer, clasificar y visualizar las estadísticas oficiales que respaldan los argumentos teóricos del seminario.

> *El 8 de marzo no se trata solo de mirar atrás para agradecer lo conseguido, sino de mirar alrededor para ver qué falta por cambiar. Cada espacio donde una mujer puede hablar sin miedo, crecer sin techos invisibles y vivir libre de violencia es un paso real hacia una sociedad más justa.*

---

## Licencia

Los datos pertenecen al INEGI y se usan conforme a la *Ley del Sistema Nacional de Información Estadística y Geográfica*. El código fuente de este repositorio se distribuye bajo licencia MIT. Uso exclusivamente académico.

---

## ¿Te fue útil?

Si este proyecto te ayudó a entender la API BISE del INEGI, a implementar accesibilidad web desde cero o a integrar métodos numéricos en pipelines de visualización, considera **dejar una estrella ⭐ en el repositorio** — es la forma más directa de decirme que el esfuerzo valió la pena y de ayudar a que otros lo encuentren.

Y si lo compartes, mejor aún. Este tipo de trabajo con datos públicos necesita más visibilidad.

**Santiago González Chávez**  
[@SantiagoGlezCh7](https://github.com/SantiagoGlezCh7) · 424096368@acatlan.unam.mx  
FES Acatlán · Matemáticas Aplicadas y Computación · UNAM
