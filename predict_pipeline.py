"""
Gold Prediction Pipeline - Tổng hợp ML model + News sentiment
Output: Báo cáo dự đoán đầy đủ cho ngắn/trung/dài hạn
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

from utils.data_loader import GoldDataLoader
from utils.features import FeatureEngineer
from utils.news_fetcher import GoldNewsFetcher
from utils.news_sentiment import GoldNewsSentimentAnalyzer, get_demo_articles
from models.predictor import MultiHorizonGoldPredictor


class GoldPredictionPipeline:
    """
    Pipeline đầy đủ:
    1. Load data lịch sử (giá + macro)
    2. Feature engineering
    3. Train multi-horizon ensemble (nếu chưa có model)
    4. Fetch tin tức mới + sentiment scoring
    5. Combine ML prediction + sentiment adjustment
    6. Generate báo cáo đầy đủ
    """
    
    def __init__(self, retrain=False, newsapi_key=None):
        self.retrain = retrain
        self.newsapi_key = newsapi_key
        self.data = None
        self.featured = None
        self.predictor = None
        self.news_articles = []
        self.sentiment_df = None
        self.predictions = {}
        self.adjusted_predictions = {}
    
    def step1_load_data(self):
        print("\n" + "="*70)
        print("📥 STEP 1: Load lịch sử giá vàng + macro")
        print("="*70)
        loader = GoldDataLoader(start_date='2015-01-01')
        self.data = loader.build_master_df()
        print(f"   Data: {self.data.shape} | Period: {self.data.index[0].date()} → {self.data.index[-1].date()}")
        return self
    
    def step2_engineer_features(self):
        print("\n" + "="*70)
        print("🔧 STEP 2: Feature engineering (technical indicators + macro)")
        print("="*70)
        self.featured = FeatureEngineer.build_features(self.data)
        print(f"   Features: {self.featured.shape[1]} cols × {self.featured.shape[0]} rows")
        return self
    
    def step3_train_or_load(self):
        print("\n" + "="*70)
        print("🤖 STEP 3: Train/Load Ensemble Model")
        print("="*70)
        model_path = './models/ensemble.pkl'
        if os.path.exists(model_path) and not self.retrain:
            print("   Loading saved model...")
            self.predictor = MultiHorizonGoldPredictor.load(model_path)
        else:
            print("   Training new ensemble model...")
            self.predictor = MultiHorizonGoldPredictor()
            self.predictor.train_all(self.featured)
            self.predictor.save(model_path)
        return self
    
    def step4_fetch_news(self):
        print("\n" + "="*70)
        print("📰 STEP 4: Fetch tin tức + Sentiment Analysis")
        print("="*70)
        fetcher = GoldNewsFetcher(newsapi_key=self.newsapi_key)
        self.news_articles = fetcher.fetch_all(use_demo_fallback=True)
        
        analyzer = GoldNewsSentimentAnalyzer()
        self.sentiment_df = analyzer.score_articles(self.news_articles)
        
        print(f"   Total articles: {len(self.news_articles)}")
        if not self.sentiment_df.empty:
            mean_sent = self.sentiment_df['sentiment'].mean()
            bull_count = (self.sentiment_df['signal'] == 'BULLISH').sum()
            bear_count = (self.sentiment_df['signal'] == 'BEARISH').sum()
            print(f"   Avg sentiment: {mean_sent:+.3f} | Bullish: {bull_count} | Bearish: {bear_count}")
        return self
    
    def step5_predict(self):
        print("\n" + "="*70)
        print("🔮 STEP 5: ML Prediction (Multi-horizon)")
        print("="*70)
        self.predictions = self.predictor.predict(self.featured)
        return self
    
    def step6_adjust_with_sentiment(self):
        """
        Combine ML prediction với news sentiment.
        Sentiment có ảnh hưởng MẠNH NHẤT lên ngắn hạn (1-7 ngày),
        giảm dần với dài hạn (vì noise lớn hơn fundamental).
        """
        print("\n" + "="*70)
        print("⚖️  STEP 6: Adjust predictions với News Sentiment")
        print("="*70)
        
        if self.sentiment_df is None or self.sentiment_df.empty:
            self.adjusted_predictions = self.predictions
            return self
        
        avg_sentiment = self.sentiment_df['sentiment'].mean()
        
        # Trọng số sentiment giảm dần theo horizon
        # Vì tin tức ảnh hưởng mạnh ngắn hạn, dài hạn chủ yếu fundamental
        sentiment_weights = {
            'short_1d': 0.025, 'short_3d': 0.030, 'short_7d': 0.035,
            'medium_30d': 0.040, 'medium_60d': 0.030, 'medium_90d': 0.025,
            'long_180d': 0.020, 'long_365d': 0.015,
        }
        
        adjusted = {}
        for hname, pred in self.predictions.items():
            sentiment_adj = avg_sentiment * sentiment_weights.get(hname, 0.02)
            new_return = pred['predicted_return'] + sentiment_adj
            new_price = pred['current_price'] * (1 + new_return)
            
            adjusted[hname] = {
                **pred,
                'ml_only_return': pred['predicted_return'],
                'sentiment_adjustment': sentiment_adj,
                'predicted_return': new_return,
                'predicted_price': new_price,
                'direction': 'TĂNG' if new_return > 0.005 else ('GIẢM' if new_return < -0.005 else 'ĐI NGANG'),
            }
        
        self.adjusted_predictions = adjusted
        print(f"   Sentiment score: {avg_sentiment:+.3f}")
        print(f"   → Đã adjust {len(adjusted)} horizons")
        return self
    
    def generate_report(self):
        """Tạo report dạng dict để export ra JSON/HTML"""
        current_price = self.featured['gold_close'].iloc[-1]
        last_date = self.featured.index[-1]
        
        # Convert SJC
        sjc_price = GoldDataLoader.to_sjc_vnd(current_price)
        
        avg_sent = self.sentiment_df['sentiment'].mean() if not self.sentiment_df.empty else 0
        
        # Predictions với SJC equivalent
        preds_export = {}
        for hname, p in self.adjusted_predictions.items():
            sjc_pred = GoldDataLoader.to_sjc_vnd(p['predicted_price'])
            preds_export[hname] = {
                'horizon_days': p['horizon_days'],
                'predicted_price_usd': round(p['predicted_price'], 2),
                'predicted_price_sjc_vnd': round(sjc_pred / 1_000_000, 2),  # triệu VND/lượng
                'predicted_return_pct': round(p['predicted_return'] * 100, 2),
                'direction': p['direction'],
                'confidence': round(p['confidence'], 3),
                'ml_return_pct': round(p['ml_only_return'] * 100, 2),
                'sentiment_adj_pct': round(p['sentiment_adjustment'] * 100, 3),
                'direction_accuracy': round(p.get('direction_acc', 0) * 100, 1),
                'mae': round(p.get('mae', 0), 4),
            }
        
        # News
        news_export = []
        if not self.sentiment_df.empty:
            for _, row in self.sentiment_df.iterrows():
                news_export.append({
                    'title': row['title'],
                    'sentiment': round(row['sentiment'], 3),
                    'signal': row['signal'],
                    'date': row['date'].isoformat() if pd.notna(row['date']) else '',
                })
        
        # Top features
        try:
            top_features = self.predictor.feature_importance('medium_30d', top_n=15)
            features_export = [{'feature': f, 'importance': round(v, 4)}
                              for f, v in top_features.items()]
        except:
            features_export = []
        
        # Historical price (last 90 days for chart)
        recent = self.featured[['gold_close']].tail(252).copy()
        history = [{'date': d.strftime('%Y-%m-%d'), 'price': round(p, 2)}
                  for d, p in recent['gold_close'].items()]
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'last_data_date': last_date.strftime('%Y-%m-%d'),
            'current_price_usd_per_oz': round(current_price, 2),
            'current_price_sjc_vnd': round(sjc_price / 1_000_000, 2),
            'overall_sentiment': {
                'score': round(avg_sent, 3),
                'label': 'BULLISH' if avg_sent > 0.1 else ('BEARISH' if avg_sent < -0.1 else 'NEUTRAL'),
                'article_count': len(self.news_articles),
            },
            'predictions': preds_export,
            'news': news_export,
            'top_features': features_export,
            'price_history': history,
            'model_metrics': {h: {
                'mae': round(m.get('mae', 0), 4),
                'r2': round(m.get('r2', 0), 4),
                'direction_accuracy': round(m.get('direction_acc', 0), 4),
            } for h, m in self.predictor.metrics.items()},
        }
        return report
    
    def run(self):
        """Chạy full pipeline"""
        return (self.step1_load_data()
                    .step2_engineer_features()
                    .step3_train_or_load()
                    .step4_fetch_news()
                    .step5_predict()
                    .step6_adjust_with_sentiment()
                    .generate_report())


def print_report(report):
    """In report đẹp ra console"""
    print("\n" + "="*75)
    print("📊 GOLD PRICE PREDICTION REPORT")
    print("="*75)
    print(f"Generated: {report['generated_at'][:19]}")
    print(f"Data through: {report['last_data_date']}")
    print()
    print(f"💰 CURRENT GOLD PRICE")
    print(f"   International (XAU/USD): ${report['current_price_usd_per_oz']:,.2f}/oz")
    print(f"   Vietnam (SJC ước tính):  {report['current_price_sjc_vnd']:.2f} triệu/lượng")
    
    sent = report['overall_sentiment']
    emoji = {'BULLISH': '🟢', 'BEARISH': '🔴', 'NEUTRAL': '⚪'}[sent['label']]
    print(f"\n📰 NEWS SENTIMENT: {emoji} {sent['label']} (score={sent['score']:+.3f}, n={sent['article_count']})")
    
    print(f"\n🔮 PREDICTIONS")
    print("-"*75)
    print(f"{'Horizon':<14} {'Days':<5} {'Price USD':<12} {'SJC tr.VND':<12} {'Δ%':<8} {'Dir':<10} {'Conf':<6}")
    print("-"*75)
    
    horizon_groups = {
        'NGẮN HẠN': ['short_1d', 'short_3d', 'short_7d'],
        'TRUNG HẠN': ['medium_30d', 'medium_60d', 'medium_90d'],
        'DÀI HẠN': ['long_180d', 'long_365d'],
    }
    
    for group, horizons in horizon_groups.items():
        print(f"\n  📌 {group}")
        for h in horizons:
            if h in report['predictions']:
                p = report['predictions'][h]
                dir_emoji = {'TĂNG': '⬆️', 'GIẢM': '⬇️', 'ĐI NGANG': '➡️'}[p['direction']]
                print(f"  {h:<12} {p['horizon_days']:<5} "
                      f"${p['predicted_price_usd']:<11,.2f} "
                      f"{p['predicted_price_sjc_vnd']:<11.2f} "
                      f"{p['predicted_return_pct']:+6.2f}% "
                      f"{dir_emoji} {p['direction']:<7} "
                      f"{p['confidence']:.2f}")
    
    print(f"\n🔥 TOP 10 FEATURES quan trọng nhất")
    print("-"*55)
    for f in report['top_features'][:10]:
        bar = '█' * int(f['importance'] * 200)
        print(f"   {f['feature']:<28} {f['importance']:.4f} {bar}")
    
    print("\n📰 RECENT NEWS")
    print("-"*75)
    for n in report['news'][:6]:
        emoji = {'BULLISH': '🟢', 'BEARISH': '🔴', 'NEUTRAL': '⚪'}[n['signal']]
        print(f"   {emoji} [{n['signal']:<8}] {n['title'][:75]}")
    
    print("\n" + "="*75)


if __name__ == '__main__':
    pipeline = GoldPredictionPipeline(retrain=False)
    report = pipeline.run()
    
    # Save JSON
    out_json = './reports/latest.json'
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n✓ Saved JSON: {out_json}")
    
    # Generate HTML dashboard
    from utils.dashboard import generate_dashboard
    generate_dashboard()
    
    # Print report
    print_report(report)
