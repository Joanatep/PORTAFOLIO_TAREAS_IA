import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()

api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("No se encontró GOOGLE_API_KEY ni GEMINI_API_KEY en el archivo .env")

client = genai.Client(api_key=api_key)

MODELOS_GENERACION = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]

SYSTEM_INSTRUCTION = """Eres un asistente experto en la Enciclopedia de Harry Potter. Responde en español usando EXCLUSIVAMENTE los fragmentos numerados [1], [2], etc.
- Cita la fuente al final de cada afirmación usando [1], [2], etc.
- No uses conocimiento externo ni inventes información que no esté en los fragmentos.
- Si los fragmentos no contienen información suficiente para responder, di exactamente: "No encontré información suficiente en los documentos cargados."
"""


def generate_answer(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[{i}] (Archivo: {c['source']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )

    prompt = f"Fragmentos:\n{context}\n\nPregunta: {question}\nRespuesta:"

    esperas = [2, 4, 6]
    ultimo_error = None

    for modelo in MODELOS_GENERACION:
        for intento in range(len(esperas) + 1):
            try:
                response = client.models.generate_content(
                    model=modelo,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.1,
                    ),
                )
                return response.text or "No se recibió texto del modelo."
            except APIError as e:
                ultimo_error = e
                if e.code == 404:
                    print(f"[AVISO] {modelo} no disponible (404). Probando siguiente modelo...")
                    break
                if e.code in (429, 500, 502, 503, 504):
                    if intento < len(esperas):
                        espera = esperas[intento]
                        print(f"[AVISO] {modelo} devolvió {e.code}. Reintentando en {espera}s...")
                        time.sleep(espera)
                        continue
                    print(f"[AVISO] {modelo} falló tras los reintentos. Probando siguiente modelo...")
                    break
                raise

    raise ultimo_error
