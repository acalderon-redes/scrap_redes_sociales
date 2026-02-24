import csv
import json
from pathlib import Path
from datetime import datetime
from typing import Any
import scrapetube

from ..config import Config
from ..utils.helpers import clean_channel_name


class VideoExtractor:
    def __init__(self, config: Config):
        self.config = config

    def extract_from_channels(self, channels_file: str) -> Path:
        print("📺 EXTRAYENDO VIDEOS DE CANALES")
        print(f"📁 Archivo: {channels_file}")

        channels = self._read_channels(channels_file)
        print(f"📺 Canales: {len(channels)}")
        print()

        for channel in channels:
            self._extract_from_channel(channel)

        return self.config.data_raw_dir

    def _read_channels(self, file: str) -> list[dict[str, str]]:
        channels = []
        with open(file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                channels.append(row)
        return channels

    def _extract_from_channel(self, channel: dict[str, str]) -> list[dict[str, Any]]:
        name = channel.get("Medio", "Desconocido")
        handle = channel.get("Canal de YouTube", "").strip()
        url = channel.get("Enlace", "").strip()

        if not url:
            print(f"⚠️  Canal {name} sin URL, saltando...")
            return []

        print(f"📺 Procesando: {name} ({handle})")

        videos_data = []

        for content_type in self.config.CONTENT_TYPES:
            print(f"   → {content_type.upper()}")

            try:
                max_items = (
                    self.config.MAX_VIDEOS_POR_CANAL
                    if content_type == "videos"
                    else self.config.MAX_STREAMS_POR_CANAL
                )

                videos = scrapetube.get_channel(
                    channel_url=url.strip(),
                    content_type=content_type,
                    limit=max_items,
                )

                count = 0
                for video in videos:
                    if count >= max_items:
                        break

                    video_id = video.get("videoId")
                    if not video_id:
                        continue

                    title = self._extract_title(video.get("title", {}))

                    video_data = {
                        "id": video_id,
                        "tipo": content_type,
                        "titulo": title,
                        "url": f"https://www.youtube.com/watch?v={video_id}",
                        "fecha_texto": video.get("publishedTimeText", {}).get(
                            "simpleText"
                        ),
                        "canal": name,
                        "handle": handle,
                    }

                    videos_data.append(video_data)
                    count += 1

                print(f"   ✓ {count} {content_type} extraídos")

            except Exception as e:
                print(f"   ✗ Error en {content_type}: {e}")
                continue

        filename = clean_channel_name(name) + ".jsonl"
        filepath = self.config.data_raw_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            for video in videos_data:
                f.write(json.dumps(video, ensure_ascii=False) + "\n")

        print(f"   💾 Guardado: {filepath.name}")
        print()

        return videos_data

    def _extract_title(self, title_data: dict) -> str:
        if "runs" in title_data:
            return title_data["runs"][0].get("text", "Sin título")
        return title_data.get("simpleText", "Sin título")
