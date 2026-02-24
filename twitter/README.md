# Módulo Twitter - Documentación

Librería para extraer tweets de usuarios utilizando la API de TwitterAPI.io.

## 📋 Índice

- [Características](#características)
- [Arquitectura](#arquitectura)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso](#uso)
- [API de la Librería](#api-de-la-librería)
- [Formato de Salida](#formato-de-salida)
- [Troubleshooting](#troubleshooting)

## 🚀 Características

- Extracción de tweets de cualquier usuario
- Soporte para paginación con cursor
- Exportación a formato JSONL
- Manejo de errores y timeouts
- Compatible con TwitterAPI.io

## 🏗️ Arquitectura

```
twitter/
├── main.py                  # Script principal
├── twt_scraper.py          # Scraper de Twitter
├── requirements.txt        # Dependencias
└── .env.example            # Plantilla de configuración
```

## 📦 Instalación

```bash
pip install -r requirements.txt
```

### Dependencias

- `requests>=2.31.0` - Cliente HTTP
- `python-dotenv>=1.0.0` - Variables de entorno

## ⚙️ Configuración

### Obtener API Key

1. Ir a [TwitterAPI.io](https://twitterapi.io/)
2. Crear cuenta y obtener API Key gratuita
3. Copiar la API Key

### Configurar Variables de Entorno

1. Copiar el archivo de ejemplo:
```bash
cp .env.example .env
```

2. Editar `.env` con tus credenciales:
```env
TWITTER_API_KEY=tu_api_key_aqui
TWITTER_USER=EdgardReymundo
TWITTER_COUNT=100
```

## 📚 Uso

### Uso Básico

```bash
python main.py
```

Esto:
- Lee la configuración de `.env`
- Extrae los últimos 100 tweets del usuario configurado
- Guarda los tweets en formato JSONL

### Uso Programático

```python
from twt_scraper import TwtScraper

# Inicializar el scraper
scraper = TwtScraper(api_key="TU_API_KEY")

# Extraer tweets
tweets = scraper.obtener_tweets(usuario="usuario", cantidad=100)

# Guardar en JSONL
scraper.guardar_jsonl(tweets=tweets, nombre_archivo="output.jsonl")
```

## 🔧 API de la Librería

### `TwtScraper.__init__(api_key: str)`

Inicializa el scraper con la API key.

**Parámetros:**
- `api_key` (str): API Key de TwitterAPI.io

**Excepciones:**
- `ValueError`: Si la API key está vacía

### `TwtScraper.obtener_tweets(usuario: str, cantidad: int = 100) -> List[Dict]`

Extrae tweets de un usuario especificado.

**Parámetros:**
- `usuario` (str): Nombre de usuario de Twitter (sin @)
- `cantidad` (int): Cantidad de tweets a extraer (default: 100)

**Retorna:** Lista de diccionarios con los tweets

**Excepciones:**
- `ValueError`: Si el usuario o cantidad son inválidos

### `TwtScraper.guardar_jsonl(tweets: List[Dict], nombre_archivo: str) -> None`

Guarda tweets en formato JSONL.

**Parámetros:**
- `tweets` (List[Dict]): Lista de tweets
- `nombre_archivo` (str): Nombre del archivo de salida

## 📄 Formato de Salida

El scraper genera archivos en formato JSONL (JSON Lines), donde cada línea es un objeto JSON válido:

```jsonl
{"id": "1234567890", "text": "Contenido del tweet...", "created_at": "2024-02-24T10:30:00.000Z", ...}
{"id": "0987654321", "text": "Otro tweet...", "created_at": "2024-02-24T09:15:00.000Z", ...}
```

Cada tweet contiene los campos retornados por TwitterAPI.io, típicamente:

- `id`: ID del tweet
- `text`: Contenido del tweet
- `created_at`: Fecha de creación
- `author_id`: ID del autor
- `public_metrics`: Métricas públicas (likes, retweets, etc.)
- `referenced_tweets`: Tweets referenciados (respuestas, quotes, etc.)
- Y más campos según la API

## 🐛 Troubleshooting

### Error: "TWITTER_API_KEY no está configurada"

**Solución:** Crear archivo `.env` basado en `.env.example`:
```bash
cp .env.example .env
```

Editar `.env` con tu API key:
```env
TWITTER_API_KEY=tu_api_key_aqui
```

### Error: 401 Unauthorized

**Solución:** Verifica que tu API key sea correcta y esté activa en TwitterAPI.io.

### Error: 429 Too Many Requests

**Solución:** El scraper espera 6 segundos entre peticiones para evitar rate limiting. Si sigues recibiendo este error, espera más tiempo antes de volver a ejecutar.

### Error: Usuario no encontrado

**Solución:** Verifica que el nombre de usuario sea correcto (sin el símbolo @).

### No se descargaron tweets

**Causas posibles:**
- El usuario no tiene tweets públicos
- La cuenta está privada
- El usuario no existe

**Solución:** Verifica que el usuario tenga tweets públicos y sea accesible.

## 🎯 Ejemplos Avanzados

### Extraer tweets de múltiples usuarios

```python
from twt_scraper import TwtScraper
import os

scraper = TwtScraper(api_key=os.environ.get("TWITTER_API_KEY"))

usuarios = ["usuario1", "usuario2", "usuario3"]

for usuario in usuarios:
    tweets = scraper.obtener_tweets(usuario=usuario, cantidad=50)
    scraper.guardar_jsonl(tweets, f"tweets_{usuario}.jsonl")
```

### Filtrar tweets por fecha

```python
from datetime import datetime

tweets = scraper.obtener_tweets(usuario="usuario", cantidad=1000)

for tweet in tweets:
    fecha = datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00"))
    if fecha.month == 2 and fecha.year == 2024:
        print(tweet["text"])
```

### Exportar a CSV

```python
import pandas as pd

tweets = scraper.obtener_tweets(usuario="usuario", cantidad=100)

# Crear DataFrame
df = pd.DataFrame(tweets)

# Guardar CSV
df.to_csv("tweets.csv", index=False, encoding="utf-8-sig")
```

## 📦 Integración con Otros Módulos

Este módulo puede usarse en conjunto con el módulo YouTube:

```python
# Extraer tweets
from twitter.twt_scraper import TwtScraper
scraper = TwtScraper(api_key="...")
tweets = scraper.obtener_tweets(usuario="usuario", cantidad=100)

# Procesar datos con otros módulos
# ...
```

## 🔒 Seguridad

- **Nunca** commitear archivos `.env` con credenciales reales
- Usar siempre `.env.example` como plantilla
- Rotar las API keys periódicamente
- Usar variables de entorno en lugar de credenciales hardcodeadas
