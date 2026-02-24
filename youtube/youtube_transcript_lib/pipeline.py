from datetime import date
from pathlib import Path
from typing import Optional
import pandas as pd

from .config import Config
from .core.extractor import VideoExtractor
from .core.enricher import DateEnricher
from .core.transcriber import VideoTranscriber
from .core.consolidator import ResultsConsolidator
from .core.topics_extractor import TopicsExtractor


class Pipeline:
    def __init__(
        self,
        api_key: str = "",
        openai_api_key: str = "",
        openai_model: str = "gpt-4o-mini",
        cookies_file: str = "cookies.txt",
        output_dir: str = "output",
    ):
        self.config = Config(
            YOUTUBE_API_KEY=api_key,
            OPENAI_API_KEY=openai_api_key,
            OPENAI_MODEL=openai_model,
            COOKIES_FILE=cookies_file,
            output_dir=output_dir,
        )

        self.config.data_raw_dir.mkdir(parents=True, exist_ok=True)
        self.config.transcriptions_dir.mkdir(parents=True, exist_ok=True)
        self.config.consolidated_dir.mkdir(parents=True, exist_ok=True)
        self.config.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def run(
        self,
        canales: Optional[str] = None,
        csv: Optional[str] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> str:
        if canales:
            return self._run_production_mode(canales, fecha_inicio, fecha_fin)
        elif csv:
            return self._run_light_mode(csv)
        else:
            raise ValueError("Debe especificar 'canales' o 'csv'")

    def _run_production_mode(
        self, canales: str, fecha_inicio: Optional[str], fecha_fin: Optional[str]
    ) -> str:
        print("🚀 MODO PRODUCCIÓN")
        print(f"📁 Archivo canales: {canales}")

        if fecha_inicio:
            self.config.FECHA_INICIO = date.fromisoformat(fecha_inicio)
        if fecha_fin:
            self.config.FECHA_FIN = date.fromisoformat(fecha_fin)

        print(f"📅 Fecha inicio: {self.config.FECHA_INICIO}")
        print(f"📅 Fecha fin: {self.config.FECHA_FIN}")
        print()

        extractor = VideoExtractor(self.config)
        raw_dir = extractor.extract_from_channels(canales)

        enricher = DateEnricher(self.config)
        enriched_dir = enricher.enrich_videos(raw_dir)

        transcriber = VideoTranscriber(self.config)
        transcription_file = transcriber.transcribe_videos(enriched_dir)

        consolidator = ResultsConsolidator(self.config)
        final_file = consolidator.consolidate(transcription_file)

        print(f"\n✅ Pipeline completado: {final_file}")
        return str(final_file)

    def _run_light_mode(self, csv: str) -> str:
        print("🚀 MODO LIGERO")
        print(f"📁 Archivo CSV: {csv}")
        print()

        df = pd.read_csv(csv, sep=";", encoding="utf-8-sig")
        if "LINK" not in df.columns:
            raise ValueError("El CSV debe tener la columna 'LINK'")

        print(f"📊 Videos a procesar: {len(df)}")
        print()

        transcriber = VideoTranscriber(self.config)
        transcription_file = transcriber.transcribe_from_csv(csv)

        consolidator = ResultsConsolidator(self.config)
        final_file = consolidator.consolidate_from_csv(transcription_file)

        print(f"\n✅ Pipeline completado: {final_file}")
        return str(final_file)

    def extract_topics(
        self,
        input_csv: str,
        output_jsonl: str = "topics.jsonl",
        output_csv: str = "topics.csv",
    ) -> str:
        extractor = TopicsExtractor(self.config)
        jsonl_file, csv_file = extractor.extract_topics(
            input_csv, output_jsonl, output_csv
        )

        print(f"\n✅ Temas extraídos:")
        print(f"   📄 JSONL: {jsonl_file}")
        print(f"   📄 CSV: {csv_file}")

        return csv_file
