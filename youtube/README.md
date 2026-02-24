# Módulo YouTube - Documentación

Librería modular para la extracción, transcripción y análisis de contenido de YouTube.

## 📋 Índice

- [Características](#características)
- [Arquitectura](#arquitectura)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso](#uso)
  - [Modo Producción](#modo-producción)
  - [Modo Ligero](#modo-ligero)
- [API de la Librería](#api-de-la-librería)
- [Formato de CSVs](#formato-de-csvs)
- [Sistema de Checkpoints](#sistema-de-checkpoints)
- [Scripts Originales](#scripts-originales)
- [Troubleshooting](#troubleshooting)

## 🚀 Características

- **Modo Producción**: Pipeline completo desde canales con filtrado por fechas
- **Modo Ligero**: Transcripción directa de CSV con URLs de videos
- **Sistema de Checkpoints**: Reanuda automáticamente transcripciones fallidas
- **Análisis con IA**: Extrae temas automáticamente usando OpenAI
- **Modular**: Diseñado como librería reutilizable

## 🏗️ Arquitectura

```
youtube/
├── youtube_transcript_lib/    # Librería principal
│   ├── core/                 # Módulos core
│   │   ├── extractor.py      # Extracción de videos
│   │   ├── enricher.py       # Enriquecimiento de fechas
│   │   ├── transcriber.py    # Transcripción de videos
│   │   ├── consolidator.py   # Consolidación de resultados
│   │   └── topics_extractor.py # Extracción de temas
│   ├── utils/                # Utilidades
│   │   ├── checkpoint.py     # Sistema de checkpoints
│   │   └── helpers.py        # Funciones auxiliares
│   ├── pipeline.py           # Clase principal
│   ├── config.py             # Configuración
│   └── requirements.txt
├── README.md                  # Documentación del módulo
├── example_usage.py          # Ejemplo de uso
├── lista_canales.csv         # Ejemplo de canales
├── requirements.txt          # Dependencias
└── .env.example              # Plantilla de configuración
```

## 📦 Instalación

### Dependencias

```bash
pip install -r requirements.txt
pip install -r youtube_transcript_lib/requirements.txt
```

### Configuración de Cookies

1. Instalar extensión "Get cookies.txt LOCALLY" en Chrome/Firefox
2. Iniciar sesión en YouTube
3. Exportar cookies y guardar como `cookies.txt` en la raíz

### API Keys

**YouTube Data API v3** (opcional en modo ligero):
1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear proyecto
3. Habilitar "YouTube Data API v3"
4. Crear credenciales (API Key)

**OpenAI API** (para extracción de temas):
1. Ir a [OpenAI Platform](https://platform.openai.com/)
2. Crear API Key

## ⚙️ Configuración

### Variables de Entorno (.env)

```env
YOUTUBE_API_KEY=tu_api_key_aqui
COOKIES_FILE=cookies.txt
FECHA_INICIO=2026-02-09
FECHA_FIN=
MAX_VIDEOS_POR_CANAL=300
```

### Configuración Personalizada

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

## 📚 Uso

### Modo Producción

Pipeline completo: extracción desde canales, filtrado por fecha y transcripción.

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

### Modo Ligero

Transcripción directa de CSV con URLs de videos.

```python
from youtube_transcript_lib import Pipeline

pipeline = Pipeline(
    cookies_file="cookies.txt",
    output_dir="output"
)

# CSV debe tener columna LINK
pipeline.run(csv="videos.csv")
```

## 🔧 API de la Librería

### `Pipeline.__init__(api_key, openai_api_key, openai_model, cookies_file, output_dir)`

Inicializa el pipeline.

**Parámetros:**
- `api_key` (str): API Key de YouTube Data API
- `openai_api_key` (str): API Key de OpenAI
- `openai_model` (str): Modelo de OpenAI (default: "gpt-4o-mini")
- `cookies_file` (str): Ruta al archivo de cookies
- `output_dir` (str): Directorio de salida (default: "output")

### `Pipeline.run(canales=None, csv=None, fecha_inicio=None, fecha_fin=None)`

Ejecuta el pipeline.

**Parámetros:**
- `canales` (str): Ruta al CSV de canales → Modo Producción
- `csv` (str): Ruta al CSV de videos → Modo Ligero
- `fecha_inicio` (str): Fecha de inicio en formato YYYY-MM-DD
- `fecha_fin` (str): Fecha fin en formato YYYY-MM-DD

**Retorna:** Ruta al archivo final generado

### `Pipeline.extract_topics(input_csv, output_jsonl, output_csv)`

Extrae temas de transcripciones usando IA.

**Parámetros:**
- `input_csv` (str): CSV con transcripciones
- `output_jsonl` (str): Archivo JSONL de salida
- `output_csv` (str): Archivo CSV de salida

**Retorna:** Ruta al archivo CSV generado

## 📄 Formato de CSVs

### CSV de Canales (Modo Producción)

| Medio | Canal de YouTube | Enlace |
|-------|------------------|--------|
| El Comercio | @ElComercio | https://www.youtube.com/@ElComercio |

- **Medio**: Nombre del medio/medio de comunicación
- **Canal de YouTube**: Handle del canal (@Canal)
- **Enlace**: URL del canal

### CSV de Videos (Modo Ligero)

| LINK | CANAL | TITULO | FECHA |
|------|-------|--------|-------|
| https://youtube.com/watch?v=abc123 | Canal X | Título del video | 2026-02-01 10:00:00 |

- **LINK**: ✅ Obligatoria - URL del video
- **CANAL**: Opcional - Nombre del canal
- **TITULO**: Opcional - Título del video
- **FECHA**: Opcional - Si no viene, no filtra

## 💾 Sistema de Checkpoints

El pipeline guarda el estado de cada video para poder reanudar:

```json
{
  "video_id": {
    "video_id": "abc123",
    "status": "success",
    "timestamp": "2026-02-24T10:30:00",
    "transcript": "Texto de la transcripción...",
    "error": null,
    "retries": 0
  }
}
```

**Estados posibles:**
- `success`: Transcripción obtenida correctamente
- `no_transcript`: Video sin subtítulos disponibles
- `failed`: Error al descargar
- `blocked`: Bloqueado por YouTube

**Estructura de checkpoints:**
```
output/checkpoints/
├── 2026-02-01.json           # Checkpoint principal
└── failed/
    └── 2026-02-01_failed.json # Videos fallidos
```

**Reanudación automática:**
```python
# Vuelve a ejecutar el pipeline, automáticamente salta videos ya procesados
pipeline.run(canales="lista_canales.csv", fecha_inicio="2026-02-01")
```

## 🐛 Troubleshooting

### Error de cookies

```
ERROR DE COOKIES: Verifica tu archivo cookies.txt
```

**Solución:** Re-exportar cookies desde el navegador asegurando estar logueado en YouTube.

### Timeout en transcripción

**Solución:** Aumentar el timeout en la configuración:

```python
config.TRANSCRIPTION_TIMEOUT = 120
```

### API quota exceeded

**Solución:** La API de YouTube tiene límite de 10,000 unidades/día. Esperar 24h o crear otro proyecto en Google Cloud.

### No se encontraron subtítulos

**Solución:** El video no tiene subtítulos en los idiomas configurados. Cambiar `IDIOMAS_SUBTITULOS` en la configuración.

### Error: ModuleNotFoundError

**Solución:** Instalar las dependencias faltantes:

```bash
pip install -r youtube_transcript_lib/requirements.txt
```

## 📦 Estructura de Salidas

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

## 🎯 Uso en Arquitectura Modular

```python
from pathlib import Path
from youtube.youtube_transcript_lib import Pipeline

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
