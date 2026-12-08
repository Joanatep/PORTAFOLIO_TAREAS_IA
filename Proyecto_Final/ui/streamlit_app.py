import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/query"

st.set_page_config(
    page_title="Enciclopedia de Harry Potter",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS Personalizado (Estética Hogwarts / Biblioteca Mágica) ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Crimson+Pro:ital,wght@0,400;0,600;1,400&display=swap');

    /* Fondo principal */
    .stApp {
        background: radial-gradient(circle at top, #1b2238 0%, #0e111d 60%, #080a12 100%);
        color: #ede6d6;
        font-family: 'Crimson Pro', Georgia, serif;
    }

    /* Barra lateral */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #161b2e 0%, #0d101c 100%);
        border-right: 1px solid rgba(212, 175, 55, 0.35);
    }

    /* Encabezado principal */
    .hp-header {
        text-align: center;
        padding: 1.4rem 1rem 1rem 1rem;
        margin-bottom: 1.2rem;
        border-bottom: 1px solid rgba(212, 175, 55, 0.4);
        background: linear-gradient(90deg, rgba(212,175,55,0) 0%, rgba(212,175,55,0.08) 50%, rgba(212,175,55,0) 100%);
        border-radius: 10px;
    }
    .hp-title {
        font-family: 'Cinzel', serif;
        font-size: 2.3rem;
        font-weight: 700;
        color: #e6c25a;
        letter-spacing: 1.5px;
        margin: 0;
        text-shadow: 0 2px 12px rgba(230, 194, 90, 0.25);
    }
    .hp-subtitle {
        font-size: 1.1rem;
        color: #bfb59e;
        margin-top: 0.35rem;
        font-style: italic;
    }

    /* Burbujas de chat */
    [data-testid="stChatMessage"] {
        background-color: rgba(24, 30, 48, 0.85);
        border: 1px solid rgba(212, 175, 55, 0.22);
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
    }

    /* Títulos dentro del sidebar */
    .sidebar-title {
        font-family: 'Cinzel', serif;
        color: #e6c25a;
        font-size: 1.15rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid rgba(212, 175, 55, 0.3);
        padding-bottom: 0.3rem;
    }

    /* Botones */
    .stButton > button {
        width: 100%;
        background-color: rgba(116, 0, 1, 0.75);
        color: #f5e6c4;
        border: 1px solid #d4af37;
        border-radius: 8px;
        font-family: 'Crimson Pro', serif;
        font-size: 1rem;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #8f0e10;
        border-color: #f3d26b;
        color: #ffffff;
        box-shadow: 0 0 10px rgba(212, 175, 55, 0.35);
    }

    /* Caja de texto inferior */
    [data-testid="stChatInput"] textarea {
        background-color: #151a2c !important;
        color: #f5efe0 !important;
        border: 1px solid rgba(212, 175, 55, 0.45) !important;
        border-radius: 10px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Estado de la conversación ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Bienvenido a la **Enciclopedia del Mundo Mágico**. Pregúntame sobre personajes, lugares, criaturas, hechizos, pociones, acontecimientos históricos o artefactos mágicos.",
            "sources": [],
        }
    ]

# --- Barra Lateral ---
with st.sidebar:
    st.markdown('<div class="sidebar-title">🦉 Biblioteca de Hogwarts</div>', unsafe_allow_html=True)
    st.caption("Asistente RAG alimentado con **Harry Potter Wiki** y **HP Lexicon**.")

    st.markdown('<div class="sidebar-title">✨ Preguntas sugeridas</div>', unsafe_allow_html=True)
    sugerencias = [
        "¿Qué son las Reliquias de la Muerte?",
        "¿Cuál es la historia de Severus Snape?",
        "¿Cómo funciona un Horrocrux?",
        "¿Qué ocurre en la Batalla de Hogwarts?",
    ]
    pregunta_sugerida = None
    for s in sugerencias:
        if st.button(s, key=f"sug_{s}"):
            pregunta_sugerida = s

    st.divider()
    if st.button("🧹 Limpiar conversación"):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()

# --- Encabezado ---
st.markdown(
    """
    <div class="hp-header">
        <h1 class="hp-title">⚡ Enciclopedia "¡Oh!Estas haciendo magea, continua..." ⚡</h1>
        <p class="hp-subtitle">Consulta el canon de Harry Potter con citas verificadas de los documentos indexados</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Mostrar historial ---
for msg in st.session_state.messages:
    avatar = "🧙‍♂️" if msg["role"] == "user" else "🦉"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("📜 Ver fragmentos y fuentes consultadas"):
                for idx, src in enumerate(msg["sources"], start=1):
                    if isinstance(src, dict):
                        archivo = src.get("source", "Documento")
                        texto = src.get("text", "")
                        st.markdown(f"**[{idx}] {archivo}**")
                        if texto:
                            st.caption(texto[:350] + ("..." if len(texto) > 350 else ""))
                    else:
                        st.markdown(f"**[{idx}]** {src}")

# --- Entrada del usuario ---
prompt = st.chat_input("Escribe tu pregunta sobre el universo de Harry Potter...")
if pregunta_sugerida:
    prompt = pregunta_sugerida

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt, "sources": []})
    with st.chat_message("user", avatar="🧙‍♂️"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🦉"):
        with st.spinner("Consultando los archivos de la biblioteca..."):
            try:
                resp = requests.post(API_URL, json={"question": prompt}, timeout=60)
                if resp.status_code == 200:
                    data = resp.json()
                    answer = data.get("answer", "No se recibió respuesta del servidor.")
                    sources = data.get("sources") or data.get("chunks") or []
                else:
                    answer = f"Error HTTP {resp.status_code}: {resp.text}"
                    sources = []
            except requests.RequestException as exc:
                answer = f"No se pudo conectar con el servidor FastAPI en `{API_URL}`.\n\nDetalle: `{exc}`"
                sources = []

        st.markdown(answer)
        if sources:
            with st.expander("📜 Ver fragmentos y fuentes consultadas"):
                for idx, src in enumerate(sources, start=1):
                    if isinstance(src, dict):
                        archivo = src.get("source", "Documento")
                        texto = src.get("text", "")
                        st.markdown(f"**[{idx}] {archivo}**")
                        if texto:
                            st.caption(texto[:350] + ("..." if len(texto) > 350 else ""))
                    else:
                        st.markdown(f"**[{idx}]** {src}")

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})