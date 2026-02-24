import glob
import os
import random
import re
import subprocess
import time
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

from ..config import Config
from ..utils.checkpoint import CheckpointManager, VideoStatus
from ..utils.helpers import extract_video_id


class VideoTranscriber:
    def __init__(self, config: Config):
        self.config = config

    def transcribe_videos(self, enriched_dir: Path) -> Path:
        print("📝 TRANSCRIBIENDO VIDEOS")
        print(f"📁 Directorio: {enriched_dir}")
        print(f"📅 Fecha inicio: {self.config.FECHA_INICIO}")

        df_list = []
        for csv_file in glob.glob(str(enriched_dir / "*.csv")):
            try:
                df_list.append(pd.read_csv(csv_file))
            except Exception as e:
                print(f"⚠️  Error leyendo {csv_file}: {e}")

        if not df_list:
            raise ValueError("No se encontraron CSVs en directorio")

        df = pd.concat(df_list, ignore_index=True)

        df["FECHA"] = pd.to_datetime(df["FECHA"], errors="coerce")
        if self.config.FECHA_INICIO:
            df = df[
                df["FECHA"]
                >= datetime.combine(self.config.FECHA_INICIO, datetime.min.time())
            ].copy()

        print(f"📊 Videos a transcribir: {len(df)}")
        print()

        checkpoint_manager = CheckpointManager(
            checkpoint_dir=str(self.config.checkpoint_dir),
            execution_date=self.config.FECHA_INICIO or datetime.now().date(),
        )

        transcripts = []
        total = len(df)

        for idx, row in df.iterrows():
            url = row["LINK"]
            video_id = extract_video_id(url)

            if not video_id:
                transcripts.append("NONE")
                continue

            if checkpoint_manager.is_processed(video_id):
                print(f"   [{idx + 1}/{total}] ✓ Ya procesado: {video_id}")
                transcript = checkpoint_manager.get_transcript(video_id)
                transcripts.append(transcript or "NONE")
                continue

            print(f"   [{idx + 1}/{total}] 🎥 Transcribiendo: {video_id}")
            text, error = self._get_transcription(video_id)

            if text != "NONE":
                checkpoint_manager.add(video_id, VideoStatus.SUCCESS, transcript=text)
                transcripts.append(text)
                print(f"      ✓ OK: {text[:50]}...")
            else:
                checkpoint_manager.add(video_id, VideoStatus.NO_TRANSCRIPT, error=error)
                transcripts.append("NONE")
                print(f"      ✗ Sin subtítulos")

            if (idx + 1) % self.config.CHECKPOINT_SAVE_INTERVAL == 0:
                checkpoint_manager.save()

            time.sleep(
                random.uniform(
                    self.config.TRANSCRIPTION_DELAY_MIN,
                    self.config.TRANSCRIPTION_DELAY_MAX,
                )
            )

        checkpoint_manager.save()

        df["TRANSCRIPCION"] = transcripts
        output_file = self.config.transcriptions_dir / "transcribed.csv"

        df_export = df[["LINK", "FECHA", "TITULO", "TRANSCRIPCION"]].copy()
        df_export["FECHA"] = df_export["FECHA"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df_export.to_csv(output_file, sep=";", quoting=1, index=False, encoding="utf-8")

        print(f"\n💾 Guardado: {output_file}")

        return output_file

    def transcribe_from_csv(self, csv_file: str) -> Path:
        print("📝 TRANSCRIBIENDO (MODO LIGERO)")
        print(f"📁 Archivo: {csv_file}")

        df = pd.read_csv(csv_file, sep=";", encoding="utf-8-sig")
        print(f"📊 Videos: {len(df)}")
        print()

        execution_date = datetime.now().date()
        checkpoint_manager = CheckpointManager(
            checkpoint_dir=str(self.config.checkpoint_dir),
            execution_date=execution_date,
        )

        transcripts = []
        total = len(df)

        for idx, row in df.iterrows():
            url = row["LINK"]
            video_id = extract_video_id(url)

            if not video_id:
                transcripts.append("NONE")
                continue

            if checkpoint_manager.is_processed(video_id):
                print(f"   [{idx + 1}/{total}] ✓ Ya procesado: {video_id}")
                transcript = checkpoint_manager.get_transcript(video_id)
                transcripts.append(transcript or "NONE")
                continue

            print(f"   [{idx + 1}/{total}] 🎥 Transcribiendo: {video_id}")
            text, error = self._get_transcription(video_id)

            if text != "NONE":
                checkpoint_manager.add(video_id, VideoStatus.SUCCESS, transcript=text)
                transcripts.append(text)
                print(f"      ✓ OK")
            else:
                checkpoint_manager.add(video_id, VideoStatus.NO_TRANSCRIPT, error=error)
                transcripts.append("NONE")
                print(f"      ✗ Sin subtítulos")

            if (idx + 1) % self.config.CHECKPOINT_SAVE_INTERVAL == 0:
                checkpoint_manager.save()

            time.sleep(
                random.uniform(
                    self.config.TRANSCRIPTION_DELAY_MIN,
                    self.config.TRANSCRIPTION_DELAY_MAX,
                )
            )

        checkpoint_manager.save()

        df["TRANSCRIPCION"] = transcripts
        output_file = (
            self.config.transcriptions_dir / f"transcribed_{execution_date}.csv"
        )

        df.to_csv(output_file, sep=";", quoting=1, index=False, encoding="utf-8")

        print(f"\n💾 Guardado: {output_file}")

        return output_file

    def _get_transcription(self, video_id: str) -> Tuple[str, Optional[str]]:
        url = f"https://www.youtube.com/watch?v={video_id}"
        temp_base = f"temp_{video_id}"

        command = [
            "yt-dlp",
            "--skip-download",
            "--write-subs",
            "--write-auto-subs",
            "--sub-langs",
            ",".join(self.config.IDIOMAS_SUBTITULOS),
            "--cookies",
            self.config.COOKIES_FILE,
            "--output",
            temp_base,
            "--quiet",
            "--no-warnings",
            url,
        ]

        try:
            subprocess.run(
                command, check=False, timeout=self.config.TRANSCRIPTION_TIMEOUT
            )

            files = glob.glob(f"{temp_base}*.vtt")

            if not files:
                return "NONE", "No se encontraron subtítulos"

            with open(files[0], "r", encoding="utf-8") as f:
                content = f.read()

            full_text = self._clean_vtt_text(content)

            for f in glob.glob(f"{temp_base}*"):
                try:
                    os.remove(f)
                except:
                    pass

            if len(full_text) > 10:
                return full_text, None
            return "NONE", "Texto muy corto"

        except subprocess.TimeoutExpired:
            for f in glob.glob(f"{temp_base}*"):
                try:
                    os.remove(f)
                except:
                    pass
            return "NONE", "Timeout"
        except Exception as e:
            for f in glob.glob(f"{temp_base}*"):
                try:
                    os.remove(f)
                except:
                    pass
            return "NONE", str(e)[:100]

    def _clean_vtt_text(self, vtt_content: str) -> str:
        lines = vtt_content.splitlines()
        cleaned_lines = []

        for line in lines:
            if (
                "WEBVTT" in line
                or "Kind:" in line
                or "Language:" in line
                or "-->" in line
            ):
                continue

            clean_line = re.sub(r"<[^>]+>", "", line).strip()
            clean_line = re.sub(r"align:[^ ]+", "", clean_line)
            clean_line = re.sub(r"position:[^ ]+", "", clean_line)
            clean_line = re.sub(r"line:[^ ]+", "", clean_line)
            clean_line = clean_line.strip()

            if not clean_line or len(clean_line) < 2:
                continue

            if cleaned_lines:
                prev = cleaned_lines[-1]
                if clean_line in prev:
                    continue
                if prev in clean_line:
                    cleaned_lines[-1] = clean_line
                    continue

            cleaned_lines.append(clean_line)

        return re.sub(r"\s+", " ", " ".join(cleaned_lines)).strip()
