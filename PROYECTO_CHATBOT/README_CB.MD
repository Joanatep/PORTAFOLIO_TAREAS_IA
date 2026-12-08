# ¡Ah! Estás haciendo magea, continúa 

> Proyecto Final de Inteligencia Artificial — Asistente Inteligente del Mundo Mágico.

## ¿De qué va nuestro proyecto?
Como bien diría Hermione al vernos conectar modelos de lenguaje con bases vectoriales: *"¡Ah! Estás haciendo magea, continúa"*. 

Este repositorio guarda nuestro proyecto final de IA: un chatbot especializado en el universo literario de **Harry Potter**. El objetivo es crear un asistente capaz de responder dudas sobre la saga basándose **estrictamente en el canon** (los libros y escritos oficiales de J.K. Rowling). Queremos evitar los clásicos hechizos mal lanzados de la IA —como inventar datos, alucinar respuestas o mezclar teorías de fans—, asegurándonos de que cada palabra que responda el sistema esté respaldada por los documentos reales de nuestra biblioteca.

## ¿Cómo funciona por detrás?
En lugar de pedirle a una inteligencia artificial que conteste solo con lo que "recuerda" de internet, nuestro sistema sigue un proceso ordenado de **recuperación y respuesta anclada (RAG)** para que nunca hable sin pruebas:

1. **Preparación e indexado de la biblioteca:** Tomamos nuestros documentos en Markdown y los dividimos en pequeños fragmentos o *chunks* (con un ligero traslape entre ellos para no cortar ideas a la mitad). Cada fragmento se transforma en una representación numérica (vector) usando los modelos de embeddings de Google AI y se guarda en una base de datos vectorial persistente (ChromaDB) para poder consultarla cuando sea necesario.
2. **Búsqueda de evidencia:** Cuando un usuario escribe una pregunta en la interfaz, el sistema convierte esa duda en otro vector usando exactamente el mismo modelo y busca en nuestra base de datos cuáles son los fragmentos de texto más parecidos o relevantes para responderla.
3. **Generación de respuesta con citas:** Una vez recuperados los mejores fragmentos, se los entregamos a Gemini junto con una regla estricta: *responder en español usando únicamente esa evidencia*. Además, el asistente incluye referencias numeradas (`[1]`, `[2]`, etc.) y muestra en pantalla los fragmentos exactos y el nivel de coincidencia que utilizó para armar su respuesta.
4. **Criterio de abstención (no inventa nada):** Si la pregunta trata sobre un tema ajeno al mundo mágico o los fragmentos recuperados no alcanzan un nivel mínimo de similitud con lo que se pregunta, el sistema se abstiene de responder e informa claramente que no tiene evidencia suficiente en sus archivos.

## ¿Qué puede hacer nuestro asistente?
Desde una interfaz web bastante amigable construida en Streamlit —que se comunica directamente con nuestra API en FastAPI—, cualquier *muggle*, mago o bruja puede hacerle preguntas abiertas o muy específicas, cargar nuevos documentos a la colección y recibir respuestas claras junto con sus fuentes.

Entre los temas que domina se encuentran:
* **Personajes:** historias de vida, árboles genealógicos, casas de Hogwarts, varitas, *patronus* y qué papel jugaron en la trama.
* **Lugares emblemáticos:** rincones y secretos del castillo de Hogwarts, el Callejón Diagon, Hogsmeade, el Ministerio de Magia, Azkaban y más.
* **Criaturas mágicas:** clasificación, hábitos y curiosidades de dementores, hipogrifos, elfos domésticos, basiliscos, fénix o thestrals.
* **Hechizos y pociones:** efectos, cómo se pronuncian, cuándo se usaron e ingredientes clave.
* **Acontecimientos históricos:** momentos decisivos de la Primera y Segunda Guerra Mágica, el Torneo de los Tres Magos y la Batalla de Hogwarts.
* **Objetos y artefactos:** historia y funcionamiento de las Reliquias de la Muerte, los Horrocruxes, el Mapa del Merodeador y otros artilugios.

Además, si alguien intenta preguntarle sobre *Star Wars*, recetas de cocina o cualquier tema fuera del mundo mágico (o algo que simplemente no esté en nuestros archivos), el bot no inventará nada: lo dirá con total honestidad en lugar de improvisar.

## Nuestra biblioteca mágica (Base de conocimiento)
Para que el asistente tenga de dónde estudiar sin necesidad de pasarse toda la noche en la Sección Prohibida, armamos una colección de documentos en Markdown redactados a modo de enciclopedia, organizados por categorías temáticas para que la búsqueda sea limpia y precisa. 

Toda esta información fue recopilada, estructurada y adaptada tomando como referencias principales **The Harry Potter Lexicon** ([hp-lexicon.org](https://www.hp-lexicon.org/)) y la **Harry Potter Wiki en español** ([harrypotter.fandom.com](https://harrypotter.fandom.com/es/wiki/HarryPotter_Wiki)), por ser dos de las fuentes más completas y fieles a los libros originales y a los textos complementarios de la autora, según nuestro criterio.
