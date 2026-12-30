# Telegram Market Price Bot - Installer

## Install on a Linux server (Ubuntu/Debian)

Private repo, one-time login with GitHub CLI:

    gh auth login
    gh repo clone OWNER/REPO && cd REPO && bash install.sh

Or with git (you will be asked for GitHub credentials / token):

    git clone https://github.com/OWNER/REPO.git && cd REPO && bash install.sh

The installer asks for:
- BOT_TOKEN: from @BotFather
- OWNER_CHAT_ID: your numeric id from @userinfobot (send /start to the bot once)
- CHANNEL_ID: @channelname or -100... id
- CHANNEL_USERNAME: @channelname (asked only for numeric channel ids)

Settings are stored in ~/market-bot/.env (readable only by you).
The bot runs as a systemd service: it starts on boot and restarts on crash.

## Update / change settings
Run the same command again. Press Enter to keep the old values.

## Notes
- Never commit .env or your token to the repo.
- Sales message and other texts are in as_bot.py (SALES_MESSAGE, etc.).
- Persian font: optional. Put Vazirmatn-Bold.ttf next to as_bot.py if the download fails.
