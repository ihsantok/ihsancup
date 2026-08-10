from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from model import get_market_prediction

app = FastAPI(title="AI Economic Market Predictor")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.get("/api/predict/{ticker}")
def predict(ticker: str, days: int = 5):
    symbol = ticker.strip().upper()
    
    # Penanganan otomatis kode saham Indonesia (.JK)
    if len(symbol) == 4 and symbol.isalpha() and "." not in symbol:
        search_symbol = f"{symbol}.JK"
    else:
        search_symbol = symbol

    # Meneruskan jumlah hari proyeksi ke model AI
    result = get_market_prediction(search_symbol, days_ahead=days)
    
    if not result and search_symbol.endswith(".JK"):
        result = get_market_prediction(symbol, days_ahead=days)

    if not result:
        raise HTTPException(status_code=404, detail="Ticker pasar tidak ditemukan.")
    
    result["ticker"] = symbol
    return result