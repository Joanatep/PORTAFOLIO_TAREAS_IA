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

También puedes exportarla directamente en tu terminal antes de levantar el servidor:

* **PowerShell:**
```powershell
$env:GOOGLE_API_KEY="tu_api_key_aqui"
```
* **Linux / macOS:**
```bash
export GOOGLE_API_KEY="tu_api_key_aqui"
```

---

## Ejecución del Proyecto

### 1. Indexar el corpus inicial (opcional si ya existe `chroma_db/`)

```bash
python indexar.py
```

*(También puedes cargar e indexar nuevos documentos desde la interfaz de Streamlit o mediante `POST /ingest`.)*

### 2. Levantar la API (Terminal 1)

```bash
uvicorn app.main:app --reload --port 8000
```

* Verificación de estado: `http://127.0.0.1:8000/health`
* Documentación Swagger: `http://127.0.0.1:8000/docs`

### 3. Levantar la interfaz de Streamlit (Terminal 2)

Con el entorno virtual activado:

```bash
streamlit run ui/streamlit_app.py
```

Abre en tu navegador `http://localhost:8501`.

---

## Cómo Probar una Pregunta

### Desde Streamlit
Escribe una pregunta en el chat (por ejemplo, *"¿Qué son las Reliquias de la Muerte?"*). La interfaz mostrará la respuesta con citas `[1]`, `[2]` y el panel desplegable con los fragmentos recuperados, su archivo de origen y su *score* de similitud.

### Desde la terminal (`curl`)

```bash
curl -X POST "[http://127.0.0.1:8000/query](http://127.0.0.1:8000/query)" \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"¿Qué son las Reliquias de la Muerte?\", \"top_k\": 5, \"min_score\": 0.65}"
```

También puedes probar el endpoint `POST /query` directamente desde `http://127.0.0.1:8000/docs` usando el botón **Try it out**.

---

## Regla de Abstención

Para evitar alucinaciones y garantizar que las respuestas se basen únicamente en el corpus indexado, el sistema aplica un doble filtro:

1. **Umbral de similitud (`min_score`):** Cada consulta recupera los `top_k` fragmentos más cercanos en ChromaDB. Si ningún fragmento supera el umbral mínimo configurado (`min_score`, por defecto `0.65`), el sistema se abstiene automáticamente sin invocar al modelo generativo.
2. **Restricción en el prompt del sistema:** Si existen fragmentos que superan el umbral, se envían numerados (`[1]`, `[2]`, ...) con la instrucción estricta de responder solo con esa evidencia, citar las fuentes utilizadas y declarar explícitamente que no cuenta con evidencia suficiente si el contexto no cubre la pregunta.
