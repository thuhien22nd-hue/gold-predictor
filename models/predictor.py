"""
Gold Price Predictor - Multi-horizon Ensemble Model
Predicts gold price for short/medium/long-term horizons
Ensemble: XGBoost + LightGBM + Random Forest + Gradient Boosting
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
import lightgbm as lgb


class MultiHorizonGoldPredictor:
    """
    Predict gold price/direction at multiple horizons:
    - Short: 1, 3, 7 days
    - Medium: 30, 60, 90 days
    - Long: 180, 365 days
    
    Uses ensemble of 4 models, weighted by validation performance.
    """
    
    HORIZONS = {
        'short_1d': 1, 'short_3d': 3, 'short_7d': 7,
        'medium_30d': 30, 'medium_60d': 60, 'medium_90d': 90,
        'long_180d': 180, 'long_365d': 365,
    }
    
    def __init__(self, target_col='gold_close'):
        self.target_col = target_col
        self.models = {}      # {horizon: {model_name: model}}
        self.scalers = {}     # {horizon: StandardScaler}
        self.weights = {}     # {horizon: {model_name: weight}}
        self.feature_cols = None
        self.metrics = {}
    
    def prepare_xy(self, df, horizon):
        """Tạo X, y cho 1 horizon"""
        # Target: % change over horizon (predict % return, not absolute price)
        future_price = df[self.target_col].shift(-horizon)
        y = (future_price - df[self.target_col]) / df[self.target_col]
        
        # Features: tất cả trừ raw OHLCV của tương lai
        exclude = [self.target_col, 'gold_open', 'gold_high', 'gold_low', 'gold_volume']
        feature_cols = [c for c in df.columns if c not in exclude]
        X = df[feature_cols].copy()
        
        # Drop NaN từ shift
        valid = y.notna() & X.notna().all(axis=1)
        return X[valid], y[valid], feature_cols
    
    def train_horizon(self, df, horizon_name, horizon_days, val_size=0.15):
        """Train ensemble cho 1 horizon"""
        X, y, feat_cols = self.prepare_xy(df, horizon_days)
        
        if self.feature_cols is None:
            self.feature_cols = feat_cols
        
        # Time-series split (no shuffle)
        split = int(len(X) * (1 - val_size))
        X_train, X_val = X.iloc[:split], X.iloc[split:]
        y_train, y_val = y.iloc[:split], y.iloc[split:]
        
        # Scale
        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_val_s = scaler.transform(X_val)
        
        # === Train 4 models ===
        models = {
            'xgb': xgb.XGBRegressor(
                n_estimators=300, max_depth=5, learning_rate=0.03,
                subsample=0.8, colsample_bytree=0.8, random_state=42,
                early_stopping_rounds=20, verbosity=0),
            'lgb': lgb.LGBMRegressor(
                n_estimators=300, max_depth=5, learning_rate=0.03,
                subsample=0.8, colsample_bytree=0.8, random_state=42, verbosity=-1),
            'rf': RandomForestRegressor(
                n_estimators=200, max_depth=10, min_samples_leaf=5,
                random_state=42, n_jobs=-1),
            'gbr': GradientBoostingRegressor(
                n_estimators=200, max_depth=4, learning_rate=0.03,
                subsample=0.8, random_state=42),
        }
        
        scores = {}
        preds_val = {}
        for name, model in models.items():
            try:
                if name == 'xgb':
                    model.fit(X_train_s, y_train, eval_set=[(X_val_s, y_val)], verbose=False)
                else:
                    model.fit(X_train_s, y_train)
                pred = model.predict(X_val_s)
                preds_val[name] = pred
                mae = mean_absolute_error(y_val, pred)
                scores[name] = mae
            except Exception as e:
                print(f"    ⚠ {name} fail: {e}")
        
        # Weight inversely proportional to MAE
        if scores:
            inv = {k: 1/v for k, v in scores.items()}
            total = sum(inv.values())
            weights = {k: v/total for k, v in inv.items()}
        else:
            weights = {}
        
        # Ensemble prediction
        if preds_val:
            ensemble_pred = sum(weights[n] * preds_val[n] for n in preds_val)
            ens_mae = mean_absolute_error(y_val, ensemble_pred)
            ens_rmse = np.sqrt(mean_squared_error(y_val, ensemble_pred))
            ens_r2 = r2_score(y_val, ensemble_pred)
            
            # Direction accuracy (lên/xuống đúng)
            direction_acc = ((np.sign(ensemble_pred) == np.sign(y_val)).sum() / len(y_val))
        else:
            ens_mae = ens_rmse = ens_r2 = direction_acc = np.nan
        
        self.models[horizon_name] = models
        self.scalers[horizon_name] = scaler
        self.weights[horizon_name] = weights
        self.metrics[horizon_name] = {
            'mae': ens_mae, 'rmse': ens_rmse, 'r2': ens_r2,
            'direction_acc': direction_acc, 'individual': scores
        }
        
        return ens_mae, direction_acc
    
    def train_all(self, df):
        """Train tất cả horizons"""
        print("\n🎯 Training ensemble cho tất cả horizons...")
        print("="*65)
        for hname, hdays in self.HORIZONS.items():
            print(f"  Training {hname:15s} (h={hdays:3d}d)...", end=' ')
            mae, dir_acc = self.train_horizon(df, hname, hdays)
            print(f"MAE={mae:.4f} | Direction Acc={dir_acc:.1%}")
        print("="*65)
    
    def predict(self, df_latest):
        """
        Predict tại điểm dữ liệu mới nhất, tất cả horizons
        Returns: dict {horizon: {predicted_return, predicted_price, confidence}}
        """
        results = {}
        # Lấy row cuối cùng có đầy đủ features
        if self.feature_cols is None:
            return {}
        
        X_latest = df_latest[self.feature_cols].iloc[[-1]]
        current_price = df_latest[self.target_col].iloc[-1]
        
        for hname, hdays in self.HORIZONS.items():
            if hname not in self.models:
                continue
            scaler = self.scalers[hname]
            X_s = scaler.transform(X_latest)
            
            preds = []
            for mname, model in self.models[hname].items():
                if mname in self.weights[hname]:
                    p = model.predict(X_s)[0]
                    preds.append(self.weights[hname][mname] * p)
            
            pred_return = sum(preds)
            pred_price = current_price * (1 + pred_return)
            
            # Confidence dựa trên R² và direction accuracy
            metrics = self.metrics.get(hname, {})
            conf = max(0, metrics.get('direction_acc', 0.5)) * \
                   max(0, min(1, metrics.get('r2', 0) + 0.5))
            
            results[hname] = {
                'horizon_days': hdays,
                'current_price': current_price,
                'predicted_return': pred_return,
                'predicted_price': pred_price,
                'direction': 'TĂNG' if pred_return > 0.005 else ('GIẢM' if pred_return < -0.005 else 'ĐI NGANG'),
                'confidence': conf,
                'mae': metrics.get('mae', np.nan),
                'direction_acc': metrics.get('direction_acc', np.nan),
            }
        
        return results
    
    def feature_importance(self, horizon_name='medium_30d', top_n=15):
        """Lấy top features quan trọng từ XGBoost"""
        if horizon_name not in self.models:
            return None
        model = self.models[horizon_name].get('xgb')
        if model is None:
            return None
        imp = pd.Series(model.feature_importances_, index=self.feature_cols)
        return imp.sort_values(ascending=False).head(top_n)
    
    def save(self, path='./models/ensemble.pkl'):
        joblib.dump({
            'models': self.models, 'scalers': self.scalers,
            'weights': self.weights, 'feature_cols': self.feature_cols,
            'metrics': self.metrics, 'target_col': self.target_col,
        }, path)
        print(f"✓ Saved model → {path}")
    
    @classmethod
    def load(cls, path='./models/ensemble.pkl'):
        data = joblib.load(path)
        m = cls(target_col=data['target_col'])
        m.models = data['models']; m.scalers = data['scalers']
        m.weights = data['weights']; m.feature_cols = data['feature_cols']
        m.metrics = data['metrics']
        return m


if __name__ == '__main__':
    print("📥 Loading featured data...")
    df = pd.read_csv('./data/featured.csv',
                    index_col=0, parse_dates=True)
    print(f"   Shape: {df.shape}")
    
    predictor = MultiHorizonGoldPredictor()
    predictor.train_all(df)
    predictor.save()
    
    # Predict cho ngày mới nhất
    print("\n🔮 PREDICTIONS (từ ngày mới nhất):")
    print("="*75)
    preds = predictor.predict(df)
    print(f"{'Horizon':<15} {'Days':<6} {'Current':<10} {'Predict':<10} {'Δ%':<8} {'Direction':<10} {'Conf':<6}")
    print("-"*75)
    for hname, p in preds.items():
        print(f"{hname:<15} {p['horizon_days']:<6} "
              f"${p['current_price']:<9.2f} ${p['predicted_price']:<9.2f} "
              f"{p['predicted_return']*100:+6.2f}% {p['direction']:<10} "
              f"{p['confidence']:.2f}")
    
    # Feature importance
    print("\n🔥 TOP 15 FEATURES quan trọng nhất (medium 30d):")
    print("-"*50)
    imp = predictor.feature_importance('medium_30d', top_n=15)
    if imp is not None:
        for feat, score in imp.items():
            bar = '█' * int(score * 200)
            print(f"  {feat:<30} {score:.4f} {bar}")
