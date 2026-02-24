from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional
from pathlib import Path


@dataclass
class Config:
    YOUTUBE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    COOKIES_FILE: str = "cookies.txt"
    FECHA_INICIO: Optional[date] = None
    FECHA_FIN: Optional[date] = None
    MAX_VIDEOS_POR_CANAL: int = 100
    MAX_STREAMS_POR_CANAL: int = 100
    IDIOMAS_SUBTITULOS: list[str] = field(
        default_factory=lambda: ["es", "es-orig", "es-419", "es-PE"]
    )
    CONTENT_TYPES: list[str] = field(default_factory=lambda: ["videos", "streams"])
    output_dir: str = "output"
    CHECKPOINT_SAVE_INTERVAL: int = 5
    TRANSCRIPTION_DELAY_MIN: float = 1.0
    TRANSCRIPTION_DELAY_MAX: float = 3.0
    TRANSCRIPTION_TIMEOUT: int = 60

    @property
    def data_raw_dir(self) -> Path:
        return Path(self.output_dir) / "raw"

    @property
    def transcriptions_dir(self) -> Path:
        return Path(self.output_dir) / "transcriptions"

    @property
    def consolidated_dir(self) -> Path:
        return Path(self.output_dir) / "consolidated"

    @property
    def checkpoint_dir(self) -> Path:
        return Path(self.output_dir) / "checkpoints"

    def get_fecha_inicio_datetime(self) -> Optional[datetime]:
        if self.FECHA_INICIO:
            return datetime.combine(self.FECHA_INICIO, datetime.min.time())
        return None

    def get_fecha_fin_datetime(self) -> Optional[datetime]:
        if self.FECHA_FIN:
            return datetime.combine(self.FECHA_FIN, datetime.min.time())
        return None
