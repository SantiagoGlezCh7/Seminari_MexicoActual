# Especificaciones de Diseño — Dashboard INEGI / Seminario México Actual

## 1. Propósito

Dashboard web estático (sin servidor) para visualizar indicadores sociales descargados
de la API BISE del INEGI, en el contexto del seminario académico "México Actual" de la UNAM.
Los datos provienen de `../data/analisis_inegi.json` cargado mediante `fetch()`.
Las gráficas son imágenes PNG/SVG generadas por Python y almacenadas en `web/assets/graficas/`.

---

## 2. Stack tecnológico

- HTML5 semántico (sin frameworks)
- CSS3 puro (sin librerías, variables CSS para theming)
- JavaScript Vanilla (sin jQuery, sin frameworks)
- Sin dependencias externas en tiempo de ejecución

---

## 3. Paleta de colores (identidad UNAM)

| Token CSS          | Valor     | Uso                                      |
|--------------------|-----------|------------------------------------------|
| `--color-azul`     | `#003B8E` | Fondo encabezado, acentos primarios      |
| `--color-oro`      | `#C8972B` | Destacados, pestañas activas, borde      |
| `--color-rojo`     | `#B22222` | Alertas, indicadores críticos            |
| `--color-fondo`    | `#F5F5F5` | Fondo general                            |
| `--color-superficie`| `#FFFFFF` | Tarjetas y paneles                       |
| `--color-texto`    | `#1A1A1A` | Texto principal                          |
| `--color-muted`    | `#555555` | Texto secundario, metadatos              |
| `--color-borde`    | `#DDDDDD` | Bordes de tarjetas y separadores         |

**Modo alto contraste** (activado por `prefers-contrast: more` y clase `.alto-contraste`):
- Fondo: `#000000`, texto: `#FFFFFF`, acentos: `#FFFF00`

---

## 4. Tipografía

- Familia: `system-ui, -apple-system, "Segoe UI", Arial, sans-serif`
- Base: 16px / line-height 1.6
- Encabezados: `--color-azul` peso 700
- Tamaños: h1 = 1.75rem, h2 = 1.4rem, h3 = 1.1rem

---

## 5. Estructura de archivos

```
web/
├── index.html
├── styles.css
├── app.js
└── assets/
    ├── logo-unam.svg          (placeholder SVG incrustado en HTML si no existe)
    └── graficas/
        ├── endireh_violencia.png
        ├── ensu_inseguridad.png
        ├── enut_uso_tiempo.png
        └── edr_defunciones.png
```

---

## 6. Estructura HTML (`index.html`)

```
<header>          → Logo UNAM + título + subtítulo + toggle alto contraste
<nav role="tablist">  → 5 pestañas (ver §7)
<main>
  <section id="tab-resumen">
  <section id="tab-violencia">
  <section id="tab-inseguridad">
  <section id="tab-tiempo">
  <section id="tab-defunciones">
  <section id="tab-principios">
<footer>          → Créditos UNAM + enlace modal aviso de privacidad
<dialog id="modal-privacidad">
```

---

## 7. Pestañas de navegación

| # | ID pestaña        | Etiqueta visible            | Ícono (Unicode) |
|---|-------------------|-----------------------------|-----------------|
| 1 | `tab-resumen`     | Resumen General             | 📊              |
| 2 | `tab-violencia`   | ENDIREH — Violencia         | 🔴              |
| 3 | `tab-inseguridad` | ENSU — Inseguridad          | 🟠              |
| 4 | `tab-tiempo`      | ENUT — Uso del Tiempo       | 🟡              |
| 5 | `tab-defunciones` | EDR — Defunciones           | 🔵              |
| 6 | `tab-principios`  | Principios UNAM             | 🎓              |

Comportamiento:
- Solo una sección visible a la vez.
- La pestaña activa tiene borde inferior `--color-oro` y `aria-selected="true"`.
- Navegación por teclado: flechas ← → entre pestañas, Enter/Espacio para activar.
- Hash de URL se actualiza (`#tab-violencia`, etc.) para permitir enlaces directos.

---

## 8. Sección: Resumen General (`#tab-resumen`)

Contiene:
- **Tarjetas de resumen** (grid 2×2 en desktop, 1 columna en móvil): una por categoría.
  Cada tarjeta muestra:
  - Nombre de la encuesta
  - Total de indicadores mapeados
  - Indicadores disponibles en CDMX
  - Color de acento por categoría
- **Tabla de comparación CDMX vs Nacional** con los totales de `analisis_inegi.json`.
- Texto introductorio del seminario (cargado desde el campo `meta.descripcion` del JSON).

---

## 9. Secciones temáticas (tabs 2–5)

Cada sección contiene:

1. **Encabezado de sección**: título (`h2`) + descripción corta de la encuesta.
2. **Gráfica principal**: `<img>` apuntando a `assets/graficas/{categoria}.png`.
   - `loading="lazy"`, `alt` descriptivo, tamaño máximo 100% del contenedor.
   - Envuelta en `<figure>` con `<figcaption>`.
3. **Tabla de indicadores**: muestra los primeros 10 indicadores de la categoría
   (cargados dinámicamente desde el JSON), con columnas:
   `ID | Descripción | CDMX (09) | Nacional (00)`
   - Columnas de disponibilidad muestran ✓ / ✗ con colores verde/rojo.
   - Botón "Ver todos" que expande la tabla completa (toggle con animación CSS).
4. **Nota metodológica**: texto estático sobre la fuente (INEGI BISE API v2).

---

## 10. Sección: Principios UNAM (`#tab-principios`)

Contenido estático (no requiere JSON):

- **Encabezado**: "Principios Universitarios" con escudo UNAM placeholder.
- **Lista de principios** (acordeón accesible):
  1. Libertad de cátedra e investigación
  2. Acceso universal al conocimiento
  3. Compromiso con la sociedad mexicana
  4. Respeto a los derechos humanos
  5. Responsabilidad social y ética en el uso de datos públicos
  6. Transparencia en la investigación
- Cada principio tiene un título clickeable que expande/colapsa descripción.
- Implementado con `<details>/<summary>` nativo (sin JavaScript).

---

## 11. Modal: Aviso de Privacidad

Elemento `<dialog id="modal-privacidad">`.
Activado por enlace en el footer: "Aviso de Privacidad".

Contenido:
- Título: "Aviso de Privacidad"
- Párrafo: "Este sitio no recopila datos personales. Los datos mostrados provienen del INEGI (Instituto Nacional de Estadística y Geografía) mediante su API pública BISE. El uso es exclusivamente académico en el marco del Seminario México Actual, UNAM."
- Botón de cierre: "Cerrar" (también cierra con Escape y clic fuera del dialog).
- Foco atrapado dentro del dialog mientras esté abierto (accesibilidad).

---

## 12. Diseño responsivo

| Breakpoint    | Comportamiento                                          |
|---------------|---------------------------------------------------------|
| > 1024px      | Nav horizontal, grid 2 col para tarjetas, tablas full  |
| 768px–1024px  | Nav horizontal compacto, grid 2 col                     |
| < 768px       | Nav se convierte en selector `<select>`, grid 1 col     |

Regla CSS general: `max-width: 1200px; margin: 0 auto; padding: 0 1rem`

---

## 13. Accesibilidad (WCAG AA)

- Todos los elementos interactivos tienen `focus-visible` con outline `2px solid --color-oro`.
- Imágenes con `alt` descriptivo; decorativas con `alt=""`.
- Tablas con `<caption>`, `<th scope="col">`.
- Modal con `role="dialog"`, `aria-labelledby`, `aria-modal="true"`.
- Contraste mínimo 4.5:1 para texto normal, 3:1 para texto grande.
- Skip-link: "Saltar al contenido principal" como primer elemento del `<body>`.
- `lang="es"` en `<html>`.

---

## 14. Estructura de `../data/analisis_inegi.json`

```json
{
  "meta": {
    "generado": "2026-12-09",
    "fuente": "INEGI BISE API v2",
    "descripcion": "Indicadores sociales seleccionados para el Seminario México Actual, UNAM."
  },
  "categorias": {
    "ENDIREH_violencia": {
      "nombre": "ENDIREH — Violencia contra la Mujer",
      "descripcion": "Encuesta Nacional sobre la Dinámica de las Relaciones en los Hogares.",
      "total": 82,
      "disponibles_cdmx": 82,
      "disponibles_nal": 82,
      "indicadores": [...]   ← mismo formato que mapa_indicadores.json
    },
    "ENSU_inseguridad": { ... },
    "ENUT_uso_tiempo":  { ... },
    "EDR_defunciones":  { ... }
  }
}
```

---

## 15. Footer

Contenido:
- Logo / nombre UNAM (texto)
- "Datos: INEGI BISE API · Seminario México Actual · © 2026"
- Enlace: "Aviso de Privacidad" (abre modal)
- Enlace: "Código fuente en GitHub" (href="#", placeholder)
