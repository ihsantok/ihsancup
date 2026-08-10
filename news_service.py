import concurrent.futures
from gnews import GNews
from textblob import TextBlob
from functools import lru_cache

# Menggunakan cache agar pencarian saham yang sama tidak mendownload berita berulang kali
@lru_cache(maxsize=32)
def fetch_news_raw(query: str):
    google_news = GNews(language='id', country='ID', max_results=3, period='7d')
    return google_news.get_news(query)

def get_ticker_news(ticker: str):
    """
    Mengambil berita terkini dengan batas waktu maksimal (timeout) 2 detik
    agar aplikasi tetap responsif dan tidak ngelag.
    """
    try:
        clean_ticker = ticker.replace('.JK', '')
        query = f"Saham {clean_ticker}"

        # Menggunakan ThreadPoolExecutor untuk memberi batas waktu eksekusi (Timeout)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(fetch_news_raw, query)
            # Jika dalam 2.5 detik berita belum selesai diunduh, langsung batalkan/skip
            news_items = future.result(timeout=2.5)

        parsed_news = []
        total_sentiment = 0

        for item in news_items:
            title = item.get('title', '')
            url = item.get('url', '#')
            publisher = item.get('publisher', {}).get('title', 'Sumber Berita')
            
            # Analisis Sentimen
            analysis = TextBlob(title)
            sentiment_score = analysis.sentiment.polarity
            
            if sentiment_score > 0.05:
                sentiment_label = "Positif"
            elif sentiment_score < -0.05:
                sentiment_label = "Negatif"
            else:
                sentiment_label = "Netral"

            total_sentiment += sentiment_score

            parsed_news.append({
                "title": title,
                "url": url,
                "publisher": publisher,
                "published_date": item.get('published date', ''),
                "sentiment": sentiment_label
            })

        avg_sentiment = total_sentiment / len(parsed_news) if parsed_news else 0
        
        return {
            "news": parsed_news,
            "overall_sentiment_score": round(avg_sentiment, 2),
            "overall_sentiment": "Positif" if avg_sentiment > 0.05 else ("Negatif" if avg_sentiment < -0.05 else "Netral")
        }
    except Exception as e:
        # Jika timeout atau error, kembalikan status netral dengan cepat tanpa membuat web freeze
        print(f"Sistem berita timeout/bypass: {e}")
        return {"news": [], "overall_sentiment_score": 0, "overall_sentiment": "Netral"}