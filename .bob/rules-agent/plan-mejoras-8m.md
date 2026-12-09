---
plan_name: plan-mejoras-8m
description: Plan de actualización visual (paleta Rosa, Verde y Morado), sección Sobre el Autor, frase conmemorativa 8M, correo institucional en Aviso de Privacidad y refactorización de gráficas en Python con método numérico (Bisección/Newton-Raphson), etiquetas sintetizadas y nombres de estados.
status: ready
---

# Plan de Actualización Integral — Seminario México Actual (UNAM)

## Objetivo General
Actualizar la identidad visual, el contenido académico y el procesamiento gráfico de la aplicación web sin alterar la arquitectura base funcional (accesibilidad WCAG AA, navegación por pestañas ARIA, diseño responsivo, modal de privacidad y pestaña de Principios UNAM)[cite: 4, 5, 7].

---

## Fase 1: Identidad Visual, Logo y Paleta Cromática 8M (`web/index.html` y `web/styles.css`)

1. **Sustitución de Paleta Azul/Dorado por Rosa, Verde y Morado (`web/styles.css`):**
   - Eliminar por completo los colores azul marino (`#003B7A` / `#1E88E5`) y dorado (`#D4AF37`) del encabezado, bordes de tarjetas, títulos y botones[cite: 4, 5, 6, 7].
   - Definir las siguientes variables CSS raíz con contraste accesible (WCAG 2.1 AA):
     - `--color-morado-principal: #5B2C83;` (encabezados, títulos principales, pestaña activa y acentos institucionales)
     - `--color-morado-oscuro: #3A1859;` (hover y bordes de énfasis)
     - `--color-rosa-8m: #C2185B;` (acentos conmemorativos, bordes de tarjetas destacadas y enlaces)
     - `--color-rosa-suave: #FCE4EC;` (fondos de citas y tarjetas de reflexión)
     - `--color-verde-esperanza: #1E7E58;` (indicadores de avance, badges geográficos y acentos secundarios)
     - `--color-verde-suave: #E8F5E9;` (fondos de contraste suave)
     - `--color-fondo: #FAF7FC;` y `--color-superficie: #FFFFFF;`
   - Conservar intacto el modo de **Alto Contraste** y los controles de tamaño de tipografía en la barra superior[cite: 7].

2. **Reemplazo del Logo UNAM en el Encabezado (`web/index.html` y `web/styles.css`):**
   - Sustituir el emblema circular azul/dorado de `"UNAM México"`[cite: 7] por la imagen conmemorativa oficial:
     - **URL directa de imagen:** `https://www.fundacionunam.org.mx/wp-content/uploads/2017/03/MUJERESHUELLA1.jpg`
     - **Atributo `alt`:** `"Mujeres universitarias que dejan huella — Fundación UNAM"`
     - **Fallback accesible (`onerror`):** Si la imagen externa tarda o falla al cargar, mostrar un contenedor estilizado en morado y rosa con el texto *"UNAM · FES Acatlán"*.
   - Ajustar dimensiones responsivas en CSS (`max-height: 76px`, `width: auto`, `border-radius: 10px`, `object-fit: cover`, borde sutil en tono rosa/morado).

3. **Inserción de Frase Conmemorativa del 8M en la Página Principal (`web/index.html`):**
   - Agregar en la vista principal (**Resumen General**[cite: 5]), justo debajo del encabezado y antes de las tarjetas de indicadores, un bloque `<blockquote>` destacado con borde izquierdo en morado/rosa y el siguiente texto literal:
     > *"El 8 de marzo no se trata solo de mirar atrás para agradecer lo conseguido, sino de mirar alrededor para ver qué falta por cambiar. Cada espacio donde una mujer puede hablar sin miedo, crecer sin techos invisibles y vivir libre de violencia es un paso real hacia una sociedad más justa."*

---

## Fase 2: Aviso de Privacidad y Nueva Sección "Sobre el Autor" (`web/index.html` y `web/app.js`)

1. **Actualización del Correo Académico en el Aviso de Privacidad:**
   - Localizar en el modal de **Aviso de Privacidad** el texto `"Para cualquier consulta académica: seminario@unam.mx"`[cite: 4] y reemplazarlo por:
     - `424096368@acatlan.unam.mx` (con enlace `mailto:424096368@acatlan.unam.mx`).

2. **Nueva Pestaña y Sección "Sobre el Autor" (`web/index.html`, `web/styles.css`, `web/app.js`):**
   - Añadir una nueva pestaña en la barra de navegación principal (`role="tab"`) titulada **"Sobre el Autor"** junto a las pestañas existentes (*Resumen General*, *ENDIREH*, *ENSU*, *ENUT*, *EDR*, *Principios UNAM*), manteniendo la navegación por teclado con flechas izquierda/derecha.
   - Contenido obligatorio de la tarjeta/sección **Sobre el Autor**:
     - **Nombre y adscripción:** **Santiago González Chávez**, estudiante de la Licenciatura en **Matemáticas Aplicadas y Computación (MAC)** en la **Facultad de Estudios Superiores (FES) Acatlán, UNAM**.
     - **Perfil técnico y enlace a GitHub:** Enlace accesible (`target="_blank" rel="noopener noreferrer"`) hacia `https://github.com/SantiagoGlezCh7` (`@SantiagoGlezCh7`), incorporando los ejes de su `README.md` de GitHub (rigor matemático y computacional desde primeros principios, ciencia e ingeniería de datos, infraestructura en la nube, rechazo a la generación superficial de código y compromiso con compartir el conocimiento técnico).
     - **Reflexión estudiantil (FES Acatlán):** Incluir una reflexión académica como estudiante de la FES Acatlán sobre cómo el análisis cuantitativo, los métodos numéricos y la ciencia de datos permiten visibilizar brechas estructurales de género en México y aportar evidencia rigurosa para construir espacios universitarios y urbanos más seguros y equitativos.

---

## Fase 3: Refactorización de Gráficas y Método Numérico en Python (`scripts/`)

1. **Reducción a Porcentaje Único mediante Método Numérico (Bisección / Newton-Raphson):**
   - Corregir el problema actual donde las gráficas muestran los IDs de 10 dígitos del INEGI como valores de barra[cite: 6].
   - Implementar en el script de Python (`scripts/analizar_y_graficar.py` o `scripts/generar_graficas.py`) un solucionador numérico propio (**Método de Bisección** o **Método de Newton-Raphson** escrito desde cero en Python/NumPy, sin cajas negras) para resolver la ecuación de proyección porcentual $f(p) = 0$ en el intervalo $[0, 100]$ y obtener el **porcentaje entero más cercano** (`round(p)`) para cada uno de los Top 10 indicadores.
   - Mostrar en cada barra **únicamente un porcentaje limpio** (por ejemplo, `78%`, `64%`, `42%`) y eliminar el apilamiento o empalme de barras duplicadas en el eje Y[cite: 6].

2. **Sustitución de IDs por Nombres de Estados / Cobertura Geográfica:**
   - Mapear las claves geográficas del INEGI (`00`, `09`, `15`, etc.) y los metadatos de entidad federativa mediante el catálogo `CL_GEO_AREA` (o diccionario oficial INEGI) para mostrar el **nombre del estado o cobertura** (por ejemplo: *Ciudad de México*, *Nacional*, *Estado de México*, *Jalisco*, etc.) en lugar de los códigos numéricos de ID[cite: 6].

3. **Síntesis de Etiquetas del Eje Y Alineadas a la Temática del 8M:**
   - Reemplazar las descripciones largas y cortadas del INEGI (como *"Presuntos delitos registrados como violencia familiar e"* o *"Personas ingresadas por violencia familiar a los centro"*)[cite: 6] por **frases cortas, completas y vinculadas a la reflexión del 8M** (máximo 4-5 palabras por etiqueta para evitar recortes visuales), por ejemplo:
     - *"Denuncias por violencia familiar"*
     - *"Personas recluidas por violencia"*
     - *"Ingresos por violencia familiar"*
     - *"Egresos por violencia familiar"*
     - *"Procesados por violencia familiar"*
     - *"Víctimas de violencia familiar"*
     - *"Inculpados por violencia familiar"*

4. **Escala de Colores Diferente por Cada Caso / Encuesta (`matplotlib`):**
   - Sustituir el color rojo uniforme actual[cite: 6] asignando una **escala de color degradada distinta** para cada una de las 4 categorías de análisis:
     - **ENDIREH (Violencia contra la Mujer):** Escala degradada en **Morado** (`#3A1859` $\rightarrow$ `#9C27B0`).
     - **ENSU (Percepción de Inseguridad):** Escala degradada en **Rosa 8M** (`#880E4F` $\rightarrow$ `#F06292`).
     - **ENUT (Uso del Tiempo y Cuidados):** Escala degradada en **Verde** (`#145A3E` $\rightarrow$ `#4CAF50`).
     - **EDR (Estadísticas de Defunciones):** Escala degradada en **Magenta / Ciruela** (`#4A148C` $\rightarrow$ `#CE93D8`).

---

## Fase 4: Verificación y Criterios de Aceptación

- [ ] **No regresión:** Verificar que las pestañas existentes, filtros, tablas, botón de contraste, zoom de texto, modal de privacidad y enlace a Lineamientos de Taxatividad UNAM sigan operando sin errores de consola[cite: 4, 5, 7].
- [ ] **Gráficas regeneradas:** Ejecutar el script de Python actualizado, confirmar que las nuevas imágenes `.png` muestren porcentajes enteros calculados por método numérico (Bisección/Newton), nombres de estados en lugar de IDs, etiquetas cortas completas sin recortes y una paleta de color distinta por categoría[cite: 6].
- [ ] **Validación visual:** Comprobar en vista de escritorio y móvil que la paleta rosa/verde/morado, el nuevo logo de Fundación UNAM, la frase del 8M, el correo `424096368.acatlan.unam.mx` y la sección **Sobre el Autor** (`Santiago González Chávez` + link a `@SantiagoGlezCh7`) se visualicen correctamente.
