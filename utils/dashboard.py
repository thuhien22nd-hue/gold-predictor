"""
Generate HTML Dashboard từ report JSON
Design: dark luxe gold theme với Chart.js
"""
import json
from pathlib import Path


def generate_dashboard(report_path='./reports/latest.json',
                      output_path='./reports/dashboard.html'):
    with open(report_path) as f:
        data = json.load(f)
    
    data_json = json.dumps(data, default=str)
    
    html = '''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Gold Predictor — AI Forecast Dashboard</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;700&family=JetBrains+Mono:wght@400;600&family=Manrope:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.js"></script>
<style>
* { margin:0; padding:0; box-sizing:border-box; }
:root {
  --bg-0: #0a0908;
  --bg-1: #14110f;
  --bg-2: #1a1614;
  --gold: #d4af37;
  --gold-bright: #f4cf6c;
  --gold-deep: #8b7016;
  --bull: #4ade80;
  --bear: #f87171;
  --neutral: #94a3b8;
  --text-1: #f5f1ea;
  --text-2: #a9a298;
  --text-3: #6b6358;
  --border: rgba(212,175,55,0.15);
  --border-strong: rgba(212,175,55,0.35);
}
html, body {
  background: var(--bg-0);
  color: var(--text-1);
  font-family: 'Manrope', sans-serif;
  font-weight: 300;
  min-height: 100vh;
  overflow-x: hidden;
}
body::before {
  content: ''; position: fixed; inset: 0;
  background:
    radial-gradient(ellipse 80% 50% at 50% 0%, rgba(212,175,55,0.08), transparent 70%),
    radial-gradient(ellipse 60% 40% at 100% 100%, rgba(139,112,22,0.05), transparent 70%);
  pointer-events: none; z-index: 0;
}
body::after {
  content: ''; position: fixed; inset: 0; opacity: 0.4;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0.04 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  pointer-events: none; z-index: 0;
}
.container { position: relative; z-index: 1; max-width: 1500px; margin: 0 auto; padding: 40px 32px 80px; }

/* HEADER */
.header { display: flex; justify-content: space-between; align-items: flex-end; padding-bottom: 32px; border-bottom: 1px solid var(--border); margin-bottom: 40px; }
.brand { display: flex; flex-direction: column; gap: 6px; }
.brand-icon { display: inline-flex; align-items: center; gap: 12px; }
.brand-icon::before {
  content: ''; width: 8px; height: 8px; border-radius: 50%;
  background: var(--gold); box-shadow: 0 0 12px var(--gold-bright);
  animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse { 0%,100% {opacity:1; transform:scale(1);} 50% {opacity:0.6; transform:scale(1.3);} }
.brand-label { font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--gold); font-weight: 600; }
.brand-title { font-family: 'Cormorant Garamond', serif; font-size: 56px; line-height: 1; font-weight: 500; letter-spacing: -0.02em; background: linear-gradient(135deg, #fff 0%, var(--gold-bright) 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.brand-tagline { font-size: 13px; color: var(--text-2); margin-top: 8px; font-style: italic; }
.meta { text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--text-3); letter-spacing: 0.05em; }
.meta strong { color: var(--gold); font-weight: 600; display: block; margin-top: 4px; font-size: 13px; }

/* PRICE HERO */
.hero { display: grid; grid-template-columns: 1.2fr 1fr; gap: 32px; margin-bottom: 48px; }
.price-card { background: linear-gradient(145deg, var(--bg-1) 0%, var(--bg-2) 100%); border: 1px solid var(--border); border-radius: 4px; padding: 40px; position: relative; overflow: hidden; }
.price-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px; background: linear-gradient(90deg, transparent, var(--gold), transparent); }
.price-label { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--text-3); margin-bottom: 16px; }
.price-main { display: flex; align-items: baseline; gap: 8px; margin-bottom: 8px; }
.price-currency { font-family: 'Cormorant Garamond', serif; font-size: 28px; color: var(--gold); font-weight: 500; }
.price-value { font-family: 'Cormorant Garamond', serif; font-size: 88px; line-height: 0.9; font-weight: 500; color: var(--text-1); letter-spacing: -0.03em; font-feature-settings: 'tnum'; }
.price-unit { font-size: 14px; color: var(--text-2); margin-left: 8px; }
.price-secondary { display: flex; gap: 32px; padding-top: 24px; margin-top: 24px; border-top: 1px solid var(--border); }
.price-secondary-item { display: flex; flex-direction: column; gap: 4px; }
.price-secondary-label { font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--text-3); font-family: 'JetBrains Mono', monospace; }
.price-secondary-value { font-family: 'Cormorant Garamond', serif; font-size: 26px; font-weight: 500; color: var(--gold-bright); }

/* Sentiment card */
.sentiment-card { background: linear-gradient(145deg, var(--bg-1) 0%, var(--bg-2) 100%); border: 1px solid var(--border); border-radius: 4px; padding: 40px; display: flex; flex-direction: column; justify-content: space-between; }
.sentiment-header { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--text-3); }
.sentiment-meter { display: flex; flex-direction: column; gap: 16px; margin-top: 24px; }
.sentiment-bar { width: 100%; height: 6px; background: rgba(255,255,255,0.05); border-radius: 3px; position: relative; overflow: hidden; }
.sentiment-bar-fill { position: absolute; top: 0; bottom: 0; transition: all 0.6s ease; }
.sentiment-bar-zero { position: absolute; top: -3px; bottom: -3px; left: 50%; width: 1px; background: var(--text-3); }
.sentiment-label { font-family: 'Cormorant Garamond', serif; font-size: 64px; line-height: 1; font-weight: 500; letter-spacing: -0.02em; }
.sentiment-label.bullish { color: var(--bull); }
.sentiment-label.bearish { color: var(--bear); }
.sentiment-label.neutral { color: var(--neutral); }
.sentiment-score { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: var(--text-2); margin-top: 8px; letter-spacing: 0.05em; }

/* SECTION HEADERS */
.section { margin-bottom: 56px; }
.section-header { display: flex; align-items: baseline; gap: 24px; margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid var(--border); }
.section-num { font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--gold); letter-spacing: 0.2em; }
.section-title { font-family: 'Cormorant Garamond', serif; font-size: 36px; font-weight: 500; letter-spacing: -0.01em; }
.section-desc { margin-left: auto; font-size: 13px; color: var(--text-2); font-style: italic; }

/* PREDICTIONS GRID */
.horizon-group { margin-bottom: 32px; }
.horizon-group-label { font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--gold); margin-bottom: 12px; padding-left: 4px; }
.predictions-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }
.pred-card { background: var(--bg-1); border: 1px solid var(--border); border-radius: 4px; padding: 24px; transition: all 0.3s; position: relative; overflow: hidden; }
.pred-card:hover { border-color: var(--border-strong); transform: translateY(-2px); }
.pred-card::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; }
.pred-card.up::before { background: var(--bull); }
.pred-card.down::before { background: var(--bear); }
.pred-card.flat::before { background: var(--neutral); }
.pred-horizon { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.pred-horizon-name { font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.15em; text-transform: uppercase; color: var(--text-2); }
.pred-direction { font-family: 'JetBrains Mono', monospace; font-size: 10px; padding: 4px 10px; border-radius: 2px; letter-spacing: 0.15em; font-weight: 600; }
.pred-direction.up { background: rgba(74,222,128,0.1); color: var(--bull); border: 1px solid rgba(74,222,128,0.3); }
.pred-direction.down { background: rgba(248,113,113,0.1); color: var(--bear); border: 1px solid rgba(248,113,113,0.3); }
.pred-direction.flat { background: rgba(148,163,184,0.1); color: var(--neutral); border: 1px solid rgba(148,163,184,0.3); }
.pred-price { font-family: 'Cormorant Garamond', serif; font-size: 38px; font-weight: 500; line-height: 1; margin-bottom: 4px; letter-spacing: -0.02em; }
.pred-change { font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 600; }
.pred-change.up { color: var(--bull); }
.pred-change.down { color: var(--bear); }
.pred-change.flat { color: var(--neutral); }
.pred-meta { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding-top: 16px; margin-top: 16px; border-top: 1px solid var(--border); font-family: 'JetBrains Mono', monospace; font-size: 10px; }
.pred-meta-item { color: var(--text-3); }
.pred-meta-item span { color: var(--text-2); display: block; margin-top: 2px; }
.pred-sjc { color: var(--gold); font-size: 13px; margin-top: 4px; font-family: 'Cormorant Garamond', serif; font-weight: 500; }

/* CHART */
.chart-card { background: var(--bg-1); border: 1px solid var(--border); border-radius: 4px; padding: 32px; }
.chart-container { position: relative; height: 380px; }

/* TWO COL */
.two-col { display: grid; grid-template-columns: 1.3fr 1fr; gap: 24px; }

/* NEWS */
.news-list { display: flex; flex-direction: column; gap: 1px; background: var(--border); border: 1px solid var(--border); }
.news-item { background: var(--bg-1); padding: 18px 20px; display: flex; gap: 16px; align-items: flex-start; transition: background 0.2s; }
.news-item:hover { background: var(--bg-2); }
.news-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 6px; }
.news-dot.bull { background: var(--bull); box-shadow: 0 0 8px rgba(74,222,128,0.5); }
.news-dot.bear { background: var(--bear); box-shadow: 0 0 8px rgba(248,113,113,0.5); }
.news-dot.neutral { background: var(--neutral); }
.news-content { flex: 1; min-width: 0; }
.news-signal { font-family: 'JetBrains Mono', monospace; font-size: 9px; letter-spacing: 0.2em; padding: 2px 6px; border-radius: 2px; display: inline-block; margin-right: 8px; }
.news-signal.bull { background: rgba(74,222,128,0.15); color: var(--bull); }
.news-signal.bear { background: rgba(248,113,113,0.15); color: var(--bear); }
.news-signal.neutral { background: rgba(148,163,184,0.15); color: var(--neutral); }
.news-score { font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--text-3); }
.news-title { font-size: 14px; line-height: 1.4; margin-top: 6px; color: var(--text-1); font-weight: 400; }

/* FEATURES */
.features-card { background: var(--bg-1); border: 1px solid var(--border); border-radius: 4px; padding: 24px; }
.feature-row { display: grid; grid-template-columns: 1fr auto 80px; gap: 16px; align-items: center; padding: 10px 0; font-family: 'JetBrains Mono', monospace; font-size: 12px; }
.feature-name { color: var(--text-2); }
.feature-bar-bg { width: 200px; height: 4px; background: rgba(255,255,255,0.05); border-radius: 2px; overflow: hidden; }
.feature-bar-fill { height: 100%; background: linear-gradient(90deg, var(--gold-deep), var(--gold-bright)); border-radius: 2px; }
.feature-value { color: var(--gold); text-align: right; font-weight: 600; }

/* DISCLAIMER */
.disclaimer { background: var(--bg-1); border: 1px solid var(--border); border-radius: 4px; padding: 24px 28px; margin-top: 48px; font-size: 12px; line-height: 1.6; color: var(--text-2); }
.disclaimer strong { color: var(--gold); display: block; margin-bottom: 8px; font-family: 'JetBrains Mono', monospace; font-size: 10px; letter-spacing: 0.2em; text-transform: uppercase; }

@media (max-width: 900px) {
  .hero, .two-col { grid-template-columns: 1fr; }
  .brand-title { font-size: 38px; }
  .price-value { font-size: 56px; }
  .container { padding: 24px 20px; }
}
</style>
</head>
<body>
<div class="container">

<header class="header">
  <div class="brand">
    <span class="brand-icon"><span class="brand-label">AURUM • AI FORECAST SYSTEM</span></span>
    <h1 class="brand-title">Gold Predictor</h1>
    <p class="brand-tagline">Multi-horizon ensemble · Sentiment-aware · Updated daily</p>
  </div>
  <div class="meta">
    GENERATED <strong id="genTime">—</strong>
    DATA THROUGH <strong id="dataDate">—</strong>
    MODEL <strong>Ensemble v1.0</strong>
  </div>
</header>

<section class="hero">
  <div class="price-card">
    <div class="price-label">CURRENT GOLD PRICE — INTERNATIONAL</div>
    <div class="price-main">
      <span class="price-currency">$</span>
      <span class="price-value" id="priceUSD">—</span>
      <span class="price-unit">/oz</span>
    </div>
    <div class="price-secondary">
      <div class="price-secondary-item">
        <span class="price-secondary-label">SJC Vietnam</span>
        <span class="price-secondary-value" id="priceSJC">— triệu/lượng</span>
      </div>
      <div class="price-secondary-item">
        <span class="price-secondary-label">Articles analyzed</span>
        <span class="price-secondary-value" id="newsCount">—</span>
      </div>
    </div>
  </div>
  <div class="sentiment-card">
    <div class="sentiment-header">MARKET SENTIMENT — NEWS DRIVEN</div>
    <div>
      <div class="sentiment-label" id="sentLabel">—</div>
      <div class="sentiment-score" id="sentScore">score: —</div>
    </div>
    <div class="sentiment-meter">
      <div class="sentiment-bar">
        <div class="sentiment-bar-zero"></div>
        <div class="sentiment-bar-fill" id="sentBar"></div>
      </div>
      <div style="display:flex; justify-content:space-between; font-family: 'JetBrains Mono', monospace; font-size: 9px; color: var(--text-3); letter-spacing: 0.15em;">
        <span>BEARISH −1.0</span><span>NEUTRAL 0</span><span>BULLISH +1.0</span>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section-header">
    <span class="section-num">01</span>
    <h2 class="section-title">Forecast Horizons</h2>
    <span class="section-desc">ML ensemble + sentiment-adjusted predictions</span>
  </div>
  <div id="predictions"></div>
</section>

<section class="section">
  <div class="section-header">
    <span class="section-num">02</span>
    <h2 class="section-title">Price History · 12 Months</h2>
    <span class="section-desc">Recent price movement</span>
  </div>
  <div class="chart-card"><div class="chart-container"><canvas id="priceChart"></canvas></div></div>
</section>

<section class="section">
  <div class="two-col">
    <div>
      <div class="section-header">
        <span class="section-num">03</span>
        <h2 class="section-title">News Pulse</h2>
      </div>
      <div class="news-list" id="newsList"></div>
    </div>
    <div>
      <div class="section-header">
        <span class="section-num">04</span>
        <h2 class="section-title">Top Drivers</h2>
      </div>
      <div class="features-card" id="featuresList"></div>
    </div>
  </div>
</section>

<div class="disclaimer">
  <strong>DISCLAIMER · CẢNH BÁO RỦI RO</strong>
  Đây là output từ model machine learning, KHÔNG phải lời khuyên đầu tư. Giá vàng phụ thuộc vào nhiều yếu tố không thể dự đoán hoàn hảo (chính sách Fed, địa chính trị, khủng hoảng bất ngờ). Direction accuracy ngắn hạn ~50% là bình thường — thị trường gần như random walk ở khung này. Predictions ngắn hạn (1-30 ngày) chỉ nên dùng tham khảo. Predictions dài hạn (180-365 ngày) có độ tin cậy cao hơn do bắt được xu hướng lớn. Luôn diversify và quản lý rủi ro.
</div>

</div>

<script>
const REPORT = ''' + data_json + ''';

function $(id) { return document.getElementById(id); }
function fmt(n, d=2) { return n==null||isNaN(n) ? '—' : Number(n).toLocaleString('en-US', {minimumFractionDigits:d, maximumFractionDigits:d}); }

// Header meta
$('genTime').textContent = REPORT.generated_at.slice(0,16).replace('T', ' ');
$('dataDate').textContent = REPORT.last_data_date;

// Price
$('priceUSD').textContent = fmt(REPORT.current_price_usd_per_oz, 2);
$('priceSJC').textContent = fmt(REPORT.current_price_sjc_vnd, 2) + ' triệu/lượng';
$('newsCount').textContent = REPORT.overall_sentiment.article_count;

// Sentiment
const sent = REPORT.overall_sentiment;
const sentEl = $('sentLabel');
sentEl.textContent = sent.label;
sentEl.className = 'sentiment-label ' + sent.label.toLowerCase();
$('sentScore').textContent = `score: ${sent.score >= 0 ? '+' : ''}${sent.score.toFixed(3)} · n=${sent.article_count} articles`;

const sentBar = $('sentBar');
const pct = Math.abs(sent.score) * 50;
if (sent.score >= 0) {
  sentBar.style.left = '50%';
  sentBar.style.width = pct + '%';
  sentBar.style.background = 'linear-gradient(90deg, var(--neutral), var(--bull))';
} else {
  sentBar.style.left = (50 - pct) + '%';
  sentBar.style.width = pct + '%';
  sentBar.style.background = 'linear-gradient(90deg, var(--bear), var(--neutral))';
}
sentBar.style.height = '6px';

// Predictions
const HORIZON_GROUPS = {
  'NGẮN HẠN · SHORT TERM': ['short_1d', 'short_3d', 'short_7d'],
  'TRUNG HẠN · MEDIUM TERM': ['medium_30d', 'medium_60d', 'medium_90d'],
  'DÀI HẠN · LONG TERM': ['long_180d', 'long_365d'],
};
const HORIZON_LABEL = {
  short_1d: '1 NGÀY', short_3d: '3 NGÀY', short_7d: '7 NGÀY',
  medium_30d: '30 NGÀY', medium_60d: '60 NGÀY', medium_90d: '90 NGÀY',
  long_180d: '6 THÁNG', long_365d: '12 THÁNG',
};

const predEl = $('predictions');
for (const [groupName, horizons] of Object.entries(HORIZON_GROUPS)) {
  const group = document.createElement('div');
  group.className = 'horizon-group';
  group.innerHTML = `<div class="horizon-group-label">${groupName}</div><div class="predictions-row" id="row-${groupName}"></div>`;
  predEl.appendChild(group);
  
  const row = group.querySelector('.predictions-row');
  horizons.forEach(h => {
    const p = REPORT.predictions[h];
    if (!p) return;
    const dir = p.direction === 'TĂNG' ? 'up' : (p.direction === 'GIẢM' ? 'down' : 'flat');
    const arrow = dir === 'up' ? '▲' : (dir === 'down' ? '▼' : '◆');
    const card = document.createElement('div');
    card.className = `pred-card ${dir}`;
    card.innerHTML = `
      <div class="pred-horizon">
        <span class="pred-horizon-name">${HORIZON_LABEL[h]}</span>
        <span class="pred-direction ${dir}">${arrow} ${p.direction}</span>
      </div>
      <div class="pred-price">$${fmt(p.predicted_price_usd, 2)}</div>
      <div class="pred-change ${dir}">${p.predicted_return_pct >= 0 ? '+' : ''}${p.predicted_return_pct.toFixed(2)}%</div>
      <div class="pred-sjc">SJC ≈ ${fmt(p.predicted_price_sjc_vnd, 2)} triệu/lượng</div>
      <div class="pred-meta">
        <div class="pred-meta-item">CONFIDENCE<span>${(p.confidence*100).toFixed(0)}%</span></div>
        <div class="pred-meta-item">DIR ACC<span>${p.direction_accuracy.toFixed(1)}%</span></div>
        <div class="pred-meta-item">ML ONLY<span>${p.ml_return_pct >= 0 ? '+' : ''}${p.ml_return_pct.toFixed(2)}%</span></div>
        <div class="pred-meta-item">SENT ADJ<span>${p.sentiment_adj_pct >= 0 ? '+' : ''}${p.sentiment_adj_pct.toFixed(2)}%</span></div>
      </div>
    `;
    row.appendChild(card);
  });
}

// Price Chart
const ctx = document.getElementById('priceChart').getContext('2d');
const grad = ctx.createLinearGradient(0, 0, 0, 380);
grad.addColorStop(0, 'rgba(212,175,55,0.4)');
grad.addColorStop(1, 'rgba(212,175,55,0)');

new Chart(ctx, {
  type: 'line',
  data: {
    labels: REPORT.price_history.map(d => d.date),
    datasets: [{
      label: 'Gold Price (USD/oz)',
      data: REPORT.price_history.map(d => d.price),
      borderColor: '#d4af37',
      backgroundColor: grad,
      borderWidth: 2,
      fill: true,
      tension: 0.3,
      pointRadius: 0,
      pointHoverRadius: 5,
      pointHoverBackgroundColor: '#f4cf6c',
      pointHoverBorderColor: '#fff',
      pointHoverBorderWidth: 2,
    }]
  },
  options: {
    responsive: true, maintainAspectRatio: false,
    interaction: { intersect: false, mode: 'index' },
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: 'rgba(20,17,15,0.95)',
        titleColor: '#d4af37', bodyColor: '#f5f1ea',
        borderColor: 'rgba(212,175,55,0.3)', borderWidth: 1,
        padding: 12, displayColors: false,
        titleFont: { family: 'JetBrains Mono', size: 11 },
        bodyFont: { family: 'JetBrains Mono', size: 13 },
        callbacks: { label: ctx => `$${ctx.parsed.y.toFixed(2)}/oz` }
      }
    },
    scales: {
      x: { grid: {color: 'rgba(212,175,55,0.05)'}, ticks: {color: '#6b6358', font: {family:'JetBrains Mono',size:10}, maxTicksLimit: 12} },
      y: { grid: {color: 'rgba(212,175,55,0.05)'}, ticks: {color: '#6b6358', font: {family:'JetBrains Mono',size:10}, callback: v => '$'+v} }
    }
  }
});

// News list
const newsEl = $('newsList');
REPORT.news.forEach(n => {
  const sig = n.signal.toLowerCase();
  const item = document.createElement('div');
  item.className = 'news-item';
  item.innerHTML = `
    <div class="news-dot ${sig}"></div>
    <div class="news-content">
      <span class="news-signal ${sig}">${n.signal}</span>
      <span class="news-score">score: ${n.sentiment >= 0 ? '+' : ''}${n.sentiment.toFixed(2)}</span>
      <div class="news-title">${n.title}</div>
    </div>
  `;
  newsEl.appendChild(item);
});

// Features
const featEl = $('featuresList');
const maxImp = Math.max(...REPORT.top_features.map(f => f.importance));
REPORT.top_features.slice(0, 12).forEach(f => {
  const pct = (f.importance / maxImp * 100).toFixed(0);
  const row = document.createElement('div');
  row.className = 'feature-row';
  row.innerHTML = `
    <span class="feature-name">${f.feature}</span>
    <div class="feature-bar-bg"><div class="feature-bar-fill" style="width:${pct}%"></div></div>
    <span class="feature-value">${f.importance.toFixed(4)}</span>
  `;
  featEl.appendChild(row);
});
</script>
</body>
</html>'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"✓ Dashboard generated: {output_path}")
    return output_path


if __name__ == '__main__':
    generate_dashboard()
