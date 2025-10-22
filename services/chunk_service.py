import requests
from markdown_it import MarkdownIt
import re
import uuid

MAX_TOKENS = 600
OVERLAP_TOKENS = 100


def download_markdown(url: str) -> str:
    """Download raw markdown text from a URL"""
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.text


def parse_markdown_sections(md_text: str):
    """Parse markdown into sections by headings"""
    md = MarkdownIt()
    tokens = md.parse(md_text)

    sections = []
    current = None

    for i, tok in enumerate(tokens):
        if tok.type == "heading_open":
            if current:
                sections.append(current)

            level = int(tok.tag[-1])
            heading_text = ""
            next_tok = tokens[i + 1]
            if next_tok.type == "inline":
                heading_text = next_tok.content.strip()

            anchor = re.sub(r"[^a-z0-9]+", "-", heading_text.lower()).strip("-")

            current = {"heading": heading_text, "level": level, "anchor": anchor, "text": ""}

        elif current and tok.type == "inline":
            current["text"] += tok.content + "\n"
        elif current and tok.type == "fence":
            current["text"] += f"```{tok.info}\n{tok.content}\n```\n"

    if current:
        sections.append(current)

    return [s for s in sections if s["text"].strip()]


def count_tokens(text: str) -> int:
    return len(text.split())


def chunk_text(text: str, max_tokens=MAX_TOKENS, overlap_tokens=OVERLAP_TOKENS):
    """Split text into overlapping token chunks"""
    sentences = re.split(r"(?<=[\.\?\!])\s+", text)
    chunks, current, cur_tokens = [], "", 0

    for s in sentences:
        s_tokens = count_tokens(s)
        if cur_tokens + s_tokens > max_tokens:
            if current:
                chunks.append(current.strip())
            overlap = current.split()[-overlap_tokens:]
            current = " ".join(overlap) + " " + s
            cur_tokens = count_tokens(current)
        else:
            current += " " + s
            cur_tokens += s_tokens

    if current.strip():
        chunks.append(current.strip())

    return chunks


def generate_chunks_from_url(url: str):
    md_text = download_markdown(url)
    sections = parse_markdown_sections(md_text)
    all_chunks = []

    for sec in sections:
        chunks = chunk_text(sec["text"])
        for idx, ch in enumerate(chunks):
            record = {
                "chunk_id": str(uuid.uuid4()),
                "doc_url": url,
                "heading": sec["heading"],
                "anchor": sec["anchor"],
                "level": sec["level"],
                "chunk_index": idx,
                "text": ch,
                "tokens": count_tokens(ch),
            }
            all_chunks.append(record)

    return all_chunks
