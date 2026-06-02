import asyncio
from fetchers.weather import fetch_weather
from fetchers.stocks import fetch_stocks
from fetchers.news import fetch_news
from fetchers.holidays import fetch_holidays
from summarizer import generate_commentary
from discord_bot import send_briefing
from datetime import datetime
from reminders import load_reminders


def format_briefing() -> str:
    now = datetime.now()
    date_str = now.strftime("%A, %d %B %Y")

    sections = []

    # Fetch all data first so we can pass to AI too
    weather = None
    stocks = []
    news = {}
    holidays = {"today": [], "upcoming": []}

    # Header
    sections.append(f"📋 **Morning Briefing — {date_str}**")
    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # Reminders for today
    try:
        reminders = load_reminders()
        today_str = now.strftime("%Y-%m-%d")
        today_reminders = [r for r in reminders if r["datetime"].startswith(today_str)]
        if today_reminders:
            reminder_lines = "\n".join([
                f"  ⏰ **{datetime.strptime(r['datetime'], '%Y-%m-%d %H:%M').strftime('%H:%M')}** — {r['text']}"
                for r in today_reminders
            ])
            sections.append(f"🔔 **Today's Reminders**\n{reminder_lines}")
        else:
            sections.append("🔔 **Today's Reminders** — No reminders for today")
    except Exception as e:
        sections.append(f"🔔 **Reminders** — Error: {e}")

    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # Weather
    try:
        weather = fetch_weather()
        sections.append(
            f"🌤️ **Weather in {weather['city']}**\n"
            f"{weather['description']}\n"
            f"🌡️ {weather['temperature']}°C (feels like {weather['feels_like']}°C)  "
            f"↑{weather['temp_max']}°C / ↓{weather['temp_min']}°C\n"
            f"💧 Humidity: {weather['humidity']}%  |  💨 Wind: {weather['wind_speed']} km/h\n"
            f"☔ Rain chance: {weather['rain_chance']}%"
        )
    except Exception as e:
        sections.append(f"🌤️ **Weather** — Error: {e}")

    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # Holidays
    try:
        holidays = fetch_holidays()
        if holidays["today"]:
            today_names = ", ".join([f"{h['name']} [{h['country']}]" for h in holidays["today"]])
            sections.append(f"🎉 **Today's Holiday:** {today_names}")
        if holidays["upcoming"]:
            upcoming_lines = "\n".join([
                f"  • {h['name']} [{h['country']}] — {h['date']} (in {h['days_until']} day{'s' if h['days_until'] > 1 else ''})"
                for h in holidays["upcoming"]
            ])
            sections.append(f"📅 **Upcoming Holidays (7 days)**\n{upcoming_lines}")
        if not holidays["today"] and not holidays["upcoming"]:
            sections.append("📅 **Holidays** — No holidays today or in the next 7 days")
    except Exception as e:
        sections.append(f"📅 **Holidays** — Error: {e}")

    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # Stocks
    try:
        stocks = fetch_stocks()
        stock_lines = []
        for s in stocks:
            if s.get("price") is None:
                stock_lines.append(f"  • {s['name']}: unavailable")
            else:
                sign = "+" if s["change"] >= 0 else ""
                stock_lines.append(
                    f"  {s['trend']} **{s['name']}** ({s['symbol']}): "
                    f"${s['price']:,.2f}  `{sign}{s['change']} ({sign}{s['change_pct']}%)`"
                )
        sections.append("📊 **Markets**\n" + "\n".join(stock_lines))
    except Exception as e:
        sections.append(f"📊 **Markets** — Error: {e}")

    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # News
    try:
        news = fetch_news()
        for category, items in news.items():
            emoji = {
                "Thailand": "🇹🇭",
                "World": "🌍",
                "Technology": "💻",
                "Tech (The Verge)": "⚡",
            }.get(category, "📰")

            headlines = "\n".join([
                f"  • {item['title']}\n    <{item['link']}>"
                for item in items
            ])
            sections.append(f"{emoji} **{category} News**\n{headlines}")
            sections.append("─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─")
    except Exception as e:
        sections.append(f"📰 **News** — Error: {e}")

    sections.append("━━━━━━━━━━━━━━━━━━━━━━━━")

    # AI Commentary
    try:
        print("Generating AI commentary...")
        commentary = generate_commentary(weather, stocks, news, holidays)
        sections.append(f"🤖 **AI Commentary**\n\n{commentary}")
    except Exception as e:
        sections.append(f"🤖 **AI Commentary** — Error: {e}")

    return "\n\n".join(sections)


async def main():
    print("Fetching data...")
    message = format_briefing()
    print("Sending to Discord...")
    await send_briefing(message)
    print("Done! ✅")


if __name__ == "__main__":
    asyncio.run(main())