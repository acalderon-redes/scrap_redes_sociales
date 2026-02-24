import csv
import glob
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Any

from ..config import Config
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


BATCH_SIZE = 50


class DateEnricher:
    def __init__(self, config: Config):
        self.config = config

    def enrich_videos(self, raw_dir: Path) -> Path:
        print("📅 ENRIQUECIENDO FECHAS")
        print(f"📁 Directorio: {raw_dir}")

        if not self.config.YOUTUBE_API_KEY:
            raise ValueError("No se encontro YOUTUBE_API_KEY")

        if not os.path.exists(raw_dir):
            raise ValueError(f"No existe directorio {raw_dir}")

        jsonl_files = glob.glob(str(raw_dir / "*.jsonl"))
        if not jsonl_files:
            raise ValueError(f"No hay JSONL en {raw_dir}")

        print(f"📄 Archivos: {len(jsonl_files)}")
        print()

        youtube = build("youtube", "v3", developerKey=self.config.YOUTUBE_API_KEY)

        for filepath in sorted(jsonl_files):
            self._process_channel_file(filepath, youtube)

        return self.config.transcriptions_dir

    def _process_channel_file(
        self, filepath: str, youtube: Any
    ) -> list[dict[str, str]]:
        print(f"📄 Procesando: {os.path.basename(filepath)}")

        videos: list[dict[str, Any]] = []
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                videos.append(json.loads(line.strip()))

        print(f"   Videos: {len(videos)}")

        video_ids = [v["id"] for v in videos]
        all_dates: dict[str, str] = {}

        print("   Consultando API...")
        for i in range(0, len(video_ids), BATCH_SIZE):
            batch = video_ids[i : i + BATCH_SIZE]
            batch_dates = self._fetch_video_dates_batch(batch, youtube)
            all_dates.update(batch_dates)

            if (i + BATCH_SIZE) % 100 == 0 or (i + BATCH_SIZE) >= len(video_ids):
                print(f"      {min(i + BATCH_SIZE, len(video_ids))}/{len(video_ids)}")

        enriched_data: list[dict[str, str]] = []
        for video in videos:
            video_id = video["id"]
            enriched_data.append(
                {
                    "LINK": video["url"],
                    "FECHA": all_dates.get(video_id, "No disponible"),
                    "TITULO": video["titulo"],
                }
            )

        self._save_to_csv(enriched_data, os.path.basename(filepath))

        print("   ✓ Guardado")
        print()

        return enriched_data

    def _fetch_video_dates_batch(
        self, video_ids: list[str], youtube: Any
    ) -> dict[str, str]:
        dates: dict[str, str] = {}

        try:
            ids_string = ",".join(video_ids)
            request = youtube.videos().list(part="snippet", id=ids_string)
            response = request.execute()

            for item in response.get("items", []):
                video_id = item["id"]
                published_at = item["snippet"]["publishedAt"]
                fecha_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
                fecha_formateada = fecha_dt.strftime("%Y-%m-%d %H:%M:%S")
                dates[video_id] = fecha_formateada

        except HttpError as e:
            print(f"   Error API: {e}")

        return dates

    def _save_to_csv(self, data: list[dict[str, str]], jsonl_filename: str) -> Path:
        os.makedirs(self.config.transcriptions_dir, exist_ok=True)

        csv_filename = jsonl_filename.replace(".jsonl", ".csv")
        filepath = self.config.transcriptions_dir / csv_filename

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["LINK", "FECHA", "TITULO"])
            writer.writeheader()
            writer.writerows(data)

        return filepath
