
from services.embed_service import get_text_embedding, get_openai_chat_completion
from services.mongo_service import search_similar_docs

async def send_message(messages):
    """
    Called by Discord bot. 'messages' is a list of dicts like:
    [{"type": "text", "text": "your question"}]
    """
    try:
        print("++++++++++++++++++++++++++++++++++++++++")
        print(messages)
        print("++++++++++++++++++++++++++++++++++++++++")
        user_query = messages[0]["text"]
        query_embedding = get_text_embedding(user_query)

        # Perform vector search in Mongo
        top_docs = search_similar_docs(query_embedding, top_k=4)

        # Combine context
        context = "\n\n".join([doc["text"] for doc in top_docs])

        prompt = f"""
        You are a helpful AI assistant for SaaS documentation.
        Use the below context to answer the user's question clearly and accurately.
        If the answer isn't in the docs, say so.

        ### Context:
        {context}

        ### Question:
        {user_query}

        Answer:
        """

        answer = get_openai_chat_completion(prompt)
        return answer

    except Exception as e:
        return f"⚠️ Error: {e}"
