import json

with open('data/mapa_indicadores.json', encoding='utf-8') as f:
    data = json.load(f)

for cat, items in data.items():
    print(f'=== {cat} ({len(items)} indicadores) ===')
    for x in items:
        cdmx = 'SI' if x['disponible_cdmx'] else 'NO'
        nal  = 'SI' if x['disponible_nal']  else 'NO'
        desc = x['descripcion'][:95]
        print(f'  {x["id"]} | CDMX={cdmx} | NAL={nal} | {desc}')
    print()
