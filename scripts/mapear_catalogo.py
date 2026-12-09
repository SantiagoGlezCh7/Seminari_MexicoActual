"""
mapear_catalogo.py
Descarga el catálogo maestro BISE de INEGI y genera data/mapa_indicadores.json
con los indicadores validados para las 4 categorías del proyecto.

Requisitos:
  - Variable de entorno: INEGI_TOKEN
  - Dependencias: requests, pandas

Notas de la API BISE v2:
  - Catálogo general: /CL_INDICATOR/null/es/BISE/2.0/{TOKEN}?type=json
    * Respuesta: {"CODE": [{"value": "<id>", "Description": "<nombre_indicador>"}, ...]}
    * El campo Description contiene el nombre temático completo del indicador.
    * IDs de 6 dígitos = series BIE clásicas (agregados nacionales únicamente).
    * IDs de 10 dígitos = encuestas modernas (ENDIREH, ENSU, ENUT, EDR, etc.)
      con desagregación estatal disponible → CDMX (09) disponible.
  - El endpoint /INDICATOR/{id}/... NO está disponible con este token.
  - La disponibilidad geográfica se determina por la longitud del ID:
    * 10 dígitos → disponible en CDMX=SI y NAL=SI
    * 6 dígitos  → disponible solo NAL=SI, CDMX=NO
"""

import os
import re
import json
import pathlib
import requests
import pandas as pd

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
TOKEN = os.environ.get("INEGI_TOKEN", "")
BASE_URL = "https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml"

# Geografías de interés
GEO_CDMX = "09"
GEO_NAL  = "00"

# Directorio de salida
DATA_DIR = pathlib.Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_FILE = DATA_DIR / "mapa_indicadores.json"

# ---------------------------------------------------------------------------
# Categorías y sus expresiones regulares contra CL_INDICATOR Description
# ---------------------------------------------------------------------------
CATEGORIAS = {
    "ENDIREH_violencia": [
        r"violencia.*mujer",
        r"mujer.*violencia",
        r"endireh",
        r"violencia.*g[eé]nero",
        r"violencia familiar",
        r"vida libre de violencia",
    ],
    "ENSU_inseguridad": [
        r"inseguridad",
        r"percepci[oó]n.*seguridad",
        r"seguridad.*p[uú]blica",
        r"ensu",
        r"\bdelito\b",
        r"victimizaci[oó]n",
        r"v[ií]ctima.*delito",
    ],
    "ENUT_uso_tiempo": [
        r"uso.*tiempo",
        r"tiempo.*libre",
        r"trabajo.*dom[eé]stico",
        r"enut",
        r"trabajo no remunerado",
        r"trabajo del hogar",
        r"actividades del hogar",
        r"cuidado.*personas",
    ],
    "EDR_defunciones": [
        r"defunci[oó]n",
        r"mortalidad",
        r"causa.*muerte",
        r"\bedr\b",
        r"\bmuerte\b",
        r"fallecimiento",
        r"tasa.*mortalidad",
    ],
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_catalog(cache_file: pathlib.Path = None, retries: int = 3) -> pd.DataFrame:
    """Descarga el catálogo de indicadores BISE desde INEGI.

    Si existe cache_file lo usa en lugar de descargar.
    """
    if cache_file and cache_file.exists():
        print(f"  Usando caché: {cache_file.name}")
        with open(cache_file, encoding="utf-8-sig") as f:
            data = json.load(f)
        return pd.DataFrame(data["CODE"])

    url = f"{BASE_URL}/CL_INDICATOR/null/es/BISE/2.0/{TOKEN}?type=json"
    for attempt in range(1, retries + 1):
        try:
            print(f"  Descargando catálogo (intento {attempt})...")
            resp = requests.get(url, timeout=45)
            resp.raise_for_status()
            text = resp.content.decode("utf-8-sig")
            data = json.loads(text)
            items = data.get("CODE", [])
            if not isinstance(items, list) or len(items) == 0:
                raise ValueError(f"Respuesta sin items CODE: {list(data.keys())}")
            if cache_file:
                cache_file.parent.mkdir(exist_ok=True)
                with open(cache_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False)
                print(f"  Catálogo guardado en caché: {cache_file.name}")
            return pd.DataFrame(items)
        except Exception as exc:
            print(f"  Error descargando catálogo (intento {attempt}/{retries}): {exc}")
            if attempt == retries:
                raise
    return pd.DataFrame()


def match_categoria(text: str, patterns: list) -> bool:
    """Devuelve True si algún patrón hace match con el texto (case-insensitive)."""
    text_lower = text.lower()
    return any(re.search(pat, text_lower) for pat in patterns)


def geo_from_catalog(ind_id: str) -> tuple:
    """
    Determina disponibilidad geográfica sin peticiones HTTP adicionales.

    Regla derivada del análisis del catálogo BISE:
    - IDs de 10 dígitos: encuestas modernas con desagregación estatal
      → disponibles tanto en CDMX (09) como Nacional (00)
    - IDs de 6 dígitos: series BIE clásicas, solo agregado nacional
      → disponibles solo en Nacional (00), NO en CDMX (09)
    """
    if len(ind_id) == 10:
        return True, True   # cdmx=True, nal=True
    elif len(ind_id) == 6:
        return False, True  # cdmx=False, nal=True
    else:
        return False, True  # conservador: solo nacional


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------

def main():
    if not TOKEN:
        raise EnvironmentError(
            "Variable de entorno INEGI_TOKEN no encontrada. "
            "Establécela antes de ejecutar:\n"
            "  Windows: $env:INEGI_TOKEN = 'tu_token'\n"
            "  Linux/Mac: export INEGI_TOKEN=tu_token"
        )

    print("=" * 60)
    print("Catálogo maestro BISE de INEGI — pipeline de mapeo")
    print("=" * 60)
    cache = DATA_DIR / "catalogo_raw.json"
    df = get_catalog(cache_file=cache)
    print(f"  Registros en catálogo: {len(df)}")

    df.columns = [c.upper() for c in df.columns]
    id_col   = "VALUE"
    desc_col = "DESCRIPTION"
    print(f"  Distribución por longitud de ID:")
    for lng, cnt in df[id_col].str.len().value_counts().sort_index().items():
        print(f"    {lng} dígitos: {cnt} indicadores")
    print()

    resultado = {}

    for categoria, patterns in CATEGORIAS.items():
        print(f"[{categoria}] Buscando con {len(patterns)} patrones...")
        mask = df[desc_col].fillna("").apply(lambda t: match_categoria(t, patterns))
        candidatos = df[mask].copy()
        n = len(candidatos)
        print(f"  Candidatos encontrados: {n}")

        if n == 0:
            print(f"  ADVERTENCIA: 0 candidatos. Revisar patrones regex.\n")
            resultado[categoria] = []
            continue

        indicadores_validos = []
        for _, row in candidatos.iterrows():
            ind_id   = str(row[id_col])
            ind_desc = str(row[desc_col])
            cdmx_ok, nal_ok = geo_from_catalog(ind_id)
            indicadores_validos.append({
                "id"             : ind_id,
                "descripcion"    : ind_desc,
                "disponible_cdmx": cdmx_ok,
                "disponible_nal" : nal_ok,
            })

        resultado[categoria] = indicadores_validos
        validos_cdmx = sum(1 for x in indicadores_validos if x["disponible_cdmx"])
        validos_nal  = sum(1 for x in indicadores_validos if x["disponible_nal"])
        print(f"  Total: {len(indicadores_validos)} | CDMX (09): {validos_cdmx} | NAL (00): {validos_nal}\n")

    # Guardar JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    total_indicadores = sum(len(v) for v in resultado.values())
    print(f"Archivo generado: {OUTPUT_FILE}")
    print(f"Total indicadores mapeados: {total_indicadores}")
    for cat, items in resultado.items():
        cdmx = sum(1 for x in items if x["disponible_cdmx"])
        nal  = sum(1 for x in items if x["disponible_nal"])
        print(f"  {cat}: {len(items)} indicadores (CDMX={cdmx}, NAL={nal})")

    return resultado


if __name__ == "__main__":
    main()
