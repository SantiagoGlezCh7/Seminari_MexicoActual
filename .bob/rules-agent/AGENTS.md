# AGENTS.md — Reglas de codificación (Agent mode)

## Convenciones no obvias del proyecto

- **Sin `requirements.txt`**: instalar dependencias manualmente con `pip install requests pandas`. No crear el archivo automáticamente.
- **Variable de entorno crítica**: el script falla con `EnvironmentError` explícito si `INEGI_TOKEN` no está exportado — verificar antes de diagnosticar otros errores.
- **Detección dinámica de columnas**: el script detecta automáticamente las columnas de ID y descripción del DataFrame BISE; no hardcodear nombres de columnas.
- **Regex en minúsculas**: los patrones de `CATEGORIAS` se aplican contra `text.lower()` — no incluir mayúsculas en los patrones.
- **JSON output**: siempre usar `ensure_ascii=False` al escribir el archivo de salida para preservar caracteres del español.
- **Geografías como strings**: `GEO_CDMX = "09"` y `GEO_NAL = "00"` son strings, no enteros — la URL los concatena con prefijo `"0"` extra.
- **`data/` se crea automáticamente**: `DATA_DIR.mkdir(exist_ok=True)` — no crear el directorio manualmente.
- **Ajuste de regex sin romper el flujo**: al ampliar patrones del Paso 4, editar solo el dict `CATEGORIAS` en `scripts/mapear_catalogo.py` — no hay config externa.
