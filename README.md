# 🤖 Morning Secretary — Personal Discord Briefing Bot

A Python-powered personal assistant bot that delivers a daily morning briefing to your Discord server. Built with automation, multi-API orchestration, and AI commentary in mind.

---

## ✨ Features

- 🌤️ **Weather Report** — Real-time weather for your current location (via IP geolocation + Open-Meteo)
- 📊 **Market Summary** — Live prices and daily change for VOO, GLD, and the Magnificent 7 stocks
- 📰 **News Headlines** — Latest headlines from Bangkok Post, BBC World, TechCrunch, and The Verge
- 📅 **Holidays** — Thai public holidays (full 2026 calendar) + US holidays
- 🔔 **Daily Reminders** — Set personal reminders via Discord commands, shown at the top of every briefing
- 🤖 **AI Commentary** — Powered by OpenRouter, analyzes weather, markets, and news to give you smart daily insights
- ⏰ **Scheduled Briefing** — Automatically sends every morning at 07:30 (Asia/Bangkok)
- 💬 **On-Demand Commands** — Trigger the briefing or manage reminders anytime via Discord

---

## 🛠️ Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.11+ |
| Discord Bot | discord.py |
| Scheduler | APScheduler |
| Weather API | Open-Meteo (free, no key) |
| Geolocation | ipapi.co (free, no key) |
| Stock Data | yfinance |
| News | feedparser (RSS) |
| Holidays | Nager.Date API + hardcoded Thai calendar |
| AI Commentary | OpenRouter (openrouter/owl-alpha) |

---

## 💬 Discord Commands

| Command | Description |
|---|---|
| `!briefing` | Get the full morning briefing on demand |
| `!remind DD Mon YYYY HH:MM Text` | Add a reminder (e.g. `!remind 29 May 2026 09:00 Team meeting`) |
| `!reminders` | List all upcoming reminders |
| `!cancel N` | Cancel a reminder by number |
| `!help` | Show all available commands |

---

## 📁 Project Structure

```
my-secretary-bot/
├── fetchers/
│   ├── __init__.py
│   ├── weather.py       # Open-Meteo + IP geolocation
│   ├── stocks.py        # yfinance — VOO, GLD, Magnificent 7
│   ├── news.py          # RSS feeds
│   └── holidays.py      # Thai + US public holidays
├── discord_bot.py       # Core send function
├── main.py              # Assembles full briefing message
├── scheduler.py         # APScheduler + Discord command handler
├── summarizer.py        # OpenRouter AI commentary
├── reminders.py         # Reminder storage helpers
├── reminders.json       # Local reminder data
├── requirements.txt
└── .env                 # API keys (not committed)
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/my-secretary-bot.git
cd my-secretary-bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

Create a `.env` file in the project root:

```env
DISCORD_BOT_TOKEN=your_discord_bot_token
DISCORD_CHANNEL_ID=your_channel_id
OPENROUTER_API_KEY=your_openrouter_api_key
```

### 4. Run the bot

```bash
python scheduler.py
```

---

## 🔧 Configuration

- **Briefing time** — Change `hour=7, minute=30` in `scheduler.py` to your preferred time
- **Timezone** — Change `timezone="Asia/Bangkok"` in `scheduler.py`
- **Stocks** — Edit the `SYMBOLS` dict in `fetchers/stocks.py`
- **News sources** — Edit the `FEEDS` dict in `fetchers/news.py`
- **Thai holidays** — Update `THAI_HOLIDAYS_2026` in `fetchers/holidays.py` each year

---

## 📌 Notes

- Stock market data may be delayed depending on yfinance availability
- The bot requires **Message Content Intent** enabled in the Discord Developer Portal
- Reminders are stored locally in `reminders.json` — back this up if needed
- Designed for deployment on any always-on machine or cloud VM (e.g. Oracle Cloud Free Tier)

---

## 📄 License

MIT — feel free to fork and adapt for your own use.