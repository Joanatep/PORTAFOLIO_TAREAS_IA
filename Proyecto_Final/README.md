# ⚡ Enciclopedia del Mundo Mágico (RAG con FastAPI, ChromaDB, Google AI y Streamlit)

Sistema de **Generación Aumentada por Recuperación (RAG)** sobre el universo de Harry Potter. Permite indexar documentos en una base vectorial persistente y responder preguntas en español con citas verificables `[1]`, `[2]`, absteniéndose de responder cuando no existe evidencia suficiente en el corpus.

---

## Arquitectura del sistema

* **Backend (API):** FastAPI + Uvicorn (`GET /health`, `POST /ingest`, `POST /query`).
* **Base vectorial:** ChromaDB persistente en disco (`chroma/`).
* **Embeddings:** Google AI (`gemini-embedding-001`) para vectorizar tanto los documentos como las preguntas.
* **Generación:** Google AI (Gemini) con instrucciones estrictas de fundamentación en los fragmentos recuperados.
* **Interfaz de usuario:** Streamlit (`ui/streamlit_app.py`), comunicándose exclusivamente con FastAPI (sin acceso directo a ChromaDB ni a Google AI).

---

## Estructura del proyecto

```text
proyecto_final/
├── app/
│   ├── main.py          # Endpoints FastAPI (/health, /ingest, /query)
│   ├── chunk.py         # Particionamiento de texto con tamaño y overlap configurables
│   ├── embed.py         # Cliente de embeddings con Google AI
│   ├── store.py         # Persistencia y búsqueda en ChromaDB
│   └── generate.py      # Construcción del prompt y generación con Gemini
├── ui/
│   └── streamlit_app.py # Interfaz web (carga de documentos y chat con citas)
├── data/                # Corpus de ejemplo (6 archivos .md de Harry Potter)
├── indexar.py           # Script auxiliar para indexación inicial por lotes
├── requirements.txt     # Dependencias del proyecto
├── .env.example         # Plantilla de variables de entorno
├── .gitignore           # Exclusión de .env, .venv/ y chroma/
└── README.md
```

---

## 1. Requisitos e instalación

Asegúrate de tener **Python 3.10 o superior** instalado.

### Crear y activar el entorno virtual (`venv`)

**En Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**En macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Instalar dependencias
```bash
pip install -r requirements.txt
```

---

## 2. Configuración de la clave de API

1. Obtén una clave gratuita en [Google AI Studio](https://aistudio.google.com/).
2. Copia el archivo de ejemplo `.env.example` y renómbralo a `.env`:

   **Windows (PowerShell):**
   ```powershell
   Copy-Item .env.example .env
   ```
   **macOS / Linux:**
   ```bash
   cp .env.example .env
   ```

3. Abre `.env` y coloca tu clave:
   ```env
   GOOGLE_API_KEY=tu_clave_de_google_ai_aqui
   ```

*(Opcional)* También puedes exportarla directamente en tu terminal:
* **PowerShell:** `$env:GOOGLE_API_KEY="tu_clave_de_google_ai_aqui"`
* **Bash/Zsh:** `export GOOGLE_API_KEY="tu_clave_de_google_ai_aqui"`

---

## 3. Levantar el sistema

Necesitarás **dos terminales** con el entorno virtual (`.venv`) activado.

### Terminal 1: Iniciar la API (FastAPI)
```bash
uvicorn app.main:app --reload --port 8000
```
* Documentación interactiva (Swagger UI): `http://127.0.0.1:8000/docs`
* Verificación de estado: `http://127.0.0.1:8000/health`

### Terminal 2: Iniciar la interfaz (Streamlit)
```bash
streamlit run ui/streamlit_app.py
```
* Aplicación web: `http://localhost:8501`

---

## 4. Indexar el corpus

El directorio `data/` incluye 6 archivos `.md` organizados por categoría (personajes, lugares, criaturas, magia, acontecimientos y objetos) recopilados de *Harry Potter Wiki* y *HP Lexicon*.

Puedes indexarlos de dos formas:
1. **Desde la interfaz de Streamlit:** usando la sección de carga de documentos (llama a `POST /ingest`).
2. **Por línea de comandos (indexación inicial por lotes):**
   ```bash
   python indexar.py
   ```
El índice se guarda de forma persistente en la carpeta local `chroma/`, por lo que reiniciar FastAPI conserva los datos indexados.

---

## 5. Probar una pregunta

### Opción A: Desde Streamlit
Abre `http://localhost:8501`, escribe una pregunta en el chat (por ejemplo: *"¿Qué son las Reliquias de la Muerte?"*) y verifica la respuesta en español, las citas `[1]`, `[2]` y el desplegable con los fragmentos originales y sus scores.

### Opción B: Desde `curl` o `/docs`
```bash
curl -X POST "[http://127.0.0.1:8000/query](http://127.0.0.1:8000/query)" \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué son las Reliquias de la Muerte?", "top_k": 5, "min_score": 0.65}'
```

---

## Regla de abstención

Para evitar alucinaciones y garantizar que el sistema solo responda con base en el corpus indexado, se aplica un doble filtro de abstención:

1. **Umbral de similitud (`min_score`):** Al consultar ChromaDB con el embedding de la pregunta, se recuperan los `top_k` fragmentos más cercanos y se filtran aquellos cuya puntuación de similitud sea inferior a `min_score` (por defecto `0.65`, configurable en `/query`). Si ningún fragmento supera el umbral, el sistema se abstiene automáticamente sin invocar conocimiento externo.
2. **Validación en el prompt de generación:** Cuando hay fragmentos que superan el umbral, se envían numerados (`[1]`, `[2]`, ...) a Gemini con la instrucción explícita de responder **únicamente** con esa evidencia en español y citando cada afirmación. Si los fragmentos recuperados no responden directamente a la pregunta, el modelo debe indicar explícitamente que no cuenta con evidencia suficiente en los documentos indexados.
