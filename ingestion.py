import requests

# Base API endpoint
API_URL = "http://localhost:8000/api/rag/ingest"

# List of Firecrawl documentation URLs
urls = [
    "https://docs.firecrawl.dev/mcp-server",
    "https://docs.firecrawl.dev/migrate-to-v2",
    "https://docs.firecrawl.dev/rate-limits",
    "https://docs.firecrawl.dev/advanced-scraping-guide",
    "https://docs.firecrawl.dev/features/scrape",
    "https://docs.firecrawl.dev/features/fast-scraping",
    "https://docs.firecrawl.dev/features/batch-scrape",
    "https://docs.firecrawl.dev/features/llm-extract",
    "https://docs.firecrawl.dev/features/change-tracking",
    "https://docs.firecrawl.dev/features/stealth-mode",
    "https://docs.firecrawl.dev/features/proxies",
    "https://docs.firecrawl.dev/features/document-parsing",
    "https://docs.firecrawl.dev/features/search",
    "https://docs.firecrawl.dev/features/map",
    "https://docs.firecrawl.dev/features/crawl",
    "https://docs.firecrawl.dev/features/extract",
    "https://docs.firecrawl.dev/webhooks/overview",
    "https://docs.firecrawl.dev/webhooks/events",
    "https://docs.firecrawl.dev/webhooks/security",
    "https://docs.firecrawl.dev/webhooks/testing",
    "https://docs.firecrawl.dev/use-cases/overview",
    "https://docs.firecrawl.dev/use-cases/ai-platforms",
    "https://docs.firecrawl.dev/use-cases/lead-enrichment",
    "https://docs.firecrawl.dev/use-cases/seo-platforms",
    "https://docs.firecrawl.dev/use-cases/deep-research",
    "https://docs.firecrawl.dev/use-cases/product-ecommerce",
    "https://docs.firecrawl.dev/use-cases/content-generation",
    "https://docs.firecrawl.dev/use-cases/developers-mcp",
    "https://docs.firecrawl.dev/use-cases/investment-finance",
    "https://docs.firecrawl.dev/use-cases/competitive-intelligence",
    "https://docs.firecrawl.dev/use-cases/data-migration",
    "https://docs.firecrawl.dev/use-cases/observability",
    "https://docs.firecrawl.dev/contributing/open-source-or-cloud",
    "https://docs.firecrawl.dev/contributing/guide",
    "https://docs.firecrawl.dev/contributing/self-host",
]

urls = [url + ".md" for url in urls]

print(f"📡 Sending {len(urls)} URLs to RAG ingest endpoint...\n")

try:
    response = requests.post(API_URL, json={"urls": urls}, timeout=600)
    response.raise_for_status()
    print("✅ Ingestion successful!")
    print(response.json())
except requests.exceptions.RequestException as e:
    print(f"❌ Error: {e}")
