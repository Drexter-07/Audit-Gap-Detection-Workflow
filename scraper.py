import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime

BASE_URL = "https://help.zipboard.co"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_soup(url):
    try:
        response = requests.get(url, headers=HEADERS)
        if response.status_code == 200:
            return BeautifulSoup(response.text, 'html.parser')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
    return None

def scrape_all_articles():
    print("🚀 Starting Deep Scrape of help.zipboard.co...")
    
    # STEP 1: Get All Categories
    soup = get_soup(BASE_URL)
    if not soup: return []

    category_links = set()
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '/category/' in href:
            full_url = href if href.startswith('http') else BASE_URL + href
            category_links.add(full_url)
    
    print(f"📂 Found {len(category_links)} Categories. Scanning for articles...")

    # STEP 2: Get Article Links
    article_links = set()
    for cat_url in category_links:
        cat_soup = get_soup(cat_url)
        if not cat_soup: continue
        for a in cat_soup.find_all('a', href=True):
            href = a['href']
            if '/article/' in href:
                full_url = href if href.startswith('http') else BASE_URL + href
                article_links.add(full_url)
        time.sleep(0.2)

    print(f"📄 Found {len(article_links)} Total Articles. Extracting details...")

    # STEP 3: Scrape Details
    articles_data = []
    for i, url in enumerate(article_links):
        print(f"[{i+1}/{len(article_links)}] Processing: {url}")
        art_soup = get_soup(url)
        if not art_soup: continue

        try:
            title = art_soup.find('h1').get_text(strip=True)
            body = art_soup.find('article') or art_soup.find(class_='article-content') or art_soup.find('body')
            text_content = body.get_text(" ", strip=True) if body else ""
            
            # --- CRITICAL UPDATE FOR LLM ---
            # We keep the first 800 chars so the AI can analyze it later
            text_snippet = text_content[:800] 

            articles_data.append({
                "Article ID": f"KB-{str(i+1).zfill(3)}",
                "Article Title": title,
                "Category": "General", # Simplified for speed, or extract from breadcrumbs
                "URL": url,
                "Last Updated": datetime.now().strftime("%Y-%m-%d"),
                "Content Type": "How-to" if "how" in title.lower() else "Reference",
                "Word Count": len(text_content.split()),
                "Has Screenshots": "Yes" if body and body.find('img') else "No",
                "Text Snippet": text_snippet # <--- This is the key addition
            })
        except Exception as e:
            print(f"Skipping {url}: {e}")
            continue
        time.sleep(0.2)

    return articles_data