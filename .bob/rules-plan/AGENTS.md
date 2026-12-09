# AGENTS.md — Restricciones arquitectónicas (Plan mode)

## Decisiones de diseño no obvias

- **Pipeline lineal sin paralelismo**: la validación geográfica es secuencial por diseño (1 request HTTP por indicador). Paralelizar con `ThreadPoolExecutor` es viable pero no está implementado — considerar el rate limit de la API INEGI antes de hacerlo.
- **Sin base de datos**: el estado del catálogo se mantiene solo en `data/mapa_indicadores.json` — no hay caché, no hay persistencia incremental.
- **El filtrado es por descripción, no por jerarquía**: la API BISE expone jerarquías temáticas pero el script filtra por texto libre en el nombre del indicador. Cambiar a filtrado jerárquico requeriría entender la estructura de árbol de BIE.
- **Categorías = dict Python mutable**: las 4 categorías y sus patrones viven directamente en `CATEGORIAS` en el script — no hay archivo de configuración separado. Esto es intencional para simplicidad.
- **Acoplamiento `get_catalog` ↔ columnas detectadas dinámicamente**: si la API cambia el nombre de sus columnas, la detección dinámica en `main()` puede fallar silenciosamente eligiendo la columna equivocada. Punto frágil a monitorear.
- **Sin tests automatizados**: no existe framework de testing. La validación es manual mediante inspección del JSON de salida.

