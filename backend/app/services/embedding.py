import os
from functools import lru_cache
from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def model():
    return SentenceTransformer(
        os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2'))


def embed(text):
    return model().encode(text, normalize_embeddings=True).tolist()
