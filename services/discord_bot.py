import asyncio
import logging
import discord
from discord.ext import commands
from ai_pipeline.model_inference import send_message
from dotenv import load_dotenv
import os

load_dotenv(override=True)
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    logging.info(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if bot.user not in message.mentions:
        return

    content = message.content.replace(f"<@{bot.user.id}>", "").strip()
    if not content:
        await message.reply("👋 Hi! Mention me with a message to chat.")
        return

    try:
        async with message.channel.typing():
            response = await asyncio.wait_for(
                send_message([{"type": "text", "text": content}]),
                timeout=30
            )

        if not response or not isinstance(response, str):
            response = "⚠️ Sorry, I couldn’t process that."

        await message.reply(response)

    except asyncio.TimeoutError:
        await message.reply("⏱️ The model took too long to respond.")
    except Exception as e:
        logging.error(f"Error handling message: {e}", exc_info=True)
        await message.reply("❌ Something went wrong while processing your request.")


def run_discord_bot():
    if not TOKEN:
        raise RuntimeError("Missing DISCORD_BOT_TOKEN in .env")
    bot.run(TOKEN)
