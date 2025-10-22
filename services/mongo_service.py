import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv(override=True)

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("DB_NAME")]
collection = db[os.getenv("COLLECTION_NAME")]

def insert_embeddings(records: list[dict]):
    """Insert embedding records into Mongo collection"""
    if records:
        collection.insert_many(records)


def search_similar_docs(query_embedding, top_k=4):
    """Perform MongoDB Atlas Vector Search"""
    pipeline = [
        {
            "$vectorSearch": {
                "queryVector": query_embedding,
                "path": "embedding",
                "numCandidates": 100,
                "limit": top_k,
                "index": "vector_index"
            }
        },
        {"$project": {"text": 1, "doc_url": 1, "score": {"$meta": "vectorSearchScore"}}}
    ]
    return list(collection.aggregate(pipeline))
