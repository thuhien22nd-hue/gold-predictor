"""
Feature Engineering - Tạo technical indicators và features cho ML
"""
import pandas as pd
import numpy as np


class FeatureEngineer:
    """Tính các technical indicators và features từ giá"""
    
    @staticmethod
    def add_technical_indicators(df, price_col='gold_close'):
        """Thêm các chỉ báo kỹ thuật chuẩn"""
        df = df.copy()
        p = df[price_col]
        
        # === Returns ===
        df['return_1d'] = p.pct_change()
        df['return_5d'] = p.pct_change(5)
        df['return_20d'] = p.pct_change(20)
        df['log_return'] = np.log(p / p.shift(1))
        
        # === Moving Averages ===
        for w in [5, 10, 20, 50, 100, 200]:
            df[f'sma_{w}'] = p.rolling(w).mean()
            df[f'ema_{w}'] = p.ewm(span=w, adjust=False).mean()
        
        # MA crossovers (signal)
        df['sma_cross_50_200'] = (df['sma_50'] - df['sma_200']) / df['sma_200']  # Golden/Death cross
        df['price_vs_sma50'] = (p - df['sma_50']) / df['sma_50']
        df['price_vs_sma200'] = (p - df['sma_200']) / df['sma_200']
        
        # === RSI (Relative Strength Index) ===
        delta = p.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = -delta.where(delta < 0, 0).rolling(14).mean()
        rs = gain / (loss + 1e-10)
        df['rsi_14'] = 100 - (100 / (1 + rs))
        
        # === MACD ===
        ema12 = p.ewm(span=12, adjust=False).mean()
        ema26 = p.ewm(span=26, adjust=False).mean()
        df['macd'] = ema12 - ema26
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # === Bollinger Bands ===
        sma20 = p.rolling(20).mean()
        std20 = p.rolling(20).std()
        df['bb_upper'] = sma20 + 2*std20
        df['bb_lower'] = sma20 - 2*std20
        df['bb_pct'] = (p - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'] + 1e-10)
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / sma20
        
        # === Volatility ===
        df['volatility_20d'] = df['return_1d'].rolling(20).std() * np.sqrt(252)
        df['volatility_60d'] = df['return_1d'].rolling(60).std() * np.sqrt(252)
        
        # === ATR (Average True Range) ===
        if 'gold_high' in df.columns and 'gold_low' in df.columns:
            tr = pd.concat([
                df['gold_high'] - df['gold_low'],
                (df['gold_high'] - p.shift()).abs(),
                (df['gold_low'] - p.shift()).abs()
            ], axis=1).max(axis=1)
            df['atr_14'] = tr.rolling(14).mean()
        
        # === Stochastic Oscillator ===
        if 'gold_high' in df.columns:
            low14 = df['gold_low'].rolling(14).min()
            high14 = df['gold_high'].rolling(14).max()
            df['stoch_k'] = 100 * (p - low14) / (high14 - low14 + 1e-10)
            df['stoch_d'] = df['stoch_k'].rolling(3).mean()
        
        # === Momentum ===
        df['momentum_10'] = p / p.shift(10) - 1
        df['momentum_30'] = p / p.shift(30) - 1
        
        # === Volume features ===
        if 'gold_volume' in df.columns:
            df['volume_sma_20'] = df['gold_volume'].rolling(20).mean()
            df['volume_ratio'] = df['gold_volume'] / df['volume_sma_20']
        
        return df
    
    @staticmethod
    def add_macro_features(df):
        """Thêm các feature từ tài sản vĩ mô"""
        df = df.copy()
        
        # DXY changes (USD strength)
        if 'dxy_close' in df.columns:
            df['dxy_return_5d'] = df['dxy_close'].pct_change(5)
            df['dxy_return_20d'] = df['dxy_close'].pct_change(20)
            df['dxy_sma_50'] = df['dxy_close'].rolling(50).mean()
            df['dxy_vs_sma50'] = df['dxy_close'] / df['dxy_sma_50'] - 1
        
        # Real yield proxy (US10Y - inflation expectation)
        if 'us10y_close' in df.columns:
            df['us10y_change_5d'] = df['us10y_close'].diff(5)
            df['us10y_change_20d'] = df['us10y_close'].diff(20)
        
        # Risk sentiment from VIX
        if 'vix_close' in df.columns:
            df['vix_sma_20'] = df['vix_close'].rolling(20).mean()
            df['vix_spike'] = df['vix_close'] / df['vix_sma_20']
            df['vix_high_regime'] = (df['vix_close'] > 25).astype(int)
        
        # Gold/Silver ratio (key indicator)
        if 'silver_close' in df.columns:
            df['gold_silver_ratio'] = df['gold_close'] / df['silver_close']
            df['gsr_sma_50'] = df['gold_silver_ratio'].rolling(50).mean()
            df['gsr_deviation'] = df['gold_silver_ratio'] / df['gsr_sma_50'] - 1
        
        # Cross-asset correlations
        if 'sp500_close' in df.columns:
            df['sp500_return_20d'] = df['sp500_close'].pct_change(20)
        
        if 'oil_close' in df.columns:
            df['oil_return_20d'] = df['oil_close'].pct_change(20)
        
        return df
    
    @staticmethod
    def add_calendar_features(df):
        """Feature theo thời gian (mùa vụ vàng có pattern)"""
        df = df.copy()
        df['month'] = df.index.month
        df['day_of_week'] = df.index.dayofweek
        df['quarter'] = df.index.quarter
        # Q4 thường tăng vàng (Diwali, Christmas, mùa cưới Ấn Độ, TQ Tết)
        df['is_q4'] = (df.index.quarter == 4).astype(int)
        df['is_january'] = (df.index.month == 1).astype(int)
        return df
    
    @staticmethod
    def add_lag_features(df, col='gold_close', lags=[1, 2, 3, 5, 10, 20]):
        """Lag features cho ML"""
        df = df.copy()
        for lag in lags:
            df[f'{col}_lag_{lag}'] = df[col].shift(lag)
        return df
    
    @classmethod
    def build_features(cls, df):
        """Pipeline đầy đủ"""
        df = cls.add_technical_indicators(df)
        df = cls.add_macro_features(df)
        df = cls.add_calendar_features(df)
        df = cls.add_lag_features(df)
        return df.dropna()


if __name__ == '__main__':
    df = pd.read_csv('./data/master.csv', index_col=0, parse_dates=True)
    print(f"Input: {df.shape}")
    featured = FeatureEngineer.build_features(df)
    print(f"After features: {featured.shape}")
    print(f"Total features: {featured.shape[1]}")
    print(f"\nSample features:")
    print(featured[['gold_close','rsi_14','macd','bb_pct','volatility_20d']].tail())
    featured.to_csv('./data/featured.csv')
    print("\n✓ Saved data/featured.csv")
