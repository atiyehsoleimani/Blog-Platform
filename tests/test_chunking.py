from datetime import datetime, timezone
from app.schemas.post import PostRead

post = PostRead(id=7, title="Test", author_id=1, body="...", created_at=datetime.now(timezone.utc), ai_allowed=True)

from datetime import datetime, timezone

from app.chunking import chunk_post, split_into_chunks
from app.schemas.post import PostRead


def words(n, word="word"):
    return " ".join([word] * n)


def make_post(body):
    return PostRead(id=7, title="My title", author_id=1, body=body,
                    created_at=datetime.now(timezone.utc), ai_allowed=True)


# ---------- split_into_chunks ----------

def test_short_text_gives_one_chunk():
    assert split_into_chunks("Just one short paragraph.") == ["Just one short paragraph."]


def test_short_paragraphs_are_merged():
    text = "\n\n".join(words(50) for _ in range(5))
    chunks = split_into_chunks(text, max_words=300)
    assert len(chunks) == 1


def test_many_paragraphs_give_several_chunks():
    text = "\n\n".join(words(100) for _ in range(8))
    chunks = split_into_chunks(text, max_words=300)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk.split()) <= 300


def test_huge_paragraph_is_split():
    chunks = split_into_chunks(words(1000), max_words=300)
    assert len(chunks) == 4
    for chunk in chunks:
        assert len(chunk.split()) <= 300


def test_long_paragraph_is_split_by_sentences():
    sentence = words(99) + "."
    text = " ".join([sentence] * 5)
    chunks = split_into_chunks(text, max_words=300)
    for chunk in chunks:
        assert len(chunk.split()) <= 300
        assert chunk.endswith(".")


def test_no_word_is_lost():
    text = "First idea.\n\nSecond idea here.\n\n" + " ".join(f"w{i}" for i in range(700))
    chunks = split_into_chunks(text, max_words=300)
    assert " ".join(chunks).split() == text.split()


def test_no_empty_chunks():
    text = "\n\n\n   \n\nHello there.\n\n   \n\n\nSecond part.\n\n"
    chunks = split_into_chunks(text)
    assert chunks
    for chunk in chunks:
        assert chunk.strip() != ""


def test_empty_text_gives_no_chunks():
    assert split_into_chunks("   \n\n  ") == []


# ---------- chunk_post ----------

def test_chunk_post_keeps_the_owner():
    post = make_post("\n\n".join(words(200) for _ in range(3)))
    chunks = chunk_post(post, max_words=300)
    assert len(chunks) == 3
    for chunk in chunks:
        assert chunk.post_id == 7
        assert chunk.author_id == 1


def test_chunk_post_numbers_positions():
    post = make_post("\n\n".join(words(200) for _ in range(3)))
    chunks = chunk_post(post, max_words=300)
    assert [chunk.position for chunk in chunks] == [0, 1, 2]


def test_chunk_text_has_no_title():
    post = make_post("Only the body.")
    chunks = chunk_post(post)
    assert chunks[0].text == "Only the body."