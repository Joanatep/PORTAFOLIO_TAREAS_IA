# ⚡ Enciclopedia del Mundo Mágico (RAG con FastAPI, ChromaDB, Gemini y Streamlit)

Asistente conversacional basado en **Retrieval-Augmented Generation (RAG)** sobre el canon de Harry Potter. Recupera fragmentos relevantes de una base documental local indexada en ChromaDB y genera respuestas en español con citas verificables `[1]`, `[2]`, absteniéndose de responder cuando no existe evidencia suficiente en el corpus.

---

## Arquitectura del Sistema

- **Backend (FastAPI):** Expone los endpoints `GET /health`, `POST /ingest` y `POST /query` (documentación interactiva en `/docs`).
- **Base Vectorial (ChromaDB):** Colección persistente almacenada localmente en `chroma_db/`. Reiniciar el servidor conserva el índice.
- **Embeddings (Google AI):** Modelo `gemini-embedding-001` utilizado tanto para indexar documentos como para vectorizar las preguntas.
- **Generación (Google AI):** Modelo Gemini encargado de redactar la respuesta final en español utilizando únicamente los fragmentos recuperados.
- **Interfaz de Usuario (Streamlit):** Consume exclusivamente la API de FastAPI (sin acceso directo a ChromaDB ni a Google AI) para cargar documentos y consultar el chatbot.

---

## Corpus de Ejemplo

El directorio `data/` incluye 6 documentos en formato Markdown recopilados de **Harry Potter Wiki** y **HP Lexicon**:

1. `01_personajes.md`
2. `02_lugares_emblematicos.md`
3. `03_criaturas_magicas.md`
4. `04_hechizos_y_pociones.md`
5. `05_acontecimientos_historicos.md`
6. `06_objetos_y_artefactos.md`

---

## Requisitos Previos

- Python 3.10 o superior
- Una API Key de Google AI Studio (`GEMINI_API_KEY`)

---

## Instalación y Configuración

### 1. Crear y activar el entorno virtual (`.venv`)

**En Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**En Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar la API Key
Copia el archivo `.env.example` a `.env` y coloca tu clave de Google AI Studio:

```env
GEMINI_API_KEY=tu_api_key_aqui
```

También puedes exportarla directamente en tu terminal antes de levantar el servidor:

- **PowerShell:**
```powershell
$env:GEMINI_API_KEY="tu_api_key_aqui"
```

- **Linux / macOS:**
```bash
export GEMINI_API_KEY="tu_api_key_aqui"
```

---

## Ejecución del Proyecto

### 1. Indexar el corpus inicial (opcional si ya existe `chroma_db/`)
```bash
python indexar.py
```
> **Nota:** Si el proyecto ya incluye la carpeta `chroma_db/` preindexada, puedes omitir este paso. Si vuelves a indexar desde cero con una clave gratuita de Gemini, el script aplica pausas entre lotes para respetar los límites de la API. También puedes cargar nuevos documentos desde Streamlit o mediante `POST /ingest`.

### 2. Levantar la API (Terminal 1)
```bash
uvicorn app.main:app --reload --port 8000
```
- Verificación de estado: `http://127.0.0.1:8000/health`
- Documentación Swagger: `http://127.0.0.1:8000/docs`

### 3. Levantar la interfaz de Streamlit (Terminal 2)
Con el entorno virtual activado:
```bash
streamlit run ui/streamlit_app.py
```
Abre en tu navegador `http://localhost:8501`.

---

## Cómo Probar una Pregunta

### Desde Streamlit
Escribe una pregunta en el chat (por ejemplo, *"¿Qué son las Reliquias de la Muerte?"*). La interfaz mostrará la respuesta con citas `[1]`, `[2]` y el panel desplegable con los fragmentos recuperados y su archivo de origen.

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

--------

# Reporte Técnico del Sistema RAG

### 1. Dominio y tamaño del corpus
- **Dominio:** Enciclopedia del canon del universo de Harry Potter (personajes, lugares, criaturas, hechizos, pociones, eventos históricos y objetos mágicos).
- **Fuentes y documentos:** 6 archivos en formato Markdown (`01_personajes.md`, `02_lugares_emblematicos.md`, `03_criaturas_magicas.md`, `04_hechizos_y_pociones.md`, `05_acontecimientos_historicos.md` y `06_objetos_y_artefactos.md`) construidos a partir de Harry Potter Wiki y HP Lexicon.
- **Tamaño del índice:** **1,545 fragmentos** almacenados de forma persistente en `chroma_db/`:
  - `01_personajes.md`: 891 chunks
  - `02_lugares_emblematicos.md`: 157 chunks
  - `03_criaturas_magicas.md`: 98 chunks
  - `04_hechizos_y_pociones.md`: 81 chunks
  - `05_acontecimientos_historicos.md`: 214 chunks
  - `06_objetos_y_artefactos.md`: 104 chunks
- **Modelo de embedding:** `gemini-embedding-001` (Google AI), utilizado de forma consistente tanto para la indexación de documentos como para la vectorización de consultas.

### 2. Estrategia de particionado (Chunking)
- **Configuración:** Fragmentación por ventana deslizante de **250 palabras** con un solapamiento (*overlap*) de **50 palabras** (paso de 200 palabras por fragmento).
- **Justificación:** Un tamaño intermedio preserva el contexto semántico suficiente de cada entrada (biografías, descripciones de hechizos o eventos) sin diluir el vector de embedding con múltiples temas mezclados. El solapamiento de 50 palabras evita cortar ideas o relaciones entre entidades en los bordes de dos fragmentos consecutivos, mejorando la precisión en la recuperación.

### 3. Criterio de abstención
El sistema implementa una política de abstención en dos capas para evitar alucinaciones y respuestas basadas en conocimiento paramétrico:
1. **Filtro por umbral de similitud (`min_score`):** Al consultar ChromaDB se recuperan los `top_k` vecinos más cercanos (por defecto `top_k = 5`). Si ningún fragmento alcanza el puntaje mínimo de similitud configurado (`min_score = 0.65`), el backend se abstiene automáticamente sin invocar al modelo generativo y devuelve un mensaje indicando que no existe evidencia suficiente.
2. **Restricción en el prompt de generación:** Cuando hay fragmentos válidos, se envían numerados (`[1]`, `[2]`, …) junto con la instrucción estricta de responder únicamente con esa evidencia en español, incluir citas explícitas y abstenerse si el contexto recuperado no responde a la pregunta.

### 4. Separación de responsabilidades: Google AI vs. ChromaDB
- **Google AI — Embeddings (`gemini-embedding-001`):** Convierte tanto los chunks de los documentos durante `/ingest` (o `indexar.py`) como la pregunta del usuario durante `/query` en vectores numéricos dentro del mismo espacio semántico.
- **ChromaDB (`chroma_db/`):** Almacena de manera persistente los textos originales, sus vectores precalculados por Google AI y sus metadatos (`source` y posición del chunk). En tiempo de consulta ejecuta la búsqueda de vecinos más cercanos (k-NN por similitud) y devuelve los fragmentos con su respectivo score. No utiliza su embedder por defecto.
- **Google AI — Generación (Gemini):** Recibe la pregunta del usuario y únicamente los fragmentos recuperados por ChromaDB que superaron el umbral, encargándose de sintetizar la respuesta final en español con citas verificables `[1]`, `[2]` y respetando la política de abstención.
