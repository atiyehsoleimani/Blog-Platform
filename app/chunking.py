import re
from pydantic import BaseModel
from app.schemas.post import PostRead

_PARAGRAPH_BREAK = re.compile(r"\n\s*\n")       # one or more empty lines
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")    # space after . ! or ?


class ChunkDraft(BaseModel):
    post_id: int
    author_id: int
    position: int     # 0, 1, 2 … order inside the post
    text: str         # body text only, without the title

def _word_count(text: str) -> int:
    return len(text.split())

def _split_long_piece(piece: str, max_words: int) -> list[str]:
    """Split a piece that is too long: first by sentences, then by words."""
    parts: list[str] = []
    for sentence in _SENTENCE_END.split(piece):
        words = sentence.split()
        if len(words) <= max_words:
            parts.append(" ".join(words))
        else:
            # a single sentence longer than max_words: cut it by words
            for start in range(0, len(words), max_words):
                parts.append(" ".join(words[start:start + max_words]))
    return [p for p in parts if p]


def split_into_chunks(text: str, max_words: int = 300) -> list[str]:
    """Cut a post body into chunks of at most max_words words.

    Paragraphs (separated by empty lines) are kept together and merged
    while they fit. Paragraphs that are too long are split by sentences,
    and sentences that are too long are split by words.
    """
    if max_words < 1:
        raise ValueError("max_words must be at least 1")

    # 1. paragraphs, with spaces normalized and empty ones removed
    paragraphs = [" ".join(p.split()) for p in _PARAGRAPH_BREAK.split(text)]
    paragraphs = [p for p in paragraphs if p]

    # 2. make sure every piece is <= max_words
    pieces: list[str] = []
    for paragraph in paragraphs:
        if _word_count(paragraph) <= max_words:
            pieces.append(paragraph)
        else:
            pieces.extend(_split_long_piece(paragraph, max_words))

    # 3. merge consecutive pieces while the chunk stays <= max_words
    chunks: list[str] = []
    current: list[str] = []
    current_words = 0
    for piece in pieces:
        n = _word_count(piece)
        if current and current_words + n > max_words:
            chunks.append("\n\n".join(current))
            current, current_words = [], 0
        current.append(piece)
        current_words += n
    if current:
        chunks.append("\n\n".join(current))

    return chunks

def chunk_post(post: PostRead, max_words: int = 300) -> list[ChunkDraft]:
    # 1. cut the post body into text pieces
    texts = split_into_chunks(post.body, max_words)

    # 2. an empty list for the results
    chunks = []

    # 3. go through the pieces one by one, counting from 0
    position = 0
    for text in texts:
        # 4. wrap the piece together with its owner information
        chunk = ChunkDraft(
            post_id=post.id,
            author_id=post.author_id,
            position=position,
            text=text,
        )
        # 5. add it to the results
        chunks.append(chunk)
        # 6. the next piece gets the next number
        position = position + 1

    # 7. give back all the chunks
    return chunks

