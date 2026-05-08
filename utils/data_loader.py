"""
Data Loader - Crawl giá vàng quốc tế + chỉ số vĩ mô
Có fallback synthetic data khi không có internet
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class GoldDataLoader:
    """Load lịch sử giá vàng - có fallback synthetic"""
    
    def __init__(self, start_date='2015-01-01', end_date=None):
        self.start_date = start_date
        self.end_date = end_date or datetime.now().strftime('%Y-%m-%d')
        self.data = {}
    
    def try_yahoo_fetch(self):
        """Thử fetch từ Yahoo Finance"""
        try:
            import yfinance as yf
            tickers = {'gold': 'GC=F', 'usd_index': 'DX-Y.NYB', 'oil': 'CL=F',
                      'sp500': '^GSPC', 'silver': 'SI=F'}
            for name, t in tickers.items():
                df = yf.download(t, start=self.start_date, end=self.end_date,
                               progress=False, auto_adjust=True)
                if not df.empty:
                    if isinstance(df.columns, pd.MultiIndex):
                        df.columns = df.columns.get_level_values(0)
                    self.data[name] = df
            if 'gold' in self.data and len(self.data['gold']) > 100:
                print("✓ Lấy được data thật từ Yahoo Finance")
                return True
        except Exception as e:
            print(f"⚠ Yahoo fail: {str(e)[:80]}")
        return False
    
    def generate_synthetic(self):
        """Generate data realistic cho demo"""
        np.random.seed(42)
        dates = pd.date_range(self.start_date, self.end_date, freq='B')
        n = len(dates)
        
        # Gold: target end ~$3000 from $1200 over ~11 years (realistic)
        # ln(3000/1200) / 11 ≈ 8.3% drift, vol ~14%
        initial_gold = 1200
        target_drift = np.log(3000/1200) / (n/252)  # ~8.3%
        annual_vol = 0.14
        dt = 1/252
        rand_returns = np.random.normal(target_drift*dt, annual_vol*np.sqrt(dt), n)
        cycle = 0.00003 * np.sin(np.arange(n) * 2*np.pi / (252*4))
        
        shocks = np.zeros(n)
        for idx in [int(n*0.4), int(n*0.55), int(n*0.62), int(n*0.85)]:
            if idx < n:
                shock_len = min(15, n - idx)
                shocks[idx:idx+shock_len] += np.random.uniform(0.0003, 0.0008, shock_len)
        
        log_returns = rand_returns + cycle + shocks
        gold_close = initial_gold * np.exp(np.cumsum(log_returns))
        # Force scale về target $3000 (giữ shape, normalize endpoint)
        target_end = 3000 + np.random.uniform(-100, 100)
        gold_close = gold_close * (target_end / gold_close[-1]) ** np.linspace(0, 1, n)
        
        intraday_vol = 0.008
        gold_open = gold_close * (1 + np.random.normal(0, intraday_vol/2, n))
        gold_high = np.maximum(gold_open, gold_close) * (1 + np.abs(np.random.normal(0, intraday_vol, n)))
        gold_low = np.minimum(gold_open, gold_close) * (1 - np.abs(np.random.normal(0, intraday_vol, n)))
        gold_volume = np.random.lognormal(11, 0.5, n).astype(int)
        
        # Các tài sản tương quan
        dxy_returns = -0.4 * log_returns + np.random.normal(0, 0.005, n)
        dxy = np.clip(95 * np.exp(np.cumsum(dxy_returns)), 85, 115)
        
        oil_returns = 0.2 * log_returns + np.random.normal(0, 0.02, n)
        oil = np.clip(50 * np.exp(np.cumsum(oil_returns)), 20, 130)
        
        sp500_returns = np.random.normal(0.10/252, 0.18/np.sqrt(252), n) - 0.1*shocks
        sp500 = 2000 * np.exp(np.cumsum(sp500_returns))
        
        vix = np.clip(18 + 8*np.abs(log_returns/log_returns.std()) + np.random.normal(0, 2, n), 10, 80)
        us10y = np.clip(2.5 + np.cumsum(np.random.normal(0, 0.02, n)), 0.5, 5.5)
        
        silver_returns = 0.85 * log_returns + np.random.normal(0, 0.01, n)
        silver = 16 * np.exp(np.cumsum(silver_returns))
        
        df = pd.DataFrame({
            'gold_open': gold_open, 'gold_high': gold_high, 'gold_low': gold_low,
            'gold_close': gold_close, 'gold_volume': gold_volume,
            'dxy_close': dxy, 'oil_close': oil, 'sp500_close': sp500,
            'vix_close': vix, 'us10y_close': us10y, 'silver_close': silver,
        }, index=dates)
        
        print(f"✓ Synthetic data: {len(df)} days, gold {df['gold_close'].iloc[0]:.0f} → {df['gold_close'].iloc[-1]:.0f}")
        return df
    
    def build_master_df(self):
        if self.try_yahoo_fetch() and 'gold' in self.data:
            gold = self.data['gold'][['Open','High','Low','Close','Volume']].copy()
            gold.columns = ['gold_open','gold_high','gold_low','gold_close','gold_volume']
            master = gold.copy()
            for k, c in [('usd_index','dxy_close'),('oil','oil_close'),
                        ('sp500','sp500_close'),('silver','silver_close')]:
                if k in self.data:
                    master[c] = self.data[k]['Close']
            return master.ffill().bfill().dropna()
        else:
            print("→ Dùng synthetic data (ở máy có internet sẽ lấy data thật)")
            return self.generate_synthetic()
    
    @staticmethod
    def to_sjc_vnd(intl_price_usd_per_oz, usd_vnd=25500, premium=1.18):
        """Quy đổi USD/oz → VND/lượng SJC"""
        oz_to_luong = 31.1035 / 37.5
        return (intl_price_usd_per_oz / oz_to_luong) * usd_vnd * premium


if __name__ == '__main__':
    loader = GoldDataLoader(start_date='2015-01-01')
    master = loader.build_master_df()
    print(f"\n📊 Shape: {master.shape}")
    print(f"Period: {master.index[0].date()} → {master.index[-1].date()}")
    print(master.tail()[['gold_close','dxy_close','vix_close']].round(2))
    master.to_csv('./data/master.csv')
    print("✓ Saved master.csv")
