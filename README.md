# tableMemeGenerate

A DIY Discord bot that generates memes from your own server's history. It crawls your channels, pairs Tenor GIFs with real messages sent around the same time, renders the text over the GIF in Impact font, and posts the result. Every meme is something that actually happened in your server.

```
$generatememe
```

This is a personal project — build it, run it for your friend group, make it your own.

---

## How it works

1. On first boot, the bot crawls every channel it can read (up to 10,000 messages each) and builds a local index of GIF + text pairs — a Tenor link alongside a clean text message sent right before or after it.
2. Every week it quietly fetches new messages and appends to the index.
3. `$generatememe` picks a random pair, fetches the GIF from Tenor, stamps the text over every frame, and sends it.

---

## Setup

### 1. Create a Discord bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) and create a new application.
2. Under **Bot**, click **Add Bot**.
3. Enable **Message Content Intent** under Privileged Gateway Intents — required for reading messages.
4. Copy your bot token.

### 2. Invite it to your server

Replace `YOUR_CLIENT_ID` with your application ID:

```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=93184&scope=bot
```

### 3. Clone and configure

```bash
git clone <your-repo-url>
cd tableMemeGenerate
```

Create a `.env` file:

```
client_token=YOUR_BOT_TOKEN
```

### 4. Run

Requires [Docker](https://docs.docker.com/get-docker/).

```bash
./run.sh dev start    # hot-reloads on file changes
./run.sh prod start   # detached, restarts on crash
./run.sh stop         # stop everything
./run.sh dev rebuild  # rebuild after changing requirements.txt
```

Watch the initial crawl:

```bash
docker logs -f bot_prod
```

---

## References

- [discord.py docs](https://discordpy.readthedocs.io)
- [Discord Developer Portal](https://discord.com/developers/applications)
