# embed_server.py
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import time

app = FastAPI(title="BGE-M3 Embedding Service")

# Загрузка модели при старте, по умолчанию используется CPU
print("Loading BAAI/bge-m3...")
model = SentenceTransformer("BAAI/bge-m3", device="cpu")
print(f"Model loaded. Dimension: {model.get_sentence_embedding_dimension()}")

class EmbedRequest(BaseModel):
    input: str | list[str]
    model: str = "bge-m3"  # Совместимость с форматом OpenAI

@app.post("/v1/embeddings")
async def embeddings(req: EmbedRequest):
    texts = [req.input] if isinstance(req.input, str) else req.input
    start = time.time()
    # normalize_embeddings=True гарантирует нормализацию векторов, подходит для косинусного сходства
    vectors = model.encode(texts, normalize_embeddings=True).tolist()
    elapsed = time.time() - start
    return {
        "object": "list",
        "data": [
            {"object": "embedding", "index": i, "embedding": v}
            for i, v in enumerate(vectors)
        ],
        "model": req.model,
        "usage": {"prompt_tokens": sum(len(t.split()) for t in texts), "total_tokens": sum(len(t.split()) for t in texts)},
        "_elapsed_ms": round(elapsed * 1000, 1),
    }

@app.get("/v1/models")
async def models():
    return {"object": "list", "data": [{"id": "bge-m3", "object": "model", "owned_by": "BAAI"}]}
