# ⚡ Enciclopedia del Mundo Mágico (RAG con FastAPI, ChromaDB, Gemini y Streamlit)

Asistente conversacional basado en **Retrieval-Augmented Generation (RAG)** sobre el canon de *Harry Potter*. Recupera fragmentos relevantes de una base documental local indexada en **ChromaDB** y genera respuestas en español con citas verificables `[1]`, `[2]`, absteniéndose de responder cuando no existe evidencia suficiente en el corpus.

---

## Arquitectura del Sistema

* **Backend (FastAPI):** Expone los endpoints `GET /health`, `POST /ingest` y `POST /query` (documentación interactiva en `/docs`).
* **Base Vectorial (ChromaDB):** Colección persistente almacenada localmente en `chroma_db/`. Reiniciar el servidor conserva el índice.
* **Embeddings (Google AI):** Modelo `gemini-embedding-001` utilizado tanto para indexar documentos como para vectorizar las preguntas.
* **Generación (Google AI):** Modelo Gemini encargado de redactar la respuesta final en español utilizando únicamente los fragmentos recuperados.
* **Interfaz de Usuario (Streamlit):** Consume exclusivamente la API de FastAPI (sin acceso directo a ChromaDB ni a Google AI) para cargar documentos y consultar el chatbot.

---

## Corpus de Ejemplo

El directorio `data/` incluye 6 documentos en formato Markdown recopilados de *Harry Potter Wiki* y *HP Lexicon*:

1. `01_personajes.md`
2. `02_lugares.md`
3. `03_criaturas.md`
4. `04_hechizos_pociones.md`
5. `05_eventos_historia.md`
6. `06_objetos_magicos.md`

---

## Requisitos Previos

* Python 3.10 o superior
* Una API Key de **Google AI Studio** (`GOOGLE_API_KEY`)

---

## Instalación y Configuración

### 1. Crear y activar el entorno virtual (`venv`)

En **Windows (PowerShell)**:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

En **Linux / macOS**:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar la API Key

Copia el archivo `.env.example` a `.env` y coloca tu clave de Google AI:

```env
GOOGLE_API_KEY=tu_api_key_aqui
```

También puedes exportarla directamente en tu terminal antes de levantar el servidor
