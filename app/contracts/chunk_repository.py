from abc import ABC, abstractmethod
from app.chunking import ChunkDraft

class ChunkRepository(ABC):
    @abstractmethod
    def replace_for_post(self, post_id: int, drafts: list[ChunkDraft], vectors: list[list[float]]) -> None:
        raise NotImplementedError

    @abstractmethod
    def delete_for_post(self, post_id: int) -> None:
        raise NotImplementedError