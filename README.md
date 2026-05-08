# 🏆 Gold Predictor — AI Forecasting System

Hệ thống dự đoán giá vàng quốc tế (XAU/USD) và vàng SJC Việt Nam, kết hợp:
- **Multi-horizon ML Ensemble** (XGBoost + LightGBM + Random Forest + Gradient Boosting)
- **Technical indicators** (RSI, MACD, Bollinger Bands, ATR, Stochastic, MA crossovers...)
- **Macro features** (DXY, Oil, S&P500, VIX, US10Y, Silver, Gold/Silver ratio)
- **News sentiment analysis** (keyword-weighted, có thể swap sang FinBERT)
- **Multi-source news fetcher** (NewsAPI + RSS feeds)

## 📂 Cấu trúc

```
gold_predictor/
├── data/                  # Cached data (master.csv, featured.csv)
├── models/
│   ├── predictor.py       # Multi-horizon ensemble model
│   └── ensemble.pkl       # Trained model artifact
├── utils/
│   ├── data_loader.py     # Crawl giá vàng + macro (Yahoo Finance + fallback)
│   ├── features.py        # Technical indicators + feature engineering
│   ├── news_fetcher.py    # Fetch tin tức (NewsAPI + RSS)
│   ├── news_sentiment.py  # Sentiment scoring
│   └── dashboard.py       # Generate HTML dashboard
├── reports/
│   ├── latest.json        # Report dạng JSON
│   └── dashboard.html     # Dashboard tương tác
├── predict_pipeline.py    # Pipeline tổng hợp (chạy file này)
└── README.md
```

## 🚀 Cài đặt

```bash
pip install yfinance scikit-learn xgboost lightgbm pandas numpy requests joblib
```

## 💡 Cách dùng

### 1. Chạy pipeline đầy đủ (khuyến nghị)
```bash
python predict_pipeline.py
```
Sẽ tự động:
1. Crawl giá vàng + macro 2015 → hôm nay
2. Tính 72 features
3. Load model có sẵn (hoặc train mới)
4. Fetch tin tức + sentiment
5. Predict 8 horizons (1d → 365d)
6. Adjust với sentiment
7. Xuất JSON + dashboard HTML

### 2. Train lại model
```python
from predict_pipeline import GoldPredictionPipeline
pipeline = GoldPredictionPipeline(retrain=True)
report = pipeline.run()
```

### 3. Dùng API key NewsAPI để có tin thật
Đăng ký free tại https://newsapi.org → 100 req/ngày
```python
pipeline = GoldPredictionPipeline(newsapi_key='YOUR_KEY')
```

### 4. Chỉ muốn predict, không train lại
```python
from models.predictor import MultiHorizonGoldPredictor
predictor = MultiHorizonGoldPredictor.load('models/ensemble.pkl')
predictions = predictor.predict(featured_df)
```

## 📊 Output

8 dự đoán cho các horizons:

| Khung | Horizons | Dùng cho |
|-------|----------|----------|
| **Ngắn hạn** | 1d, 3d, 7d | Trade ngắn, swing |
| **Trung hạn** | 30d, 60d, 90d | Position trading |
| **Dài hạn** | 180d, 365d | Investment |

Mỗi prediction gồm:
- `predicted_price_usd` — Giá USD/oz dự đoán
- `predicted_price_sjc_vnd` — Quy đổi SJC triệu VND/lượng
- `predicted_return_pct` — % thay đổi
- `direction` — TĂNG / GIẢM / ĐI NGANG
- `confidence` — 0-1, dựa trên direction accuracy & R²
- `direction_accuracy` — % dự đoán đúng hướng trên validation
- `ml_only_return` — Return chỉ từ ML model
- `sentiment_adj` — Điều chỉnh từ news sentiment

## ⚠️ Lưu ý quan trọng

1. **Direction accuracy ngắn hạn ~50%** — Đây là thực tế của thị trường (random walk hypothesis). Đừng kỳ vọng 90% accuracy ở 1-7 ngày.

2. **Long-term accuracy cao hơn (60-95%)** — Vì model bắt được xu hướng dài hạn (lạm phát, chu kỳ Fed, geopolitical stable trends).

3. **Synthetic data fallback** — Khi không có internet, code dùng synthetic data calibrated theo giá vàng thật. Production ở máy có internet sẽ tự động lấy data thật từ Yahoo Finance.

4. **News sentiment chỉ là 1 trong nhiều inputs** — Trọng số sentiment thấp (1-4%) so với fundamental ML signal.

5. **KHÔNG PHẢI LỜI KHUYÊN ĐẦU TƯ** — Đây là tool research. Quyết định đầu tư cần thêm phân tích, quản lý rủi ro, diversification.

## 🔄 Update daily

Chạy hàng ngày để cập nhật:
```bash
# Cron job (Linux/Mac)
0 8 * * * cd /path/to/gold_predictor && python predict_pipeline.py

# Windows Task Scheduler hoặc chạy thủ công
```

## 🎯 Roadmap nâng cấp

- [ ] Thay keyword sentiment bằng FinBERT (`yiyanghkust/finbert-tone`)
- [ ] Thêm LSTM cho time-series deep learning
- [ ] Tích hợp on-chain data (gold ETF flows, COMEX positioning)
- [ ] Backtest framework với walk-forward validation
- [ ] Alert system khi prediction vượt threshold
- [ ] Multi-asset extension (silver, platinum, palladium)
