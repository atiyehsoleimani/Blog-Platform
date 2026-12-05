from sqlalchemy import delete
from sqlalchemy.orm import Session
from app.models import Chunk
from app.chunking import ChunkDraft
from app.contracts.chunk_repository import ChunkRepository

class SqlAlchemyChunkRepository(ChunkRepository):
    def __init__(self, session: Session):
        self.session = session

    def replace_for_post(self, post_id, drafts, vectors):
        self.session.execute(delete(Chunk).where(Chunk.post_id == post_id))
        for draft, vector in zip(drafts, vectors):
            self.session.add(Chunk(post_id=draft.post_id, author_id=draft.author_id,
                                   position=draft.position, text=draft.text, embedding=vector))
        self.session.commit()          # one commit: old chunks never mix with new ones

    def delete_for_post(self, post_id):
        self.session.execute(delete(Chunk).where(Chunk.post_id == post_id))
        self.session.commit()