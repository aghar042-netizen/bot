#!/usr/bin/env bash
# Telegram Market Price Bot - installer (Linux with systemd: Ubuntu/Debian)
set -euo pipefail

SERVICE_NAME="market-bot"
REPO_SLUG="${REPO_SLUG:-aghar042-netizen/bot}"   # owner/repo on GitHub
INSTALL_DIR="${INSTALL_DIR:-$HOME/market-bot}"
ENV_FILE="$INSTALL_DIR/.env"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" 2>/dev/null && pwd || echo .)"
SUDO=""
[ "$(id -u)" -ne 0 ] && SUDO="sudo"

info() { printf '\n\033[1;34m[*]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m[+]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m[x]\033[0m %s\n' "$*" >&2; exit 1; }

# ---------- download project files when run as a one-liner (curl | bash) ----------
if [ ! -f "$SRC_DIR/as_bot.py" ]; then
  info "Downloading project files from GitHub ($REPO_SLUG)..."
  SRC_DIR="$(mktemp -d)"
  for f in as_bot.py requirements.txt; do
    if [ -n "${GH_TOKEN:-}" ]; then
      curl -fsSL -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github.raw" \
        "https://api.github.com/repos/$REPO_SLUG/contents/$f" -o "$SRC_DIR/$f" \
        || die "Could not download $f. Check the token and the repo name."
    else
      curl -fsSL "https://raw.githubusercontent.com/$REPO_SLUG/main/$f" -o "$SRC_DIR/$f" \
        || die "Could not download $f. Check the repo name (REPO_SLUG)."
    fi
  done
  ok "Project files downloaded."
fi

# ---------- load previous values (if re-installing / updating) ----------
BOT_TOKEN=""; OWNER_CHAT_ID=""; CHANNEL_ID=""; CHANNEL_USERNAME=""
if [ -f "$ENV_FILE" ]; then
  set -a; . "$ENV_FILE"; set +a
  ok "Previous settings found in $ENV_FILE (press Enter to keep them)."
fi

# ---------- prompts (read from terminal, so it also works with curl|bash) ----------
ask_token() {
  local val
  while true; do
    if [ -n "$BOT_TOKEN" ]; then
      read -rp "BOT_TOKEN [Enter = keep ${BOT_TOKEN:0:8}...]: " val </dev/tty || true
      val="${val:-$BOT_TOKEN}"
    else
      read -rp "BOT_TOKEN (from @BotFather): " val </dev/tty || true
    fi
    val="$(printf '%s' "$val" | tr -d '[:space:]')"
    if [[ "$val" =~ ^[0-9]+:[A-Za-z0-9_-]{30,}$ ]]; then
      BOT_TOKEN="$val"; return
    fi
    warn "Invalid token format. Example: 123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  done
}

ask_owner() {
  local val
  while true; do
    read -rp "OWNER_CHAT_ID (your numeric Telegram id, from @userinfobot) [${OWNER_CHAT_ID:-empty}]: " val </dev/tty || true
    val="${val:-$OWNER_CHAT_ID}"
    val="$(printf '%s' "$val" | tr -d '[:space:]')"
    if [[ -z "$val" || "$val" =~ ^[0-9]+$ ]]; then
      OWNER_CHAT_ID="$val"; return
    fi
    warn "Must be digits only (or leave empty)."
  done
}

ask_channel() {
  local val
  while true; do
    read -rp "CHANNEL_ID (e.g. @mychannel or -1001234567890) [${CHANNEL_ID:-none}]: " val </dev/tty || true
    val="${val:-$CHANNEL_ID}"
    val="$(printf '%s' "$val" | tr -d '[:space:]')"
    if [[ "$val" =~ ^@[A-Za-z0-9_]{5,}$ || "$val" =~ ^-100[0-9]+$ ]]; then
      CHANNEL_ID="$val"; break
    fi
    warn "Use @username or a numeric id starting with -100."
  done
  if [[ "$CHANNEL_ID" == @* ]]; then
    CHANNEL_USERNAME="$CHANNEL_ID"
  else
    read -rp "CHANNEL_USERNAME (e.g. @mychannel, optional) [${CHANNEL_USERNAME:-empty}]: " val </dev/tty || true
    CHANNEL_USERNAME="${val:-$CHANNEL_USERNAME}"
  fi
}

echo
echo "=== Telegram Market Bot - Installer ==="
echo "Enter the values below. Get the bot token from @BotFather."
ask_token
ask_owner
ask_channel

# ---------- quick token check (warning only; Telegram may be blocked on this server) ----------
if curl -fsS --max-time 15 "https://api.telegram.org/bot${BOT_TOKEN}/getMe" 2>/dev/null | grep -q '"ok":true'; then
  ok "Bot token is valid."
else
  warn "Could not verify the token with Telegram (wrong token or no access to api.telegram.org). Installation continues."
fi

# ---------- system packages ----------
info "Installing system packages..."
if command -v apt-get >/dev/null 2>&1; then
  $SUDO apt-get update -y >/dev/null
  $SUDO apt-get install -y python3 python3-venv python3-pip curl ca-certificates >/dev/null
else
  warn "apt-get not found. Make sure python3, python3-venv and pip are installed."
fi

# ---------- copy files ----------
info "Copying files to $INSTALL_DIR ..."
mkdir -p "$INSTALL_DIR"
if [ "$SRC_DIR" != "$(cd "$INSTALL_DIR" && pwd)" ]; then
  cp -f "$SRC_DIR/as_bot.py" "$SRC_DIR/requirements.txt" "$INSTALL_DIR/"
fi

# ---------- python venv + libraries ----------
info "Creating virtual environment and installing libraries (this can take a few minutes)..."
python3 -m venv "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/pip" install --upgrade pip >/dev/null
"$INSTALL_DIR/venv/bin/pip" install -r "$INSTALL_DIR/requirements.txt"
ok "Libraries installed."

# ---------- optional Persian font (bot falls back to system fonts if missing) ----------
if [ ! -f "$INSTALL_DIR/Vazirmatn-Bold.ttf" ]; then
  info "Downloading Persian font (optional)..."
  curl -fsSL --max-time 60 -o "$INSTALL_DIR/Vazirmatn-Bold.ttf" \
    "https://raw.githubusercontent.com/rastikerdar/vazirmatn/master/fonts/ttf/Vazirmatn-Bold.ttf" \
    || { rm -f "$INSTALL_DIR/Vazirmatn-Bold.ttf"; warn "Font download skipped."; }
fi

# ---------- write .env (private to this user) ----------
info "Saving settings to $ENV_FILE ..."
umask 077
cat > "$ENV_FILE" <<ENVEOF
BOT_TOKEN=$BOT_TOKEN
OWNER_CHAT_ID=$OWNER_CHAT_ID
CHANNEL_ID=$CHANNEL_ID
CHANNEL_USERNAME=$CHANNEL_USERNAME
ENVEOF
chmod 600 "$ENV_FILE"
umask 022
ok "Settings saved."

RUN_USER="$(id -un)"

# ---------- systemd service (auto-start on boot, auto-restart on crash) ----------
if command -v systemctl >/dev/null 2>&1 && [ -d /run/systemd/system ]; then
  info "Creating systemd service..."
  $SUDO tee "/etc/systemd/system/${SERVICE_NAME}.service" >/dev/null <<UNITEOF
[Unit]
Description=Telegram Market Price Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$RUN_USER
WorkingDirectory=$INSTALL_DIR
EnvironmentFile=$ENV_FILE
ExecStart=$INSTALL_DIR/venv/bin/python $INSTALL_DIR/as_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNITEOF
  $SUDO systemctl daemon-reload
  $SUDO systemctl enable "$SERVICE_NAME" >/dev/null
  $SUDO systemctl restart "$SERVICE_NAME"
  sleep 3
  if $SUDO systemctl is-active --quiet "$SERVICE_NAME"; then
    ok "Bot is running as a service."
  else
    warn "Service did not start. Check logs with:  sudo journalctl -u $SERVICE_NAME -n 50"
  fi
  echo
  echo "Useful commands:"
  echo "  sudo systemctl status $SERVICE_NAME      # status"
  echo "  sudo journalctl -u $SERVICE_NAME -f      # live logs"
  echo "  sudo systemctl restart $SERVICE_NAME     # restart"
  echo "  nano $ENV_FILE                           # edit settings, then restart"
else
  warn "systemd not available. Start the bot manually with:"
  echo "  cd $INSTALL_DIR && set -a && . ./.env && set +a && nohup venv/bin/python as_bot.py >> bot.log 2>&1 &"
fi

echo
ok "Installation finished."
