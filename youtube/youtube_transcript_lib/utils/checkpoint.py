import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime, date
from enum import Enum
from typing import Optional, Any
import glob


class VideoStatus(Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    NO_TRANSCRIPT = "no_transcript"
    BLOCKED = "blocked"


@dataclass
class VideoCheckpoint:
    video_id: str
    status: VideoStatus
    timestamp: str
    transcript: Optional[str] = None
    error: Optional[str] = None
    retries: int = 0

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VideoCheckpoint":
        data["status"] = VideoStatus(data["status"])
        return cls(**data)


@dataclass
class CheckpointManager:
    checkpoint_dir: str
    execution_date: date
    checkpoints: dict[str, VideoCheckpoint] = field(default_factory=dict)

    def __post_init__(self) -> None:
        os.makedirs(self.checkpoint_dir, exist_ok=True)
        failed_dir = os.path.join(self.checkpoint_dir, "failed")
        os.makedirs(failed_dir, exist_ok=True)
        self._load()

    @property
    def checkpoint_file(self) -> str:
        date_str = self.execution_date.isoformat()
        return os.path.join(self.checkpoint_dir, f"{date_str}.json")

    @property
    def failed_file(self) -> str:
        date_str = self.execution_date.isoformat()
        return os.path.join(self.checkpoint_dir, "failed", f"{date_str}_failed.json")

    def _load(self) -> None:
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.checkpoints = {
                    vid: VideoCheckpoint.from_dict(v) for vid, v in data.items()
                }

    def save(self) -> None:
        data = {vid: vc.to_dict() for vid, vc in self.checkpoints.items()}
        with open(self.checkpoint_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        self._save_failed_only()

    def _save_failed_only(self) -> None:
        failed = {
            vid: vc.to_dict()
            for vid, vc in self.checkpoints.items()
            if vc.status
            in [VideoStatus.FAILED, VideoStatus.NO_TRANSCRIPT, VideoStatus.BLOCKED]
        }
        if failed:
            with open(self.failed_file, "w", encoding="utf-8") as f:
                json.dump(failed, f, ensure_ascii=False, indent=2)

    def add(
        self,
        video_id: str,
        status: VideoStatus,
        transcript: Optional[str] = None,
        error: Optional[str] = None,
    ) -> None:
        existing = self.checkpoints.get(video_id)
        retries = existing.retries + 1 if existing else 0

        self.checkpoints[video_id] = VideoCheckpoint(
            video_id=video_id,
            status=status,
            timestamp=datetime.now().isoformat(),
            transcript=transcript,
            error=error,
            retries=retries,
        )

    def get(self, video_id: str) -> Optional[VideoCheckpoint]:
        return self.checkpoints.get(video_id)

    def is_processed(self, video_id: str) -> bool:
        vc = self.checkpoints.get(video_id)
        return vc is not None and vc.status == VideoStatus.SUCCESS

    def should_retry(self, video_id: str, max_retries: int = 3) -> bool:
        vc = self.checkpoints.get(video_id)
        if vc is None:
            return True
        if vc.status == VideoStatus.SUCCESS:
            return False
        return vc.retries < max_retries

    def get_transcript(self, video_id: str) -> Optional[str]:
        vc = self.checkpoints.get(video_id)
        if vc and vc.status == VideoStatus.SUCCESS:
            return vc.transcript
        return None

    def get_stats(self) -> dict[str, int]:
        stats = {status.value: 0 for status in VideoStatus}
        for vc in self.checkpoints.values():
            stats[vc.status.value] += 1
        stats["total"] = len(self.checkpoints)
        return stats

    @classmethod
    def list_available_dates(cls, checkpoint_dir: str) -> list[date]:
        pattern = os.path.join(checkpoint_dir, "*.json")
        files = glob.glob(pattern)
        dates = []
        for f in files:
            basename = os.path.basename(f)
            try:
                d = datetime.strptime(basename, "%Y-%m-%d.json").date()
                dates.append(d)
            except ValueError:
                continue
        return sorted(dates)
