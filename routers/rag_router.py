from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.chunk_service import generate_chunks_from_url
from services.embed_service import get_text_embedding, get_openai_chat_completion
from services.mongo_service import insert_embeddings, search_similar_docs

router = APIRouter()

# ---------- Request Models ----------
class IngestRequest(BaseModel):
    urls: list[str]


class ChatRequest(BaseModel):
    query: str
    top_k: int = 4


# ---------- Endpoints ----------
@router.post("/ingest")
async def ingest_docs(req: IngestRequest):
    """Fetch markdown docs, chunk, embed and store in MongoDB Atlas Vector DB"""
    try:
        all_records = []
        for url in req.urls:
            print(f"🔗 Processing {url}")
            chunks = generate_chunks_from_url(url)
            print(f"📄 Generated {len(chunks)} chunks from {url}")

            # Generate embeddings for each chunk
            for ch in chunks:
                ch["embedding"] = get_text_embedding(ch["text"])

            # Store in Mongo
            insert_embeddings(chunks)
            all_records.extend(chunks)

        return {"message": f"✅ Successfully ingested {len(all_records)} chunks", "count": len(all_records)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
async def chat(req: ChatRequest):
    """Chat endpoint: searches vector DB, gets top results, and uses GPT-4o-mini for RAG answer"""
    try:
        query_embedding = get_text_embedding(req.query)

        # Vector search in MongoDB Atlas
        top_docs = search_similar_docs(query_embedding, top_k=req.top_k)

        # Concatenate retrieved chunks (with some contextual expansion)
        context = "\n\n".join([d["text"] for d in top_docs])

        prompt = f"""You are a helpful AI assistant specialized in explaining SaaS API documentation.
            Use the context below to answer the user's question as precisely as possible.
            If the answer isn't explicitly in the context, say "I couldn't find that information."

            ### Context:
            {context}

            ### Question:
            {req.query}

            Answer:"""

        answer = get_openai_chat_completion(prompt)
        return {"answer": answer, "sources": [d["doc_url"] for d in top_docs]}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
