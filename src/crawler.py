import pandas as pd
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
from .config_loader import config

class NewsCrawler:
    def __init__(self):
        self.sources_file = config.get('crawler.sources_file')
        self.user_agent = config.get('crawler.user_agent')
        self.headers = {'User-Agent': self.user_agent}

    def load_sources(self):
        """Load news sources from the Excel template"""
        try:
            df = pd.read_excel(self.sources_file)
            # Normalize column names: strip whitespace and lower case
            df.columns = [c.strip() for c in df.columns]
            
            # Identify columns by keyword if exact names fail
            col_map = {}
            for col in df.columns:
                lower_col = col.lower()
                if 'nhóm' in lower_col: col_map['category'] = col
                if 'nguồn' in lower_col: col_map['name'] = col
                if 'link' in lower_col or 'url' in lower_col: col_map['link'] = col
            
            sources = []
            for _, row in df.iterrows():
                sources.append({
                    'category': row.get(col_map.get('category'), 'Uncategorized'),
                    'name': row.get(col_map.get('name'), 'Unknown'),
                    'link': row.get(col_map.get('link'), '')
                })
            return [s for s in sources if s['link'] and str(s['link']).startswith('http')]
        except Exception as e:
            print(f"Error loading sources: {e}")
            return []

    def crawl_source(self, source):
        """Determine if source is RSS or HTML and crawl accordingly"""
        url = source['link']
        if 'rss' in url.lower() or 'feed' in url.lower() or url.endswith('.xml'):
            return self._parse_rss(url, source)
        else:
            # Fallback to general HTML scraping if it's not obviously RSS
            # Note: For production, we'd want more specific parsers per domain
            return self._parse_html(url, source)

    def _parse_rss(self, url, source):
        news_items = []
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                news_items.append({
                    'title': entry.get('title', ''),
                    'url': entry.get('link', ''),
                    'snippet': entry.get('summary', '') or entry.get('description', ''),
                    'source': source['name'],
                    'published_at': entry.get('published', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                })
        except Exception as e:
            print(f"RSS error for {url}: {e}")
        return news_items

    def _parse_html(self, url, source):
        news_items = []
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all <a> tags that look like headlines
            for a in soup.find_all('a', href=True):
                title = a.get_text().strip()
                link = a['href'] if a['href'].startswith('http') else url.rstrip('/') + '/' + a['href'].lstrip('/')
                
                if len(title) > 40 and link.startswith('http'):
                    # Try to get more context for this link if possible
                    # (In a real crawler we'd follow the link, but let's try to find adjacent text)
                    snippet = ""
                    parent = a.find_parent(['div', 'article', 'li'])
                    if parent:
                        # Look for meta or p tags in parent
                        p = parent.find('p')
                        if p:
                            snippet = p.get_text().strip()
                    
                    if not snippet:
                        # Fallback: check meta description of the *current* page if it's a specific article
                        # but usually this is a listing page. So we just leave it for now or use the title.
                        pass

                    news_items.append({
                        'title': title,
                        'url': link,
                        'snippet': snippet,
                        'source': source['name'],
                        'published_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
        except Exception as e:
            print(f"HTML error for {url}: {e}")
        return news_items[:10]

    def crawl_all(self):
        all_news = []
        sources = self.load_sources()
        for source in sources:
            print(f"Crawling {source['name']}...")
            items = self.crawl_source(source)
            all_news.extend(items)
            time.sleep(1)  # Respectful crawling
        return all_news
