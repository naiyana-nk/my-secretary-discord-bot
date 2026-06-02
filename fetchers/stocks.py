import yfinance as yf


SYMBOLS = {
    "VOO (S&P 500 ETF)": "VOO",
    "Gold": "GC=F",
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Alphabet": "GOOGL",
    "Amazon": "AMZN",
    "Nvidia": "NVDA",
    "Meta": "META",
    "Tesla": "TSLA",
}


def fetch_stocks() -> list[dict]:
    results = []

    for name, symbol in SYMBOLS.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="2d")

            if hist.empty or len(hist) < 1:
                continue

            latest = hist["Close"].iloc[-1]
            prev = hist["Close"].iloc[-2] if len(hist) >= 2 else latest
            change = latest - prev
            change_pct = (change / prev) * 100

            results.append({
                "name": name,
                "symbol": symbol,
                "price": round(latest, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
                "trend": "📈" if change >= 0 else "📉",
            })

        except Exception as e:
            results.append({
                "name": name,
                "symbol": symbol,
                "price": None,
                "error": str(e),
            })

    return results


if __name__ == "__main__":
    stocks = fetch_stocks()
    print("📊 Market Summary\n")
    for s in stocks:
        if s.get("price") is None:
            print(f"  {s['name']} ({s['symbol']}): Error — {s.get('error')}")
        else:
            sign = "+" if s["change"] >= 0 else ""
            print(f"  {s['trend']} {s['name']} ({s['symbol']}): ${s['price']:,.2f}  {sign}{s['change']} ({sign}{s['change_pct']}%)")