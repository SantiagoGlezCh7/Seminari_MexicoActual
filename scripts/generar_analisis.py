"""Genera data/analisis_inegi.json a partir de data/mapa_indicadores.json"""
import json, datetime

META_CATS = {
    "ENDIREH_violencia": {
        "nombre": "ENDIREH — Violencia contra la Mujer",
        "descripcion": "Encuesta Nacional sobre la Dinámica de las Relaciones en los Hogares. Mide la prevalencia y modalidades de violencia contra mujeres de 15 años y más.",
    },
    "ENSU_inseguridad": {
        "nombre": "ENSU — Percepción de Inseguridad",
        "descripcion": "Encuesta Nacional de Seguridad Pública Urbana. Mide la percepción de inseguridad, victimización y cambios de comportamiento de la población adulta.",
    },
    "ENUT_uso_tiempo": {
        "nombre": "ENUT — Uso del Tiempo",
        "descripcion": "Encuesta Nacional sobre el Uso del Tiempo. Mide el tiempo dedicado al trabajo doméstico no remunerado, cuidado de personas y actividades del hogar.",
    },
    "EDR_defunciones": {
        "nombre": "EDR — Estadísticas de Defunciones",
        "descripcion": "Estadísticas de Defunciones Registradas. Incluye causas de muerte, mortalidad por grupo de edad y distribución geográfica a nivel estatal.",
    },
}

with open("data/mapa_indicadores.json", encoding="utf-8") as f:
    mapa = json.load(f)

categorias = {}
for clave, indicadores in mapa.items():
    total = len(indicadores)
    cdmx  = sum(1 for x in indicadores if x.get("disponible_cdmx"))
    nal   = sum(1 for x in indicadores if x.get("disponible_nal"))
    meta  = META_CATS.get(clave, {"nombre": clave, "descripcion": ""})
    categorias[clave] = {
        "nombre"          : meta["nombre"],
        "descripcion"     : meta["descripcion"],
        "total"           : total,
        "disponibles_cdmx": cdmx,
        "disponibles_nal" : nal,
        "indicadores"     : indicadores[:50],
    }

salida = {
    "meta": {
        "generado"   : str(datetime.date.today()),
        "fuente"     : "INEGI BISE API v2",
        "descripcion": "Indicadores sociales seleccionados para el Seminario México Actual, UNAM. Pipeline: scripts/mapear_catalogo.py",
        "token_usado": "[TU API INEGI]",
    },
    "categorias": categorias,
}

with open("data/analisis_inegi.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=2)

print("OK — data/analisis_inegi.json generado")
for k, v in categorias.items():
    n = len(v["indicadores"])
    print(f"  {k}: total={v['total']}, CDMX={v['disponibles_cdmx']}, NAL={v['disponibles_nal']}, en_json={n}")
