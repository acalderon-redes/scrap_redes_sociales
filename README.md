# Redes Sociales - Colección de Librerías Modulares

Proyecto que contiene librerías modulares para la extracción, procesamiento y análisis de contenido de redes sociales.

## 📦 Módulos

### 🎬 [YouTube](youtube/)
Librería para extraer videos de YouTube, obtener transcripciones y analizar temas con IA.

**Características:**
- Extracción de videos desde canales
- Transcripción automática de videos
- Análisis de temas con IA
- Sistema de checkpoints para reanudación
- 2 modos: Producción y Ligero

**Ver documentación:** [youtube/README.md](youtube/README.md)

### 🐦 [Twitter](twitter/)
Librería para extracción y análisis de contenido de Twitter.

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/redes_sociales.git
cd redes_sociales

# Instalar dependencias de los módulos necesarios
cd youtube
pip install -r requirements.txt
```

## 📚 Uso

Cada módulo es independiente y puede usarse por separado. Consulta la documentación específica de cada módulo para más detalles.

### Ejemplo - YouTube

```python
from youtube.youtube_transcript_lib import Pipeline

pipeline = Pipeline(
    api_key="TU_YOUTUBE_API_KEY",
    cookies_file="cookies.txt",
    output_dir="output"
)

# Ejecutar pipeline
pipeline.run(canales="lista_canales.csv", fecha_inicio="2026-02-01")
```

## 🏗️ Arquitectura

```
redes_sociales/
├── README.md              # Este archivo
├── youtube/               # Módulo YouTube
│   ├── youtube_transcript_lib/
│   ├── scripts/
│   └── README.md
└── twitter/               # Módulo Twitter
    └── ...
```

## 🤝 Contribuir

Cada módulo es una librería independiente. Para contribuir:

1. Fork el repositorio
2. Selecciona el módulo deseado
3. Crea una rama para tu feature
4. Commit tus cambios
5. Push a la rama
6. Abre un Pull Request

## 📄 Licencia

MIT

## 👥 Autores

- [Tu Nombre](https://github.com/tu-usuario)
