import asyncio
import logging
import discord
from discord.ext import commands
from ai_pipeline.model_inference import send_message
from dotenv import load_dotenv
import json
import os

load_dotenv(override=True)
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)


def message_to_dict(message: discord.Message):
    return {
        "id": message.id,
        "content": message.content,
        "created_at": message.created_at.isoformat(),
        "channel": {
            "id": message.channel.id,
            "name": getattr(message.channel, "name", None),
            "type": str(message.channel.type),
        },
        "author": {
            "id": message.author.id,
            "name": message.author.name,
            "global_name": getattr(message.author, "global_name", None),
            "display_name": message.author.display_name,
            "bot": message.author.bot,
        },
        "guild": {
            "id": message.guild.id if message.guild else None,
            "name": message.guild.name if message.guild else None,
            "member_count": message.guild.member_count if message.guild else None,
        } if message.guild else None,
        "attachments": [
            {
                "id": a.id,
                "filename": a.filename,
                "size": a.size,
                "url": a.url,
                "content_type": a.content_type,
            }
            for a in message.attachments
        ],
        "mentions": [m.id for m in message.mentions],
        "role_mentions": [r.id for r in message.role_mentions],
        "type": str(message.type),
        "flags": message.flags.value,
    }

@bot.event
async def on_ready():
    logging.info(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message):
    msg_json = json.dumps(message_to_dict(message), indent=4, ensure_ascii=False)
    print("------------------------------------------------")
    print(msg_json)
    print("------------------------------------------------")
    if message.author.bot:
        return

    if (bot.user not in message.mentions and 
        not (message.reference and message.reference.resolved and message.reference.resolved.author.id == bot.user.id) and
        not (isinstance(message.channel, discord.Thread) and message.channel.owner_id == bot.user.id)):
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
            response = "⚠️ Sorry, I couldn't process that."

        if isinstance(message.channel, discord.Thread):
            await message.reply(response)
        else:
            thread = await message.create_thread(name="Chat Thread")
            await thread.send(response)

    except asyncio.TimeoutError:
        await message.reply("⏱️ The model took too long to respond.")
    except Exception as e:
        logging.error(f"Error handling message: {e}", exc_info=True)
        await message.reply("❌ Something went wrong while processing your request.")


def run_discord_bot():
    if not TOKEN:
        raise RuntimeError("Missing DISCORD_BOT_TOKEN in .env")
    bot.run(TOKEN)
