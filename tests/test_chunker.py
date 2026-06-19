from review_agent.retrieval.chunker import chunk_file


def test_chunks_overlap_and_hash():
    text = "\n".join(f"line {i}" for i in range(1, 151))  # 150 lines
    chunks = chunk_file("a.py", text, "python", is_test=False, max_lines=60, overlap=10)
    assert len(chunks) >= 3
    # every chunk carries a content hash
    assert all(c["content_hash"].startswith("sha256:") for c in chunks)
    # consecutive chunks overlap: the next chunk starts before the previous one ends
    for prev, nxt in zip(chunks, chunks[1:]):
        assert nxt["start_line"] <= prev["end_line"]
    # ids and ranges are well formed
    assert chunks[0]["start_line"] == 1


def test_empty_text_yields_no_chunks():
    assert chunk_file("a.py", "", "python", is_test=False) == []
