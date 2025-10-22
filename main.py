from fastapi import FastAPI
from routers.rag_router import router as rag_router
from dotenv import load_dotenv
import os
import argparse
from services.discord_bot import run_discord_bot

load_dotenv(override=True)

app = FastAPI(title="Firecrawl RAG Chatbot", version="1.1")

app.include_router(rag_router, prefix="/api/rag", tags=["RAG"])

@app.get("/")
async def root():
    return {"message": "Firecrawl RAG API is running 🚀"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["api", "discord"], default="api", help="Run API or Discord bot")
    args = parser.parse_args()

    if args.mode == "discord":
        run_discord_bot()
    else:
        import uvicorn
        uvicorn.run("main:app", host="localhost", port=int(os.getenv("PORT", 8000)), reload=True)
