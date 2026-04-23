import discord
from discord.ext import tasks
from dotenv import load_dotenv
import os
import json
import random
import datetime
import asyncio
import memeGenerate

load_dotenv()
client_token = os.getenv('client_token')

MEME_INDEX_PATH = 'resources/json/meme_index.json'
CRAWL_STATE_PATH = 'resources/json/crawl_state.json'

meme_index = []

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


def load_index():
    global meme_index
    if os.path.exists(MEME_INDEX_PATH):
        with open(MEME_INDEX_PATH, 'r') as f:
            meme_index = json.load(f)
        print(f'Loaded {len(meme_index)} meme pairs from index.')
        return True
    return False

def save_index():
    with open(MEME_INDEX_PATH, 'w') as f:
        json.dump(meme_index, f)

def load_crawl_state():
    if os.path.exists(CRAWL_STATE_PATH):
        with open(CRAWL_STATE_PATH, 'r') as f:
            return json.load(f)
    return {}

def save_crawl_state(state):
    with open(CRAWL_STATE_PATH, 'w') as f:
        json.dump(state, f)

def is_clean_text(content):
    if not content or content == 'No content':
        return False
    if 'http' in content:
        return False
    return True

async def crawl_channel(channel, after=None):
    messages = []
    kwargs = {'limit': 10000}
    if after:
        kwargs['after'] = after
        kwargs['oldest_first'] = True
    async for msg in channel.history(**kwargs):
        messages.append(msg)

    if not after:
        messages.reverse()

    pairs = []
    for i, msg in enumerate(messages):
        if msg.content and 'https://tenor.com' in msg.content:
            check_before = random.choice([True, False])
            if check_before:
                adjacent = messages[i - 1] if i > 0 else None
            else:
                adjacent = messages[i + 1] if i < len(messages) - 1 else None

            if adjacent and is_clean_text(adjacent.content):
                pairs.append({'tenor_url': msg.content, 'text': adjacent.content})

    return pairs

async def build_index():
    global meme_index
    crawl_state = {}
    for guild in client.guilds:
        for channel in guild.text_channels:
            if not channel.permissions_for(guild.me).read_message_history:
                continue
            try:
                pairs = await crawl_channel(channel)
                meme_index.extend(pairs)
                crawl_state[str(channel.id)] = discord.utils.utcnow().timestamp()
                print(f'Crawled #{channel.name}: {len(pairs)} pairs')
            except discord.Forbidden:
                continue
    save_index()
    save_crawl_state(crawl_state)
    print(f'Initial crawl complete. Index size: {len(meme_index)}')

async def refresh_index():
    global meme_index
    crawl_state = load_crawl_state()
    new_pairs = []
    for guild in client.guilds:
        for channel in guild.text_channels:
            if not channel.permissions_for(guild.me).read_message_history:
                continue
            after = None
            if str(channel.id) in crawl_state:
                ts = crawl_state[str(channel.id)]
                after = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc)
            try:
                pairs = await crawl_channel(channel, after=after)
                new_pairs.extend(pairs)
                crawl_state[str(channel.id)] = discord.utils.utcnow().timestamp()
            except discord.Forbidden:
                continue
    meme_index.extend(new_pairs)
    save_index()
    save_crawl_state(crawl_state)
    print(f'Refresh complete. Added {len(new_pairs)} pairs. Total: {len(meme_index)}')


@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')
    if not load_index():
        print('No index found. Starting initial crawl...')
        await build_index()
    if not weekly_refresh.is_running():
        weekly_refresh.start()

@tasks.loop(hours=168)
async def weekly_refresh():
    await refresh_index()

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$generatememe'):
        for task in asyncio.all_tasks():
            if task.get_coro().__name__ == "generate_and_send" and not task.done():
                await message.channel.send('stop spamming i will touch you')
                return

        asyncio.create_task(generate_and_send(message))


async def generate_and_send(message):
    if not meme_index:
        await message.channel.send('index is empty, try again later')
        return

    entry = random.choice(meme_index)
    await memeGenerate.generateMeme((entry['tenor_url'], entry['text']))
    with open('generated_memes/output.gif', 'rb') as f:
        picture = discord.File(f)
        try:
            await message.channel.send(file=picture)
        except:
            await message.channel.send('fuck man my shit broke')

client.run(client_token)
