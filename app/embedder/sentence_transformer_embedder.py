from sentence_transformers import SentenceTransformer
from app.contracts.embedder import Embedder

class SentenceTransformerEmbedder(Embedder):
    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        self.model = SentenceTransformer(model_name)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, normalize_embeddings=True).tolist()