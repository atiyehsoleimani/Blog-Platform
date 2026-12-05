from app.chunking import chunk_post
from app.contracts.chunk_repository import ChunkRepository
from app.contracts.embedder import Embedder
from app.schemas.post import PostRead

class IndexingUseCases:
    def __init__(self, chunk_repo: ChunkRepository, embedder: Embedder):
        self.chunk_repo = chunk_repo
        self.embedder = embedder

    def index_post(self, post: PostRead) -> None:
        drafts = chunk_post(post)
        texts = [post.title + "\n\n" + d.text for d in drafts]   # title only for the vector
        vectors = self.embedder.embed(texts) if texts else []
        self.chunk_repo.replace_for_post(post.id, drafts, vectors)

    def remove_post(self, post_id: int) -> None:
        self.chunk_repo.delete_for_post(post_id)