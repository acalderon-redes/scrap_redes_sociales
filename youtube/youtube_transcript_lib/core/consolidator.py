import glob
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Any, Optional

import pandas as pd

from ..config import Config
from ..utils.checkpoint import CheckpointManager
from ..utils.helpers import extract_video_id


class ResultsConsolidator:
    def __init__(self, config: Config):
        self.config = config

    def consolidate(self, transcription_file: Path) -> Path:
        print("📦 CONSOLIDANDO RESULTADOS")

        fecha_inicio_str = (
            self.config.FECHA_INICIO.strftime("%Y-%m-%d")
            if self.config.FECHA_INICIO
            else datetime.now().strftime("%Y-%m-%d")
        )

        checkpoint_manager = CheckpointManager(
            checkpoint_dir=str(self.config.checkpoint_dir),
            execution_date=self.config.FECHA_INICIO or datetime.now().date(),
        )

        stats = checkpoint_manager.get_stats()
        if stats["total"] == 0:
            raise ValueError("No se encontro checkpoint")

        print(f"✓ Transcripciones: {stats['total']} ({stats['success']} exitosas)")

        all_files = glob.glob(str(self.config.transcriptions_dir / "*.csv"))
        if not all_files:
            raise ValueError(f"No hay CSVs en {self.config.transcriptions_dir}")

        df_list = []
        print("Leyendo archivos...")

        for f in sorted(all_files):
            try:
                df_temp = pd.read_csv(f)

                nombre_archivo = os.path.basename(f)
                nombre_canal = nombre_archivo.replace(".csv", "").replace("_", " ")

                df_temp["CANAL"] = nombre_canal

                df_list.append(df_temp)
            except Exception as e:
                print(f"   Error leyendo {f}: {e}")

        df_total = pd.concat(df_list, ignore_index=True)

        df_total["FECHA"] = pd.to_datetime(df_total["FECHA"], errors="coerce")
        df_filtrado = (
            df_total[
                df_total["FECHA"] >= self.config.get_fecha_inicio_datetime()
            ].copy()
            if self.config.get_fecha_inicio_datetime()
            else df_total.copy()
        )

        print(f"Videos: {len(df_filtrado)}")

        print("Cruzando transcripciones...")

        resultados: list[str] = []

        for idx, row in df_filtrado.iterrows():
            vid = extract_video_id(row["LINK"])

            if vid:
                transcript = checkpoint_manager.get_transcript(vid)
                resultados.append(transcript if transcript else "NONE")
            else:
                resultados.append("NONE")

        df_filtrado["TRANSCRIPCION"] = resultados

        df_export = pd.DataFrame()
        df_export["CANAL"] = df_filtrado["CANAL"]
        df_export["Complete URL"] = df_filtrado["LINK"]
        df_export["Article Dateline"] = df_filtrado["FECHA"].dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
        df_export["Article Content"] = df_filtrado["TRANSCRIPCION"]

        fecha_ejecucion_str = datetime.now().strftime("%Y-%m-%d")
        base_name = f"yt_scrap_{fecha_inicio_str}_{fecha_ejecucion_str}"
        output_file = self.config.consolidated_dir / f"{base_name}.csv"
        df_export.to_csv(output_file, index=False, sep=",", encoding="utf-8-sig")

        output_file_full = self.config.consolidated_dir / f"{base_name}_full.csv"
        cols_finales = ["CANAL", "FECHA", "TITULO", "LINK", "TRANSCRIPCION"]
        cols_disponibles = [c for c in cols_finales if c in df_filtrado.columns]
        df_full = df_filtrado[cols_disponibles].copy()
        df_full["FECHA"] = df_full["FECHA"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df_full.to_csv(
            output_file_full, sep=";", quoting=1, index=False, encoding="utf-8"
        )

        print("-" * 30)
        print(f"✅ Archivos generados:")
        print(f"   1. {output_file.name} (formato cliente)")
        print(f"   2. {output_file_full.name} (formato completo)")
        print(f"   - {len(df_export)} registros")

        return output_file

    def consolidate_from_csv(self, transcription_file: Path) -> Path:
        print("📦 CONSOLIDANDO (MODO LIGERO)")

        execution_date = datetime.now().date()
        checkpoint_manager = CheckpointManager(
            checkpoint_dir=str(self.config.checkpoint_dir),
            execution_date=execution_date,
        )

        stats = checkpoint_manager.get_stats()
        print(f"✓ Transcripciones: {stats['total']} ({stats['success']} exitosas)")

        df = pd.read_csv(transcription_file, sep=";", encoding="utf-8-sig")

        df["FECHA"] = pd.to_datetime(df["FECHA"], errors="coerce")

        fecha_str = execution_date.strftime("%Y-%m-%d")
        base_name = f"transcribed_{fecha_str}"

        output_file_full = self.config.consolidated_dir / f"{base_name}_full.csv"
        cols_finales = ["LINK", "FECHA", "TITULO", "CANAL", "TRANSCRIPCION"]
        cols_disponibles = [c for c in cols_finales if c in df.columns]
        df_full = df[cols_disponibles].copy()
        df_full["FECHA"] = df_full["FECHA"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df_full.to_csv(
            output_file_full, sep=";", quoting=1, index=False, encoding="utf-8"
        )

        print("-" * 30)
        print(f"✅ Archivo generado: {output_file_full.name}")
        print(f"   - {len(df_full)} registros")

        return output_file_full
