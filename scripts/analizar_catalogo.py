"""
Analisis profundo del catalogo BISE para entender estructura de IDs y geos.
Busca patrones en los IDs que indiquen desagregacion geografica.
"""
import json, re
from collections import Counter

with open('data/catalogo_raw.json', encoding='utf-8-sig') as f:
    data = json.load(f)

items = data['CODE']

# Los IDs de ENDIREH encontrados (con nombre confirmado de violencia)
endireh_ids = [
    "6200029388","6200029413","6200029585","6200029754","6200031390","6200031417",
    "6200031429","6200031439","6200031504","6200031536","6200031547","6200031549",
    "6200031600","6200031640","6200031643","6200031729","6200031800","6200031863",
    "6200031876","6200031892","6200032449","6200032468","6200032510","6200032570",
    "6200032671","6200032701","6200032736","6200032770","6200032823","6200032824",
    "6200032882","6200032983","6200033065","6200033079","6200033101","6200033163",
    "6200105325","6200105326","6200105337","6200105366","6200105367","6200105375",
    "6200105392","6200105400","6200105745"
]

# Ver si existen variantes de estos IDs en el catalogo (ej. con sufijo de geo)
id_set = {x['value'] for x in items}
print("=== Verificando si los IDs ENDIREH estan en el catalogo ===")
for eid in endireh_ids[:5]:
    print(f"  {eid}: {'SI' if eid in id_set else 'NO'}")

# Buscar IDs que comiencen igual que los ENDIREH (posibles variantes geograficas)
print("\n=== IDs que empiezan con 620002938 (variantes de 6200029388) ===")
prefijo = "620002938"
variantes = [x for x in items if x['value'].startswith(prefijo)]
for v in variantes:
    print(f"  {v['value']} | {v['Description']}")

# Buscar si hay entradas con 09 en la descripcion (Ciudad de Mexico)
print("\n=== Entries con '09' o 'Ciudad de Mexico' o 'CDMX' en Description ===")
cdmx_items = [x for x in items if '09' in x['Description'] or 
              'Ciudad de M' in x['Description'] or 'CDMX' in x['Description']]
print(f"  Total: {len(cdmx_items)}")
for x in cdmx_items[:10]:
    print(f"  {x['value']} | {x['Description']}")

# Revisar los primeros 10 IDs del catalogo y sus longitudes para ver patrones
print("\n=== Primeros 50 IDs del catalogo (longitud y valor) ===")
lengths = Counter(len(x['value']) for x in items)
print("Distribucion por longitud de ID:", dict(sorted(lengths.items())))
