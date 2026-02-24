import os
from dotenv import load_dotenv
from twt_scraper import TwtScraper

load_dotenv()

API_KEY = os.environ.get("TWITTER_API_KEY", "")
USUARIO = os.environ.get("TWITTER_USER", "EdgardReymundo")
CANTIDAD_TWEETS = int(os.environ.get("TWITTER_COUNT", 100))
ARCHIVO_SALIDA = f"tweets_{USUARIO}.jsonl"

if not API_KEY:
    print("Error: La variable de entorno TWITTER_API_KEY no está configurada.")
    print("Crea un archivo .env basado en .env.example")
    exit(1)

scraper = TwtScraper(api_key=API_KEY)

try:
    mis_tweets = scraper.obtener_tweets(usuario=USUARIO, cantidad=CANTIDAD_TWEETS)

    if mis_tweets:
        scraper.guardar_jsonl(tweets=mis_tweets, nombre_archivo=ARCHIVO_SALIDA)
    else:
        print("No se descargaron tweets, no hay nada que guardar.")
except Exception as e:
    print(f"Error durante la ejecución: {e}")
    exit(1)
