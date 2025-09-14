from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from newspaper import Article

app = FastAPI()

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_all_links(base_url, limit=50):
    try:
        resp = requests.get(base_url, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        links = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            full_url = urljoin(base_url, href)
            if urlparse(full_url).netloc == urlparse(base_url).netloc:
                links.add(full_url)
        return list(links)[:limit]
    except:
        return []

def extract_content(url):
    try:
        article = Article(url)
        article.download()
        article.parse()
        content_md = article.text.replace("\n\n", "\n")
        title = article.title or "No title"
        return {
            "title": title,
            "content": content_md,
            "content_type": "blog",
            "source_url": url
        }
    except:
        return None

@app.post("/scrape")
async def scrape(request: Request):
    data = await request.json()
    base_url = data.get("url")
    limit_pages = int(data.get("limit_pages", 50))
    if not base_url:
        return {"error": "No URL provided"}
    
    links = get_all_links(base_url, limit_pages)
    items = []
    for link in links:
        item = extract_content(link)
        if item:
            items.append(item)

    return {"site": base_url, "items": items}
