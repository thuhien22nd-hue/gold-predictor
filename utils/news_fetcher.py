"""
News Fetcher - Lấy tin tức real-time từ nhiều nguồn
Hỗ trợ: NewsAPI (free tier), RSS feeds (Reuters, Bloomberg, CNBC), Vietnamese sources
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from urllib.parse import quote
import warnings
warnings.filterwarnings('ignore')


class GoldNewsFetcher:
    """
    Fetch tin tức về vàng và macro events.
    
    Có 3 sources:
    1. NewsAPI (cần API key free từ newsapi.org)
    2. RSS feeds (free, không cần key)
    3. Demo data (offline fallback)
    """
    
    # RSS feeds free, không cần auth
    RSS_FEEDS = {
        'investing_gold': 'https://www.investing.com/rss/news_285.rss',
        'kitco_news': 'https://www.kitco.com/rss/KitcoNews.xml',
        'reuters_business': 'https://feeds.reuters.com/reuters/businessNews',
        'cnbc_economy': 'https://www.cnbc.com/id/20910258/device/rss/rss.html',
        'fxstreet_gold': 'https://www.fxstreet.com/rss/news?symbols=XAUUSD',
    }
    
    # Vietnamese sources
    VN_RSS_FEEDS = {
        'cafef_vang': 'https://cafef.vn/thi-truong-chung-khoan.rss',
        'vnexpress_kd': 'https://vnexpress.net/rss/kinh-doanh.rss',
    }
    
    KEYWORDS_GOLD = ['gold', 'vàng', 'XAU', 'precious metal', 'bullion', 'SJC',
                     'fed', 'inflation', 'lạm phát', 'lãi suất', 'rate']
    
    def __init__(self, newsapi_key=None):
        self.newsapi_key = newsapi_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; GoldPredictor/1.0)'
        })
    
    def fetch_newsapi(self, days_back=7, language='en'):
        """Fetch từ NewsAPI (cần key free từ newsapi.org)"""
        if not self.newsapi_key:
            return []
        
        from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        url = 'https://newsapi.org/v2/everything'
        params = {
            'q': 'gold price OR "precious metals" OR XAU',
            'from': from_date,
            'sortBy': 'publishedAt',
            'language': language,
            'apiKey': self.newsapi_key,
            'pageSize': 50,
        }
        
        try:
            r = self.session.get(url, params=params, timeout=15)
            if r.status_code == 200:
                articles = r.json().get('articles', [])
                return [{
                    'title': a.get('title', ''),
                    'description': a.get('description', '') or '',
                    'date': a.get('publishedAt', datetime.now().isoformat()),
                    'source': a.get('source', {}).get('name', 'NewsAPI'),
                    'url': a.get('url', ''),
                } for a in articles]
        except Exception as e:
            print(f"  ⚠ NewsAPI fail: {e}")
        return []
    
    def fetch_rss(self, feed_url, source_name='RSS'):
        """Fetch RSS feed - không cần auth"""
        try:
            r = self.session.get(feed_url, timeout=10)
            if r.status_code != 200:
                return []
            
            root = ET.fromstring(r.content)
            articles = []
            
            # Tìm items (RSS 2.0) hoặc entries (Atom)
            items = root.findall('.//item') or root.findall('.//{http://www.w3.org/2005/Atom}entry')
            
            for item in items[:20]:  # max 20 articles per feed
                title_el = item.find('title') or item.find('{http://www.w3.org/2005/Atom}title')
                desc_el = item.find('description') or item.find('{http://www.w3.org/2005/Atom}summary')
                date_el = item.find('pubDate') or item.find('{http://www.w3.org/2005/Atom}published')
                link_el = item.find('link') or item.find('{http://www.w3.org/2005/Atom}link')
                
                title = title_el.text if title_el is not None else ''
                desc = desc_el.text if desc_el is not None else ''
                date_str = date_el.text if date_el is not None else ''
                link = link_el.text if link_el is not None else ''
                
                # Filter only gold-related
                full = (title + ' ' + (desc or '')).lower()
                if any(kw.lower() in full for kw in self.KEYWORDS_GOLD):
                    articles.append({
                        'title': title.strip() if title else '',
                        'description': (desc or '').strip()[:500],
                        'date': self._parse_date(date_str),
                        'source': source_name,
                        'url': link or '',
                    })
            
            return articles
        except Exception as e:
            return []
    
    def _parse_date(self, date_str):
        """Parse nhiều format date"""
        if not date_str:
            return datetime.now().isoformat()
        formats = [
            '%a, %d %b %Y %H:%M:%S %z', '%a, %d %b %Y %H:%M:%S GMT',
            '%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%SZ',
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt).isoformat()
            except:
                continue
        return datetime.now().isoformat()
    
    def fetch_all_rss(self):
        """Fetch tất cả RSS feeds"""
        all_articles = []
        for name, url in self.RSS_FEEDS.items():
            articles = self.fetch_rss(url, source_name=name)
            all_articles.extend(articles)
            if articles:
                print(f"  ✓ {name}: {len(articles)} articles")
        return all_articles
    
    def fetch_all(self, use_demo_fallback=True):
        """Tất cả nguồn. Nếu fail hết → demo data"""
        all_articles = []
        
        # NewsAPI nếu có key
        if self.newsapi_key:
            articles = self.fetch_newsapi()
            print(f"  NewsAPI: {len(articles)} articles")
            all_articles.extend(articles)
        
        # RSS
        try:
            rss_articles = self.fetch_all_rss()
            all_articles.extend(rss_articles)
        except Exception as e:
            print(f"  ⚠ RSS error: {e}")
        
        # Fallback
        if not all_articles and use_demo_fallback:
            print("  → Dùng demo articles (production: cần internet/API key)")
            from utils.news_sentiment import get_demo_articles
            all_articles = get_demo_articles()
        
        return all_articles


if __name__ == '__main__':
    fetcher = GoldNewsFetcher()
    print("📡 Fetching news...")
    articles = fetcher.fetch_all()
    print(f"\n✓ Total: {len(articles)} articles")
    if articles:
        print("\nLatest 3:")
        for a in articles[:3]:
            print(f"  • {a['title'][:90]}")
            print(f"    Source: {a.get('source','?')} | Date: {a.get('date','?')[:10]}")
