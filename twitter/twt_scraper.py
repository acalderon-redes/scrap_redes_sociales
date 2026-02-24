import requests
import json
import time
from typing import List, Dict, Optional


class TwtScraper:
    """
    librería para extraer los ultimos tweets usando de un usuario usando twitterapi.io.
    """

    def __init__(self, api_key: str):
        if not api_key or not api_key.strip():
            raise ValueError("La API key no puede estar vacía")
        self.base_url = "https://api.twitterapi.io/twitter/user/last_tweets"
        self.headers = {"X-API-Key": api_key}

    def obtener_tweets(self, usuario: str, cantidad: int = 100) -> List[Dict]:
        if not usuario or not usuario.strip():
            raise ValueError("El nombre de usuario no puede estar vacío")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a 0")

        all_tweets = []
        current_cursor = ""

        print(f"--- Iniciando descarga de tweets para: {usuario} ---")

        # BUCLE DE EXTRACCIÓN
        while len(all_tweets) < cantidad:
            params = {
                "userName": usuario,
                "cursor": current_cursor,
                "includeReplies": "false",
            }
            try:
                # Hacemos la petición usando las configuraciones guardadas en 'self'
                response = requests.get(
                    self.base_url, headers=self.headers, params=params, timeout=30
                )

                if response.status_code != 200:
                    print(f"Error {response.status_code}: {response.text}")
                    break

                json_response = response.json()
                data_block = json_response.get("data", {})

                if not data_block:
                    print("El bloque 'data' vino vacío.")
                    break

                new_tweets = data_block.get("tweets", [])

                if not new_tweets:
                    print("No se encontraron más tweets en esta página.")
                    break

                all_tweets.extend(new_tweets)
                print(
                    f"Descargados {len(new_tweets)} nuevos. Total acumulado: {len(all_tweets)}"
                )

                next_cursor = json_response.get("next_cursor")
                has_next_page = json_response.get("has_next_page", False)

                if not has_next_page or not next_cursor:
                    print("La API indica que no hay más páginas.")
                    break

                current_cursor = next_cursor

                # Pausa para no saturar la API
                if len(all_tweets) < cantidad:
                    print("⏳ Esperando 6 segundos...")
                    time.sleep(6)

            except Exception as e:
                print(f"Error inesperado: {e}")
                break

        # Recortamos a la cantidad exacta que pidió el usuario y los devolvemos
        return all_tweets[:cantidad]

    def guardar_jsonl(self, tweets: List[Dict], nombre_archivo: str) -> None:
        """
        Guarda una lista de diccionarios (tweets) en un archivo JSONL.
        """
        print(f"\n--- Guardando en {nombre_archivo} ---")
        try:
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                for tweet in tweets:
                    # json.dumps convierte el diccionario de Python a texto JSON
                    f.write(json.dumps(tweet, ensure_ascii=False) + "\n")
            print(f"¡Éxito! Archivo '{nombre_archivo}' generado correctamente.")
        except Exception as e:
            print(f"Error al guardar el archivo JSONL: {e}")
