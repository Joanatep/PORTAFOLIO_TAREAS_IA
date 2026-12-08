import re
import time
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

FANDOM_API_URL = "https://harrypotter.fandom.com/es/api.php"
FANDOM_WIKI_BASE = "https://harrypotter.fandom.com/es/wiki/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-419,es;q=0.9,en;q=0.8",
}

# Secciones de Fandom que se omiten para mantener solo información canónica
SECCIONES_EXCLUIDAS = {
    "detrás de escenas",
    "detras de escenas",
    "apariciones",
    "referencias",
    "notas y referencias",
    "enlaces externos",
    "véase también",
    "vease tambien",
    "galería",
    "galeria",
    "etimología",
    "etimologia",
}

CATEGORY_SPECS: list[dict] = [
    {
        "filename": "01_personajes.md",
        "title": "Personajes del Mundo Mágico",
        "description": "Historias de vida, árboles genealógicos, casas de Hogwarts, varitas, patronus y papel en la trama.",
        "category_label": "Personajes",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/character/",
            "prefix": "/character/",
        },
        "fandom_pages": [
            "Harry Potter",
            "Hermione Granger",
            "Ron Weasley",
            "Albus Dumbledore",
            "Lord Voldemort",
            "Severus Snape",
            "Sirius Black",
            "Rubeus Hagrid",
            "Draco Malfoy",
            "Neville Longbottom",
        ],
    },
    {
        "filename": "02_lugares_emblematicos.md",
        "title": "Lugares Emblemáticos del Mundo Mágico",
        "description": "Rincones y secretos del castillo de Hogwarts, Callejón Diagon, Hogsmeade, Ministerio de Magia, Azkaban y más.",
        "category_label": "Lugares emblemáticos",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/place/",
            "prefix": "/place/",
        },
        "fandom_pages": [
            "Colegio Hogwarts de Magia y Hechicería",
            "Callejón Diagon",
            "Hogsmeade",
            "Ministerio de Magia",
            "Azkaban",
            "La Madriguera",
            "Número 12 de Grimmauld Place",
            "Bosque Prohibido",
        ],
    },
    {
        "filename": "03_criaturas_magicas.md",
        "title": "Criaturas Mágicas",
        "description": "Clasificación, hábitos y curiosidades de dementores, hipogrifos, elfos domésticos, basiliscos, fénix y thestrals.",
        "category_label": "Criaturas mágicas",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/creature/",
            "prefix": "/creature/",
        },
        "fandom_pages": [
            "Dementor",
            "Hipogrifo",
            "Elfo doméstico",
            "Basilisco",
            "Fénix",
            "Thestral",
            "Acromántula",
            "Dragón",
        ],
    },
    {
        "filename": "04_hechizos_y_pociones.md",
        "title": "Hechizos y Pociones",
        "description": "Efectos, pronunciación, usos canónicos e ingredientes clave de hechizos y pociones.",
        "category_label": "Hechizos y pociones",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/magic/",
            "prefix": "/magic/",
        },
        "fandom_pages": [
            "Encantamiento Patronus",
            "Maldición asesina",
            "Encantamiento desarmador",
            "Maldiciones imperdonables",
            "Poción multijugos",
            "Felix Felicis",
            "Veritaserum",
            "Oclumancia",
        ],
    },
    {
        "filename": "05_acontecimientos_historicos.md",
        "title": "Acontecimientos Históricos",
        "description": "Momentos decisivos de la Primera y Segunda Guerra Mágica, el Torneo de los Tres Magos y la Batalla de Hogwarts.",
        "category_label": "Acontecimientos históricos",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/event/",
            "prefix": "/event/",
        },
        "fandom_pages": [
            "Primera Guerra Mágica",
            "Segunda Guerra Mágica",
            "Torneo de los Tres Magos",
            "Batalla de Hogwarts",
            "Batalla del Departamento de Misterios",
            "Batalla de la Torre de Astronomía",
        ],
    },
    {
        "filename": "06_objetos_y_artefactos.md",
        "title": "Objetos y Artefactos Mágicos",
        "description": "Historia y funcionamiento de las Reliquias de la Muerte, Horrocruxes, el Mapa del Merodeador y otros artilugios.",
        "category_label": "Objetos y artefactos",
        "lexicon": {
            "index_url": "https://www.hp-lexicon.org/thing/",
            "prefix": "/thing/",
        },
        "fandom_pages": [
            "Reliquias de la Muerte",
            "Horrocrux",
            "Mapa del Merodeador",
            "Varita de Saúco",
            "Capa de invisibilidad",
            "Piedra de la Resurrección",
            "Sombrero Seleccionador",
            "Giratiempo",
        ],
    },
]


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"\[\d+\]", "", str(text))  # Quita referencias tipo [1], [2]
    return re.sub(r"\s+", " ", cleaned).strip()


def _safe_str(val: object, default: str = "") -> str:
    if val is None:
        return default
    s = str(val).strip()
    return s if s else default


def _fetch_lexicon_links(
    client: httpx.Client,
    index_url: str,
    prefix: str,
    limit: int,
) -> list[str]:
    resp = client.get(index_url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    links: list[str] = []
    seen: set[str] = set()
    for tag in soup.find_all("a", href=True):
        href = urljoin(index_url, _safe_str(tag.get("href"))).split("#")[0].split("?")[0]
        parsed = urlparse(href)
        if (
            parsed.netloc == "www.hp-lexicon.org"
            and parsed.path.startswith(prefix)
            and parsed.path.strip("/") != prefix.strip("/")
            and "/page/" not in parsed.path
            and href not in seen
        ):
            seen.add(href)
            links.append(href)
        if len(links) >= limit:
            break
    return links


def _extract_lexicon_entry(
    client: httpx.Client,
    url: str,
    category_label: str,
) -> list[str] | None:
    resp = client.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    h1 = soup.find("h1")
    title = _clean_text(h1.get_text(" ", strip=True)) if h1 else ""
    if not title:
        return None

    container = soup.find("div", class_="entry-content") or soup.find("article") or soup.find("main")
    if not container:
        return None

    for noise in container.select("script, style, nav, footer, aside, form, iframe, .sharedaddy, .jp-relatedposts"):
        noise.decompose()

    paragraphs: list[str] = []
    for elem in container.find_all(["h2", "h3", "p", "li"]):
        text = _clean_text(elem.get_text(" ", strip=True))
        if not text or len(text) < 20:
            continue
        if elem.name in ("h2", "h3"):
            paragraphs.append(f"### {text}")
        elif elem.name == "li":
            paragraphs.append(f"- {text}")
        else:
            paragraphs.append(text)

    body = "\n".join(paragraphs).strip()
    if len(body) < 100:
        return None

    return [
        f"## {title}",
        f"- **Categoría:** {category_label}",
        "- **Sitio:** HP Lexicon",
        f"- **Fuente:** {url}",
        "",
        body,
        "",
    ]


def _extract_fandom_entry(
    client: httpx.Client,
    page_title: str,
    category_label: str,
) -> list[str] | None:
    """Descarga un artículo de Harry Potter Wiki (es) vía MediaWiki API."""
    params = {
        "action": "parse",
        "page": page_title,
        "prop": "text",
        "redirects": 1,
        "format": "json",
    }
    resp = client.get(FANDOM_API_URL, params=params)
    resp.raise_for_status()
    data = resp.json()

    if "error" in data or "parse" not in data:
        return None

    parsed_title = _safe_str(data["parse"].get("title"), page_title)
    raw_html = data["parse"].get("text", {}).get("*", "")
    if not raw_html:
        return None

    soup = BeautifulSoup(raw_html, "html.parser")

    # Quitar tablas, infoboxes, citas, menús de edición y navegación
    for noise in soup.select(
        "script, style, table, aside, .portable-infobox, .navbox, .toc, "
        ".mw-editsection, .reference, .references, .quote, figure"
    ):
        noise.decompose()

    paragraphs: list[str] = []
    for elem in soup.find_all(["h2", "h3", "p", "li"]):
        text = _clean_text(elem.get_text(" ", strip=True))
        if not text:
            continue

        # Detener lectura al llegar a secciones no canónicas
        if elem.name == "h2" and text.lower() in SECCIONES_EXCLUIDAS:
            break

        if len(text) < 20:
            continue

        if elem.name in ("h2", "h3"):
            paragraphs.append(f"### {text}")
        elif elem.name == "li":
            paragraphs.append(f"- {text}")
        else:
            paragraphs.append(text)

    body = "\n".join(paragraphs).strip()
    if len(body) < 120:
        return None

    url_real = f"{FANDOM_WIKI_BASE}{quote(parsed_title.replace(' ', '_'))}"
    return [
        f"## {parsed_title}",
        f"- **Categoría:** {category_label}",
        "- **Sitio:** Harry Potter Wiki (Fandom)",
        f"- **Fuente:** {url_real}",
        "",
        body,
        "",
    ]


def build_corpus_documents(
    max_lexicon_per_cat: int = 8,
    pause_seconds: float = 0.6,
) -> list[tuple[str, str]]:
    """Construye los 6 documentos Markdown combinando HP Lexicon y Harry Potter Wiki (es)."""
    documents: list[tuple[str, str]] = []

    with httpx.Client(headers=HEADERS, timeout=30.0, follow_redirects=True) as client:
        for spec in CATEGORY_SPECS:
            lines = [
                f"# {spec['title']}",
                spec["description"],
                "",
            ]
            print(f"\n=== Categoría: {spec['category_label']} ===")

            # 1. Recolectar desde Harry Potter Wiki (Fandom) vía API
            fandom_pages = spec["fandom_pages"]
            print(f"  [Harry Potter Wiki] Artículos a descargar: {len(fandom_pages)}")
            for idx, page_title in enumerate(fandom_pages, 1):
                try:
                    print(f"    [Wiki {idx}/{len(fandom_pages)}] {page_title}")
                    entry = _extract_fandom_entry(client, page_title, spec["category_label"])
                    if entry:
                        lines.extend(entry)
                    else:
                        print(f"    [AVISO] No se encontró contenido útil para '{page_title}'")
                    time.sleep(pause_seconds)
                except httpx.HTTPError as exc:
                    print(f"    [AVISO] Error en Wiki '{page_title}': {exc}")

            # 2. Complementar con HP Lexicon
            lex = spec["lexicon"]
            try:
                links = _fetch_lexicon_links(client, lex["index_url"], lex["prefix"], max_lexicon_per_cat)
                print(f"  [HP Lexicon] Enlaces encontrados: {len(links)}")
                for idx, url in enumerate(links, 1):
                    try:
                        print(f"    [Lexicon {idx}/{len(links)}] {url}")
                        entry = _extract_lexicon_entry(client, url, spec["category_label"])
                        if entry:
                            lines.extend(entry)
                        time.sleep(pause_seconds)
                    except httpx.HTTPError as exc:
                        print(f"    [AVISO] Error en Lexicon {url}: {exc}")
            except httpx.HTTPError as exc:
                print(f"  [AVISO] No se pudo leer índice de HP Lexicon: {exc}")

            documents.append((spec["filename"], "\n".join(lines).strip() + "\n"))

    return documents


def save_corpus_to_disk(
    output_dir: str | None = None,
    max_lexicon_per_cat: int = 8,
    pause_seconds: float = 0.6,
) -> list[Path]:
    out_path = Path(output_dir) if output_dir else Path(__file__).resolve().parent / "data"
    out_path.mkdir(parents=True, exist_ok=True)

    saved_files: list[Path] = []
    for filename, content in build_corpus_documents(
        max_lexicon_per_cat=max_lexicon_per_cat,
        pause_seconds=pause_seconds,
    ):
        file_path = out_path / filename
        file_path.write_text(content, encoding="utf-8")
        saved_files.append(file_path)
        print(f"Guardado: {file_path} ({len(content.split())} palabras)")

    return saved_files


if __name__ == "__main__":
    save_corpus_to_disk(max_lexicon_per_cat=8, pause_seconds=0.6)