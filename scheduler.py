import discord
import asyncio
import os
import json
from dotenv import load_dotenv
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from main import format_briefing

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID"))
REMINDERS_FILE = "reminders.json"


# ── Helpers ────────────────────────────────────────────────────────────────────

def format_dt_display(dt_str: str) -> str:
    """Convert internal YYYY-MM-DD HH:MM to display format 29 May 2026 HH:MM"""
    return datetime.strptime(dt_str, "%Y-%m-%d %H:%M").strftime("%d %b %Y %H:%M")


# ── Reminders storage ──────────────────────────────────────────────────────────

def load_reminders() -> list:
    if not os.path.exists(REMINDERS_FILE):
        return []
    with open(REMINDERS_FILE, "r") as f:
        return json.load(f)


def save_reminders(reminders: list):
    with open(REMINDERS_FILE, "w") as f:
        json.dump(reminders, f, indent=2)


# ── Bot setup ──────────────────────────────────────────────────────────────────

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
scheduler = AsyncIOScheduler()


# ── Scheduled daily briefing ───────────────────────────────────────────────────

async def send_daily_briefing():
    channel = await client.fetch_channel(CHANNEL_ID)
    if channel:
        print(f"[{datetime.now()}] Sending daily briefing...")
        message = format_briefing()
        if len(message) <= 2000:
            await channel.send(message)
        else:
            chunks = [message[i:i+2000] for i in range(0, len(message), 2000)]
            for chunk in chunks:
                await channel.send(chunk)


# ── Check reminders every minute ──────────────────────────────────────────────

async def check_reminders():
    reminders = load_reminders()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    triggered = []
    remaining = []

    for r in reminders:
        if r["datetime"] == now:
            triggered.append(r)
        else:
            remaining.append(r)

    if triggered:
        save_reminders(remaining)
        channel = await client.fetch_channel(CHANNEL_ID)
        for r in triggered:
            await channel.send(f"⏰ **Reminder:** {r['text']}")


# ── Bot events ─────────────────────────────────────────────────────────────────

@client.event
async def on_ready():
    print(f"✅ Bot logged in as {client.user}")

    # Daily briefing at 07:30 Bangkok time
    scheduler.add_job(
        send_daily_briefing,
        "cron",
        hour=7,
        minute=30,
        timezone="Asia/Bangkok",
    )

    # Check reminders every minute
    scheduler.add_job(check_reminders, "interval", minutes=1)

    scheduler.start()
    print("⏰ Scheduler started — daily briefing at 07:30 Asia/Bangkok")


@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # !briefing — get briefing on demand
    if message.content.strip() == "!briefing":
        await message.channel.send("⏳ Fetching your briefing...")
        briefing = format_briefing()
        if len(briefing) <= 2000:
            await message.channel.send(briefing)
        else:
            chunks = [briefing[i:i+2000] for i in range(0, len(briefing), 2000)]
            for chunk in chunks:
                await message.channel.send(chunk)

    # !remind DD Mon YYYY HH:MM Your reminder text
    # Example: !remind 29 May 2026 09:00 Team meeting
    elif message.content.startswith("!remind "):
        try:
            parts = message.content.split(" ", 5)
            # parts: ["!remind", "29", "May", "2026", "09:00", "text"]
            if len(parts) < 6:
                raise ValueError("Not enough arguments")

            date_str = f"{parts[1]} {parts[2]} {parts[3]}"
            time_str = parts[4]
            text = parts[5]

            # Validate and convert to internal format
            dt = datetime.strptime(f"{date_str} {time_str}", "%d %b %Y %H:%M")
            dt_str = dt.strftime("%Y-%m-%d %H:%M")

            reminders = load_reminders()
            reminders.append({"datetime": dt_str, "text": text})
            reminders.sort(key=lambda x: x["datetime"])
            save_reminders(reminders)

            await message.channel.send(
                f"✅ Reminder set for **{format_dt_display(dt_str)}** — {text}"
            )

        except ValueError:
            await message.channel.send(
                "❌ Invalid format. Use: `!remind DD Mon YYYY HH:MM Your reminder text`\n"
                "Example: `!remind 29 May 2026 09:00 Team meeting`"
            )

    # !reminder-list — list all upcoming reminders
    elif message.content.strip() == "!reminder-list":
        reminders = load_reminders()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        upcoming = [r for r in reminders if r["datetime"] >= now_str]
        if not upcoming:
            await message.channel.send("📭 No upcoming reminders.")
        else:
            lines = [
                f"`{i+1}.` **{format_dt_display(r['datetime'])}** — {r['text']}"
                for i, r in enumerate(upcoming)
            ]
            await message.channel.send("📅 **Your Reminders**\n" + "\n".join(lines))

    # !cancel N — cancel reminder by number
    elif message.content.startswith("!cancel "):
        try:
            index = int(message.content.split(" ")[1]) - 1
            reminders = load_reminders()
            if index < 0 or index >= len(reminders):
                raise IndexError
            removed = reminders.pop(index)
            save_reminders(reminders)
            await message.channel.send(
                f"🗑️ Cancelled: **{format_dt_display(removed['datetime'])}** — {removed['text']}"
            )
        except (ValueError, IndexError):
            await message.channel.send("❌ Invalid number. Use `!reminder-list` to see your list.")

    # !help — show available commands
    elif message.content.strip() == "!help":
        await message.channel.send(
            "🤖 **Morning Secretary Commands**\n\n"
            "`!briefing` — Get your morning briefing now\n"
            "`!remind DD Mon YYYY HH:MM Text` — Add a reminder\n"
            "Example: `!remind 29 May 2026 09:00 Team meeting`\n"
            "`!reminder-list` — List all upcoming reminders\n"
            "`!cancel N` — Cancel reminder by number\n"
            "`!help` — Show this message"
        )


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    client.run(TOKEN)