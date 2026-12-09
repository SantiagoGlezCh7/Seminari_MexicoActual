# AGENTS.md — Contexto de documentación (Ask mode)

## Organización no obvia del proyecto

- **`scripts/mapear_catalogo.py`** es el único script ejecutable — toda la lógica de descarga, filtrado y validación vive aquí.
- **`data/`** no existe en el repositorio — se crea en tiempo de ejecución. No buscar archivos en esa ruta antes de ejecutar el script.
- **`.bob/skills/inegi-catalog-mapper/skills.md`** contiene el protocolo operativo completo del agente para este proyecto (pasos, estrategia de regex, notas técnicas API).
- **La API BISE de INEGI** no tiene documentación oficial en español fácilmente indexable — el endpoint `/CL_INDICATOR/es/BIE/2.0/` fue determinado empíricamente.
- **`INEGI_TOKEN`** es un token personal obtenido en https://www.inegi.org.mx/app/developer/ — no es una API key corporativa ni un JWT.
