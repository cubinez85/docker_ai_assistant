import os
import requests

def embed_texts(texts: list[str]) -> list[list[float]]:
    url = os.environ.get("EMBEDDING_SERVICE_URL", "http://127.0.0.1:8096/v1/embeddings")
    resp = requests.post(
        url,   # <-- используем переменную, а не захардкоженную строку
        json={"input": texts, "model": "bge-m3"},
        timeout=60
    )
    resp.raise_for_status()
    data = resp.json()
    sorted_data = sorted(data["data"], key=lambda x: x["index"])
    return [item["embedding"] for item in sorted_data]
