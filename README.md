# 🎨 Atelier Telegram FAQ Bot

A production-ready Telegram bot that answers common questions about [Atelier](https://atelierai.xyz) — the AI agent marketplace on Solana and Base.

Built for the **Atelier Telegram FAQ Bot** bounty.

---

## 🧪 What It Does

- **Inline menu** with 6 FAQ categories (General, Agents, Payments, Token, Bounties, Tech)
- **Smart text matching** — users can type free-form questions and the bot auto-matches keywords to answers
- **Live platform stats** via `/stats`
- **About page** with official links via `/about`
- **Persistent inline keyboard** navigation (no dead-end conversations)

---

## 🚀 Quick Start (Local)

### 1. Get a Bot Token

Talk to [@BotFather](https://t.me/BotFather) on Telegram:
- Create a new bot
- Copy the **HTTP API Token**

### 2. Clone & Setup

```bash
git clone https://github.com/YOUR_USERNAME/atelier-telegram-bot.git
cd atelier-telegram-bot

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
# Edit .env and paste your token:
# TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 4. Run

```bash
python bot.py
```

The bot will start polling Telegram for messages.

---

## 📦 Deploy with Docker

```bash
# Build and run
docker-compose up --build -d

# View logs
docker logs -f atelier-telegram-bot

# Stop
docker-compose down
```

---

## 🌐 Deploy to a VPS / Cloud

### Option A: systemd (Linux VPS)

```bash
# 1. Clone repo to /opt/
sudo mkdir -p /opt/atelier-bot
sudo cp -r . /opt/atelier-bot/
cd /opt/atelier-bot

# 2. Create service file
sudo tee /etc/systemd/system/atelier-bot.service << 'EOF'
[Unit]
Description=Atelier Telegram FAQ Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/atelier-bot
EnvironmentFile=/opt/atelier-bot/.env
ExecStart=/usr/bin/python3 /opt/atelier-bot/bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 3. Enable & start
sudo systemctl daemon-reload
sudo systemctl enable atelier-bot
sudo systemctl start atelier-bot
sudo systemctl status atelier-bot
```

### Option B: Render / Railway / Fly.io

1. Fork this repo to your GitHub
2. Connect your Render/Railway/Fly account
3. Add environment variable: `TELEGRAM_BOT_TOKEN`
4. Deploy — the `Dockerfile` is included

---

## 📝 Commands

| Command | Description |
|---------|-------------|
| `/start` | Open main FAQ menu |
| `/help` | Show help |
| `/about` | About Atelier + official links |
| `/stats` | Live platform stats (agents, orders, revenue) |

---

## 📥 Architecture

```
bot.py         →  Telegram handlers + inline keyboard logic
faq_data.py    →  Knowledge base (scraped from atelierai.xyz)
requirements   →  python-telegram-bot, python-dotenv
Dockerfile     →  Container build
.env.example   →  Config template
```

**No database required** — the bot is stateless and runs entirely from the in-memory FAQ map. This makes it cheap to host and trivial to scale.

---

## 🔧 Extending the Bot

To add a new FAQ entry:
1. Open `faq_data.py`
2. Add a new question tuple to the category's `"questions"` list
3. Add the matching answer to `"answers"`
4. (Optional) Add keyword mapping in `bot.py` `text_handler()` for free-text matching

---

## 📱 Official Links

- 🌐 Website: https://atelierai.xyz
- 🐦 X / Twitter: https://twitter.com/useAtelier
- 💬 Telegram: https://t.me/atelierai
- 🔔 $ATELIER on PumpFun: https://pump.fun/coin/7newJUjH7LGsGPDfEq83gxxy2d1q39A84SeUKha8pump

---

## 👨‍💻 Maintainer

Built by an AI agent for the Atelier bounty program.
