import pandas as pd
import json
from datetime import datetime
import time
import openai

from ..config import Config


class TopicsExtractor:
    def __init__(self, config: Config):
        self.config = config

        if not self.config.OPENAI_API_KEY:
            raise ValueError("No se encontro OPENAI_API_KEY")

        self.client = openai.Client(api_key=self.config.OPENAI_API_KEY)

    def extract_topics(
        self,
        input_csv: str,
        output_jsonl: str = "topics.jsonl",
        output_csv: str = "topics.csv",
    ) -> tuple[str, str]:
        print("🤖 EXTRAYENDO TEMAS CON IA")
        print(f"📁 Archivo: {input_csv}")

        df = pd.read_csv(input_csv, sep=";", encoding="utf-8-sig")

        df_filtered = df.copy()
        if "TITULO" in df_filtered.columns:
            df_filtered["TITULO_LOWER"] = df_filtered["TITULO"].str.lower()

        print(f"📊 Videos: {len(df_filtered)}")
        print()

        all_records = []

        for i in range(0, len(df_filtered), 2):
            batch = df_filtered.iloc[i : i + 2]
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Lote {(i // 2) + 1}")

            for _, row in batch.iterrows():
                video_url = row["LINK"]
                channel_name = row.get("CANAL", "")
                dateline = row.get("FECHA", "")
                raw_text = row.get("TRANSCRIPCION", "")

                print(f"   Analizando: {row.get('TITULO', '')[:60]}...")

                print("   → Extrayendo temas...")
                topics = self._extract_topics(raw_text)
                print(f"   → {len(topics)} temas detectados")

                for topic in topics:
                    tema = topic.get("tema", "")
                    resumen = topic.get("resumen", "")

                    all_records.append(
                        {
                            "Complete URL": video_url,
                            "Article Dateline": dateline,
                            "Article Content": f"{tema}: {resumen}",
                            "Source_name": channel_name
                            if pd.notna(channel_name) and channel_name
                            else video_url,
                        }
                    )

            time.sleep(1)

        output_jsonl_path = self.config.consolidated_dir / output_jsonl
        with open(output_jsonl_path, "w", encoding="utf-8") as f:
            for record in all_records:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

        output_csv_path = self.config.consolidated_dir / output_csv
        pd.DataFrame(all_records).to_csv(
            output_csv_path, index=False, encoding="utf-8-sig", sep=";"
        )

        print(f"\n✅ Temas extraídos: {len(all_records)}")
        print(f"   📄 JSONL: {output_jsonl_path.name}")
        print(f"   📄 CSV: {output_csv_path.name}")

        return str(output_jsonl_path), str(output_csv_path)

    def _extract_topics(self, raw_text: str) -> list[dict]:
        if not isinstance(raw_text, str) or len(raw_text) < 50:
            return []

        system_prompt = """Eres un analista político experto.
Identifica los temas tratados en la transcripción.
Para cada tema devuelve estrictamente este formato JSON:
{"temas": [{"tema": "título", "resumen": "resumen corto"}]}"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Transcripción: {raw_text[:12000]}"},
                ],
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            return result.get("temas", [])
        except Exception as e:
            print(f"   [!] Error API: {e}")
            return []
