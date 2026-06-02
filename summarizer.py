import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "openrouter/owl-alpha"


def generate_commentary(weather: dict, stocks: list, news: dict, holidays: dict) -> str:
    # Format stocks for prompt
    stock_lines = []
    for s in stocks:
        if s.get("price"):
            sign = "+" if s["change"] >= 0 else ""
            stock_lines.append(
                f"{s['name']} ({s['symbol']}): ${s['price']:,.2f} {sign}{s['change_pct']}%"
            )

    # Format news headlines for prompt
    news_lines = []
    for category, items in news.items():
        for item in items:
            news_lines.append(f"[{category}] {item['title']}")

    # Format holidays
    holiday_lines = []
    for h in holidays.get("today", []):
        holiday_lines.append(f"Today: {h['name']} [{h['country']}]")
    for h in holidays.get("upcoming", []):
        holiday_lines.append(f"In {h['days_until']} day(s): {h['name']} [{h['country']}]")

    prompt = f"""You are a smart personal secretary giving a morning briefing to someone based in Bangkok, Thailand.
They work in web development and have an interest in tech and finance.
Be concise, insightful, and friendly. Use bullet points. No fluff.

Here is today's data:

WEATHER in {weather.get('city', 'Bangkok')}:
- Condition: {weather.get('description')}
- Temperature: {weather.get('temperature')}°C (feels like {weather.get('feels_like')}°C)
- High/Low: {weather.get('temp_max')}°C / {weather.get('temp_min')}°C
- Humidity: {weather.get('humidity')}%
- Rain chance: {weather.get('rain_chance')}%

MARKETS:
{chr(10).join(stock_lines)}

NEWS HEADLINES:
{chr(10).join(news_lines)}

HOLIDAYS:
{chr(10).join(holiday_lines) if holiday_lines else "No holidays today or upcoming"}

Please provide:
1. 🌤️ Weather advice — what to wear, bring umbrella, anything notable
2. 📊 Market insights — brief read on today's market, any notable moves
3. 📰 News highlights — pick the 3 most important headlines and explain why they matter
4. 💡 Thought or tip for the day — something useful, motivating, or interesting

Keep the whole response under 400 words. Write in English."""

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 600,
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    except Exception as e:
        return f"⚠️ AI commentary unavailable: {e}"


if __name__ == "__main__":
    from fetchers.weather import fetch_weather
    from fetchers.stocks import fetch_stocks
    from fetchers.news import fetch_news
    from fetchers.holidays import fetch_holidays

    print("Fetching data for test...")
    weather = fetch_weather()
    stocks = fetch_stocks()
    news = fetch_news()
    holidays = fetch_holidays()

    print("Generating commentary...\n")
    commentary = generate_commentary(weather, stocks, news, holidays)
    print(commentary)