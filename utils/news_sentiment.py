"""
News Sentiment Analyzer - Phân tích tin tức ảnh hưởng giá vàng
Sử dụng keyword-based scoring (production có thể swap sang BERT/FinBERT)
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re


class GoldNewsSentimentAnalyzer:
    """
    Phân tích sentiment tin tức tài chính ảnh hưởng đến giá vàng.
    
    Giá vàng tăng khi:
    - Lạm phát cao, kỳ vọng lạm phát tăng
    - Fed cắt lãi suất, dovish stance
    - USD yếu, DXY giảm
    - Bất ổn địa chính trị (chiến tranh, khủng hoảng)
    - Sợ hãi thị trường, recession risk
    - Ngân hàng trung ương mua vàng
    - Khủng hoảng banking
    
    Giá vàng giảm khi:
    - Fed tăng lãi suất, hawkish
    - USD mạnh
    - Risk-on sentiment, cổ phiếu tăng mạnh
    - Real yield tăng
    - Kinh tế ổn định, tăng trưởng tốt
    """
    
    # Keywords có trọng số (-1 đến +1) cho gold price
    BULLISH_KEYWORDS = {
        # Inflation
        'inflation rises': 0.7, 'inflation surge': 0.8, 'cpi higher': 0.6,
        'rising prices': 0.5, 'price pressure': 0.5, 'lạm phát tăng': 0.7,
        # Fed dovish
        'rate cut': 0.8, 'dovish fed': 0.7, 'fed pivots': 0.8,
        'rate reduction': 0.7, 'cắt lãi suất': 0.8, 'nới lỏng': 0.6,
        # Geopolitical
        'war': 0.6, 'conflict': 0.5, 'military tension': 0.6,
        'sanctions': 0.4, 'middle east tension': 0.5, 'chiến tranh': 0.6,
        'xung đột': 0.5, 'khủng hoảng': 0.6,
        # USD weak
        'dollar weakens': 0.6, 'dxy falls': 0.5, 'dollar slides': 0.6,
        'usd suy yếu': 0.6,
        # Safe haven
        'safe haven demand': 0.7, 'flight to safety': 0.7,
        'recession fear': 0.6, 'banking crisis': 0.8, 'tài sản trú ẩn': 0.7,
        'suy thoái': 0.6,
        # Central bank buying
        'central bank gold buying': 0.8, 'reserves increase': 0.5,
        'china buys gold': 0.7, 'ngân hàng trung ương mua': 0.7,
        # Stagflation
        'stagflation': 0.7, 'economic slowdown': 0.5,
        # Debt/deficit
        'debt ceiling': 0.5, 'fiscal deficit': 0.4, 'nợ công': 0.5,
    }
    
    BEARISH_KEYWORDS = {
        # Fed hawkish
        'rate hike': -0.8, 'hawkish fed': -0.7, 'tightening': -0.6,
        'rates higher for longer': -0.7, 'tăng lãi suất': -0.8,
        'thắt chặt': -0.6,
        # USD strong
        'dollar strengthens': -0.6, 'dxy rises': -0.5, 'usd mạnh': -0.6,
        'dollar rally': -0.6,
        # Risk-on
        'stocks rally': -0.3, 'risk-on': -0.4, 'equity surge': -0.3,
        'cổ phiếu tăng': -0.3,
        # Strong economy
        'strong gdp': -0.4, 'employment beats': -0.4, 'kinh tế tăng trưởng': -0.4,
        'jobs surge': -0.4,
        # Real yields up
        'real yields rise': -0.6, 'treasury yields surge': -0.5,
        'lợi suất tăng': -0.5,
        # Inflation falling
        'inflation cools': -0.5, 'disinflation': -0.5, 'cpi lower': -0.4,
        'lạm phát giảm': -0.5,
        # Crypto competition
        'bitcoin rally': -0.2, 'crypto adoption': -0.2,
    }
    
    def __init__(self):
        # Compile patterns for speed
        self.bull_patterns = [(re.compile(re.escape(k), re.I), w)
                             for k, w in self.BULLISH_KEYWORDS.items()]
        self.bear_patterns = [(re.compile(re.escape(k), re.I), w)
                             for k, w in self.BEARISH_KEYWORDS.items()]
    
    def score_text(self, text):
        """Score 1 đoạn text. Range: -1 (rất bearish) → +1 (rất bullish)"""
        if not text or not isinstance(text, str):
            return 0.0
        
        text_lower = text.lower()
        bull_score = sum(w for p, w in self.bull_patterns if p.search(text_lower))
        bear_score = sum(w for p, w in self.bear_patterns if p.search(text_lower))
        
        raw = bull_score + bear_score
        # Normalize qua tanh để bound vào [-1, 1]
        return float(np.tanh(raw / 2))
    
    def score_articles(self, articles):
        """
        articles: list of dicts với keys: 'title', 'description' (or 'content'), 'date'
        Returns: DataFrame với sentiment scores
        """
        rows = []
        for a in articles:
            title = a.get('title', '')
            desc = a.get('description', '') or a.get('content', '')
            date = a.get('date', datetime.now())
            
            full_text = f"{title}. {desc}"
            score = self.score_text(full_text)
            
            rows.append({
                'date': pd.to_datetime(date),
                'title': title[:120],
                'sentiment': score,
                'signal': 'BULLISH' if score > 0.15 else ('BEARISH' if score < -0.15 else 'NEUTRAL'),
            })
        
        return pd.DataFrame(rows)
    
    def aggregate_daily_sentiment(self, articles_df):
        """Aggregate score theo ngày"""
        if articles_df.empty:
            return pd.DataFrame()
        
        df = articles_df.copy()
        df['date_only'] = df['date'].dt.date
        daily = df.groupby('date_only').agg(
            sentiment_mean=('sentiment', 'mean'),
            sentiment_max=('sentiment', 'max'),
            sentiment_min=('sentiment', 'min'),
            article_count=('sentiment', 'count'),
            bullish_count=('signal', lambda s: (s == 'BULLISH').sum()),
            bearish_count=('signal', lambda s: (s == 'BEARISH').sum()),
        ).reset_index()
        daily['date_only'] = pd.to_datetime(daily['date_only'])
        return daily.set_index('date_only')


# === Demo articles giả lập tin tức gần đây ===
def get_demo_articles():
    """Tin tức demo - production sẽ thay bằng API thật (NewsAPI, Bloomberg, Reuters)"""
    today = datetime.now()
    return [
        {'title': 'Fed signals possible rate cuts in coming months as inflation cools',
         'description': 'Federal Reserve officials hinted at a more dovish stance, with markets pricing in 2 rate cuts this year.',
         'date': today - timedelta(days=1)},
        {'title': 'Central banks continue record gold buying spree in 2026',
         'description': 'China and India lead central bank gold buying, adding to global reserves at unprecedented pace.',
         'date': today - timedelta(days=2)},
        {'title': 'Middle East tensions escalate, oil and gold rally on safe haven demand',
         'description': 'Geopolitical conflict drives flight to safety. Gold hits new monthly high.',
         'date': today - timedelta(days=3)},
        {'title': 'Strong US jobs report sends dollar higher, gold dips',
         'description': 'Employment data beats expectations, USD strengthens against major currencies.',
         'date': today - timedelta(days=4)},
        {'title': 'Banking sector concerns resurface, investors flock to gold',
         'description': 'Banking crisis fears spread, safe haven demand boosts precious metals.',
         'date': today - timedelta(days=5)},
        {'title': 'Bitcoin rally pulls some demand away from traditional gold',
         'description': 'Crypto adoption rises, some investors view BTC as digital gold alternative.',
         'date': today - timedelta(days=6)},
        {'title': 'CPI inflation comes in higher than expected, real yields decline',
         'description': 'Inflation surge reignites stagflation worries, gold benefits.',
         'date': today - timedelta(days=7)},
    ]


if __name__ == '__main__':
    analyzer = GoldNewsSentimentAnalyzer()
    articles = get_demo_articles()
    
    df = analyzer.score_articles(articles)
    print("📰 NEWS SENTIMENT ANALYSIS")
    print("="*90)
    for _, row in df.iterrows():
        signal_emoji = {'BULLISH': '🟢', 'BEARISH': '🔴', 'NEUTRAL': '⚪'}[row['signal']]
        print(f"{signal_emoji} [{row['signal']:<8}] score={row['sentiment']:+.2f} | {row['title']}")
    
    print(f"\n📊 Average sentiment: {df['sentiment'].mean():+.3f}")
    bull_pct = (df['signal'] == 'BULLISH').sum() / len(df) * 100
    bear_pct = (df['signal'] == 'BEARISH').sum() / len(df) * 100
    print(f"   Bullish: {bull_pct:.0f}% | Bearish: {bear_pct:.0f}% | Neutral: {100-bull_pct-bear_pct:.0f}%")
    
    overall = df['sentiment'].mean()
    if overall > 0.1:
        print(f"\n✅ Tổng quan: BULLISH cho vàng (sentiment={overall:+.2f})")
    elif overall < -0.1:
        print(f"\n❌ Tổng quan: BEARISH cho vàng (sentiment={overall:+.2f})")
    else:
        print(f"\n⚖️  Tổng quan: NEUTRAL (sentiment={overall:+.2f})")
