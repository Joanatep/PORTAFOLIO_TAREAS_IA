import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai.errors import ClientError

load_dotenv()

api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("No se encontró GOOGLE_API_KEY ni GEMINI_API_KEY en el archivo .env")

client = genai.Client(api_key=api_key)


def _call_with_retry(contents: str | list[str]):
    while True:
        try:
            return client.models.embed_content(
                model="gemini-embedding-001",
                contents=contents,
            )
        except ClientError as e:
            if e.code == 429:
                detalle = str(e)
                print(f"[429] Detalle de Google: {detalle}", flush=True)

                if "PerDay" in detalle or "daily" in detalle.lower() or "limit: 0" in detalle:
                    raise RuntimeError(
                        "Se alcanzó el límite diario (o cuota en 0) de embeddings para esta API key."
                    ) from e

                print("Límite por minuto alcanzado. Esperando 60s para continuar...", flush=True)
                time.sleep(60)
            else:
                raise


def embed_text(text: str) -> list[float]:
    response = _call_with_retry(text)
    return response.embeddings[0].values


def embed_batch(texts: list[str]) -> list[list[float]]:
    response = _call_with_retry(texts)
    return [emb.values for emb in response.embeddings]