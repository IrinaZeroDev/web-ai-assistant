from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.config import settings


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model, device=settings.embedding_device)


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_embedding_model()
    # multilingual-e5 требует префикс "query: " или "passage: "
    prefixed = [f"passage: {t}" for t in texts]
    return model.encode(prefixed, normalize_embeddings=True).tolist()


def embed_query(query: str) -> list[float]:
    model = get_embedding_model()
    vec = model.encode(f"query: {query}", normalize_embeddings=True)
    return vec.tolist()
