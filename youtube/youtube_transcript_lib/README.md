# YouTube Transcript Lib

Librería modular para extraer videos de YouTube, obtener transcripciones y analizar temas con IA.

## Instalación

### Opción 1: Copiar carpeta (recomendado para uso local)

```bash
# Copiar la carpeta youtube_transcript_lib/ a tu proyecto
tu_proyecto/
├── youtube_transcript_lib/    (copias la carpeta aquí)
└── main.py
```

### Opción 2: Importar desde ruta

```python
import sys
sys.path.append('/ruta/a/youtube_transcript_lib')
from youtube_transcript_lib import Pipeline
```

## Requisitos

- Python 3.10+
- yt-dlp instalado: `pip install yt-dlp`
- Cookies de YouTube exportadas en `cookies.txt`
- API Key de YouTube Data API v3 (opcional en modo ligero)
- API Key de OpenAI (para extraer temas)

## Uso

### Modo Producción (Pipeline Completo)

```python
from youtube_transcript_lib import Pipeline

pipeline = Pipeline(
    api_key="TU_YOUTUBE_API_KEY",
    openai_api_key="TU_OPENAI_API_KEY",
    cookies_file="cookies.txt",
    output_dir="output"
)

# Ejecutar pipeline completo
final_file = pipeline.run(
    canales="lista_canales.csv",
    fecha_inicio="2026-02-01"
)

# Extraer temas con IA
pipeline.extract_topics(
    input_csv=final_file,
    output_csv="output/consolidated/topics.csv"
)
```

**Formato del CSV de canales:**

| Medio | Canal de YouTube | Enlace |
|-------|------------------|--------|
| El Comercio | @ElComercio | https://www.youtube.com/@ElComercio |

### Modo Ligero (CSV Directo)

```python
from youtube_transcript_lib import Pipeline

pipeline = Pipeline(
    cookies_file="cookies.txt",
    output_dir="output"
)

# Transcribir videos desde CSV directo
pipeline.run(csv="videos.csv")
```

**Formato del CSV de videos:**

| LINK | CANAL | TITULO | FECHA |
|------|-------|--------|-------|
| https://youtube.com/watch?v=abc123 | Canal X | Título del video | 2026-02-01 10:00:00 |

- **LINK**: Obligatoria
- **CANAL**: Opcional (si no viene, usa la URL)
- **TITULO**: Opcional
- **FECHA**: Opcional (si no viene, no filtra)

## API de la Clase Pipeline

### `__init__(api_key, openai_api_key, openai_model, cookies_file, output_dir)`

Inicializa el pipeline con las credenciales y configuración.

### `run(canales=None, csv=None, fecha_inicio=None, fecha_fin=None)`

Ejecuta el pipeline detectando automáticamente el modo:
- Si `canales` es provisto → Modo Producción
- Si `csv` es provisto → Modo Ligero

### `extract_topics(input_csv, output_jsonl, output_csv)`

Extrae temas de transcripciones usando OpenAI.

## Estructura de Salidas

```
output/
├── raw/                    # JSONL temporales de extracción
├── transcriptions/         # CSVs con transcripciones
│   ├── transcribed.csv
│   └── transcribed_2026-02-24.csv
├── consolidated/           # CSVs finales
│   ├── yt_scrap_2026-02-01_2026-02-24.csv
│   ├── yt_scrap_2026-02-01_2026-02-24_full.csv
│   ├── topics.jsonl
│   └── topics.csv
└── checkpoints/            # Checkpoints de reanudación
    ├── 2026-02-01.json
    └── failed/
        └── 2026-02-01_failed.json
```

## Uso en Arquitectura Modular

```python
from pathlib import Path
from youtube_transcript_lib import Pipeline

class VideoProcessor:
    def __init__(self, config):
        self.pipeline = Pipeline(
            api_key=config.youtube_api_key,
            cookies_file=config.cookies_file,
            output_dir=str(config.output_dir)
        )
    
    def process_channels(self, channels_file, start_date):
        return self.pipeline.run(
            canales=channels_file,
            fecha_inicio=start_date
        )
    
    def process_videos(self, videos_file):
        return self.pipeline.run(csv=videos_file)
    
    def extract_topics(self, csv_file):
        return self.pipeline.extract_topics(input_csv=csv_file)
```

## Configuración

Todas las configuraciones se pueden personalizar:

```python
from youtube_transcript_lib import Config

config = Config(
    YOUTUBE_API_KEY="...",
    OPENAI_API_KEY="...",
    OPENAI_MODEL="gpt-4o-mini",
    COOKIES_FILE="cookies.txt",
    MAX_VIDEOS_POR_CANAL=100,
    IDIOMAS_SUBTITULOS=["es", "es-orig", "es-419"],
    output_dir="output"
)
```

## Sistema de Checkpoints

El pipeline guarda el estado de cada video para poder reanudar:

- **success**: Transcripción obtenida correctamente
- **no_transcript**: Video sin subtítulos disponibles
- **failed**: Error al descargar
- **blocked**: Bloqueado por YouTube

Para reintentar videos fallidos, simplemente vuelve a ejecutar el pipeline.
