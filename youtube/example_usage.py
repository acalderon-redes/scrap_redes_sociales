"""
Ejemplo de uso de la librería youtube_transcript_lib
Este ejemplo muestra cómo usar la librería desde el módulo youtube
"""

# Opción 1: Importar desde el módulo youtube (cuando se usa en redes_sociales)
from youtube.youtube_transcript_lib import Pipeline

# Opción 2: Importar directamente (si solo se usa el módulo youtube)
# from youtube_transcript_lib import Pipeline

# Configurar API keys (pueden venir de variables de entorno)
YOUTUBE_API_KEY = "TU_YOUTUBE_API_KEY"
OPENAI_API_KEY = "TU_OPENAI_API_KEY"
COOKIES_FILE = "cookies.txt"

# Crear instancia del pipeline
pipeline = Pipeline(
    api_key=YOUTUBE_API_KEY,
    openai_api_key=OPENAI_API_KEY,
    cookies_file=COOKIES_FILE,
    output_dir="output",
)

# ============================================================
# MODO PRODUCCIÓN: Pipeline completo desde canales
# ============================================================

# Ejecutar pipeline completo
final_file = pipeline.run(canales="lista_canales.csv", fecha_inicio="2026-02-01")

# Extraer temas de las transcripciones usando IA
topics_file = pipeline.extract_topics(
    input_csv=final_file, output_csv="output/consolidated/topics.csv"
)

# ============================================================
# MODO LIGERO: Transcribir CSV directo
# ============================================================

# Crear instancia para modo ligero (no requiere API key de YouTube)
pipeline_light = Pipeline(cookies_file=COOKIES_FILE, output_dir="output")

# Transcribir videos desde CSV directo
# El CSV debe tener la columna LINK obligatoria
# Columnas opcionales: CANAL, TITULO, FECHA
final_file_light = pipeline_light.run(csv="videos.csv")

# Extraer temas del resultado
topics_file_light = pipeline_light.extract_topics(
    input_csv=final_file_light, output_csv="output/consolidated/topics_light.csv"
)

print("\n✅ Ejecución completada!")
