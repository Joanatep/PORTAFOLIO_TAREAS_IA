import time
from pathlib import Path
from app.chunk import chunk_text
from app.embed import embed_batch
from app.store import add_chunks, collection

BATCH_SIZE = 8        # Lotes pequeños para no saturar los 30,000 tokens/min
SLEEP_SECONDS = 15    # Máximo 4 lotes por minuto

data_dir = Path(__file__).resolve().parent / "data"
files = sorted(p for p in data_dir.iterdir() if p.is_file()) if data_dir.exists() else []

if not files:
    print(f"ERROR: No se encontraron archivos en {data_dir}")
else:
    print(f"Archivos encontrados en data/: {len(files)}\n", flush=True)

    for idx_file, path in enumerate(files, start=1):
        # Verifica si este archivo ya fue guardado previamente en ChromaDB
        existentes = collection.get(where={"source": path.name}, limit=1, include=[])
        if existentes and existentes.get("ids"):
            print(f"[{idx_file}/{len(files)}] {path.name} -> YA INDEXADO. Saltando...", flush=True)
            continue

        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if not text:
            continue

        chunks = chunk_text(text)
        total_batches = (len(chunks) + BATCH_SIZE - 1) // BATCH_SIZE
        vectors = []

        print(f"[{idx_file}/{len(files)}] {path.name} -> {len(chunks)} chunks ({total_batches} lotes)", flush=True)

        for batch_num, i in enumerate(range(0, len(chunks), BATCH_SIZE), start=1):
            batch = chunks[i : i + BATCH_SIZE]
            print(f"  -> Enviando lote {batch_num}/{total_batches} ({len(batch)} chunks)...", flush=True)
            batch_vectors = embed_batch(batch)
            vectors.extend(batch_vectors)
            print(f"  OK {path.name}: {len(vectors)}/{len(chunks)} chunks vectorizados", flush=True)

            if i + BATCH_SIZE < len(chunks):
                time.sleep(SLEEP_SECONDS)

        add_chunks(chunks=chunks, vectors=vectors, source=path.name)
        print(f"Guardado en ChromaDB: {path.name} ({len(chunks)} chunks)\n", flush=True)
        time.sleep(SLEEP_SECONDS)

    print(f"LISTO. Total guardado en ChromaDB: {collection.count()} chunks", flush=True)