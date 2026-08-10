import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor

def get_market_prediction(ticker_symbol: str, days_ahead: int = 5):
    # 1. Unduh Data Historis Pasar (1 tahun terakhir)
    df = yf.Ticker(ticker_symbol).history(period="1y")
    if df.empty:
        return None

    # 2. Feature Engineering Ekonometrika
    df['Return'] = df['Close'].pct_change()
    df['SMA_10'] = df['Close'].rolling(window=10).mean()
    df['SMA_30'] = df['Close'].rolling(window=30).mean()
    df['Target'] = df['Close'].shift(-1) # Prediksi harga besok

    df_clean = df.dropna().copy()

    # 3. Fitur Prediktor (X) dan Variabel Target (y)
    features = ['Close', 'Return', 'SMA_10', 'SMA_30']
    X = df_clean[features]
    y = df_clean['Target']

    # 4. Pelatihan Model AI (Random Forest)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    # 5. Iterasi Prediksi ke Depan
    future_predictions = []
    last_row = df_clean[features].iloc[-1:].copy()

    for _ in range(days_ahead):
        pred_price = model.predict(last_row)[0]
        future_predictions.append(float(pred_price))
        
        # Update fitur sederhana untuk langkah iterasi berikutnya
        last_row['Close'] = pred_price
        last_row['SMA_10'] = (last_row['SMA_10'] * 9 + pred_price) / 10
        last_row['SMA_30'] = (last_row['SMA_30'] * 29 + pred_price) / 30

    # Persiapkan data output untuk grafik
    dates = [d.strftime('%Y-%m-%d') for d in df_clean.index[-30:]]
    historical_close = df_clean['Close'].iloc[-30:].tolist()

    return {
        "ticker": ticker_symbol,
        "historical_dates": dates,
        "historical_prices": historical_close,
        "predictions": future_predictions
    }