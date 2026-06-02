import discord
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID"))


async def send_briefing(message: str):
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        channel = await client.fetch_channel(CHANNEL_ID)
        if channel:
            if len(message) <= 2000:
                await channel.send(message)
            else:
                chunks = [message[i:i+2000] for i in range(0, len(message), 2000)]
                for chunk in chunks:
                    await channel.send(chunk)
        await client.close()

    await client.start(TOKEN)


if __name__ == "__main__":
    test_message = "👋 Morning Secretary bot is online and working!"
    asyncio.run(send_briefing(test_message))