# Skill: inegi-catalog-mapper

## Propósito
Descargar el catálogo maestro BISE de INEGI, filtrar indicadores por 4 categorías temáticas y verificar su disponibilidad geográfica para CDMX (`09`) y Nacional (`00`).

## Protocolo de ejecución

### 1. Verificar entorno
```bash
python -c "import requests, pandas; print('Dependencias OK')"
python -c "import os; print(os.environ.get('INEGI_TOKEN', 'ERROR: token no encontrado'))"
```
Si alguno falla: instalar dependencias con `pip install requests pandas` y/o exportar el token.

### 2. Ejecutar el pipeline
```bash
python scripts/mapear_catalogo.py
```
Genera `data/mapa_indicadores.json` con estructura:
```json
{
  "ENDIREH_violencia": [
    {"id": "...", "descripcion": "...", "disponible_cdmx": true, "disponible_nal": true}
  ],
  ...
}
```

### 3. Leer y presentar resultados
Leer `data/mapa_indicadores.json` y mostrar una tabla por categoría con columnas:
`id | descripcion | CDMX (09) | Nacional (00)`

### 4. Si una categoría devuelve 0 resultados
Ajustar `CATEGORIAS` en `scripts/mapear_catalogo.py`:
- Agregar patrones más amplios (ej. término raíz sin acentos)
- Incluir desagregaciones: `mujeres`, `hombres`, `sexo`, `femenino`, `masculino`
- Volver a ejecutar el script

## Patrones de búsqueda actuales

```python
CATEGORIAS = {
    "ENDIREH_violencia" : [r"violencia.*mujer", r"mujer.*violencia", r"endireh", r"violencia.*g[eé]nero"],
    "ENSU_inseguridad"  : [r"inseguridad", r"percepci[oó]n.*seguridad", r"seguridad.*p[uú]blica", r"ensu", r"delito"],
    "ENUT_uso_tiempo"   : [r"uso.*tiempo", r"tiempo.*libre", r"trabajo.*dom[eé]stico", r"enut", r"trabajo no remunerado"],
    "EDR_defunciones"   : [r"defunci[oó]n", r"mortalidad", r"causa.*muerte", r"edr", r"muerte"],
}
```

## Estrategia de ampliación de regex (Paso 4)

| Categoría            | Términos adicionales sugeridos                           |
|----------------------|----------------------------------------------------------|
| `ENDIREH_violencia`  | `violencia`, `agresion`, `maltrato`, `abuso`             |
| `ENSU_inseguridad`   | `crimen`, `robo`, `victimizacion`, `seguridad`           |
| `ENUT_uso_tiempo`    | `tiempo`, `hogar`, `cuidado`, `actividad`                |
| `EDR_defunciones`    | `defun`, `morbilidad`, `fallecimiento`, `nacimiento`     |

## Notas técnicas
- La API BISE requiere el token en el query param `?type=json&token=<TOKEN>`.
- El endpoint de catálogo es `/CL_INDICATOR/es/BIE/2.0/`.
- La verificación de disponibilidad geográfica es costosa (1 request HTTP por indicador candidato).
- Para acelerar la validación en conjuntos grandes, considerar paralelizar con `concurrent.futures.ThreadPoolExecutor`.
