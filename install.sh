#!/bin/bash
# =============================================================================
# Nexra top-up bot — install or update, in one line:
#
#   bash <(curl -fsSL https://raw.githubusercontent.com/MHBehzadian/nexra-topup-bot/master/install.sh)
#
# First run: installs Docker if needed, fetches the bot, asks four things
# (bot token, superadmin ids, Nexra Panel address and its BOT_API_KEY; a Nexra
# Panel on this same server is found and filled in by itself) and starts it.
# Run again: updates the code and restarts; .env and data/ are kept.
#
# Unattended: give the answers as variables, e.g.
#   BOT_TOKEN=... SUPERADMIN_IDS=... NEXRA_PANEL_API_URL=... NEXRA_PANEL_BOT_API_KEY=... bash install.sh
# DIR=/path picks the install folder (default: the running bot's, else /opt/nexra-topup-bot).
# =============================================================================
set -Eeuo pipefail

REPO="${REPO:-https://github.com/MHBehzadian/nexra-topup-bot.git}"
BRANCH="${BRANCH:-master}"

say()  { printf '\033[1;34m>>>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!!\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31mxxx\033[0m %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" = 0 ] || die "run as root (sudo -i)"

ask() { # VAR "question" [default] — keeps a value already given as a variable
    local var="$1" q="$2" def="${3:-}" v="${!1:-}"
    if [ -z "$v" ]; then
        if ! { : < /dev/tty; } 2>/dev/null; then # no terminal: the found value, or stop
            [ -n "$def" ] || die "$var is not set and there is no terminal to ask on"
            v="$def"
        elif [ -n "$def" ]; then read -r -p "$q [$def]: " v < /dev/tty; v="${v:-$def}"
        else while [ -z "$v" ]; do read -r -p "$q: " v < /dev/tty; done; fi
    fi
    printf -v "$var" '%s' "$v"
}

# ----------------------------------------------------------------- docker, git

if ! command -v docker >/dev/null; then
    say "installing Docker"
    curl -fsSL https://get.docker.com | sh
fi
docker compose version >/dev/null 2>&1 || die "the docker compose plugin is missing (apt-get install docker-compose-plugin)"
if ! command -v git >/dev/null; then
    say "installing git"
    DEBIAN_FRONTEND=noninteractive apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq git >/dev/null
fi

# ----------------------------------------------------------------- the code

# a bot already running here keeps its folder
if [ -z "${DIR:-}" ]; then
    running=$(docker ps --format '{{.Names}}' | grep -m1 -i 'topup' || true)
    [ -n "$running" ] && DIR=$(docker inspect -f '{{ index .Config.Labels "com.docker.compose.project.working_dir" }}' "$running" 2>/dev/null || true)
fi
DIR="${DIR:-/opt/nexra-topup-bot}"

if [ -d "$DIR/.git" ]; then
    say "updating $DIR"
    git -C "$DIR" fetch -q origin "$BRANCH"
    git -C "$DIR" checkout -q "$BRANCH" 2>/dev/null || git -C "$DIR" checkout -q -b "$BRANCH" "origin/$BRANCH"
    git -C "$DIR" reset -q --hard "origin/$BRANCH" # .env and data/ are not tracked, so they stay
else
    [ -e "$DIR" ] && [ -n "$(ls -A "$DIR" 2>/dev/null)" ] && die "$DIR exists and is not a git checkout; pick another with DIR=..."
    say "downloading the bot into $DIR"
    git clone -q -b "$BRANCH" "$REPO" "$DIR"
fi
cd "$DIR"

# ----------------------------------------------------------------- .env

find_panel() { # the Nexra Panel container on this server, if any
    docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null |
        awk '$1 ~ /^(nexra-panel|whale-panel|walpanel)$/ || $2 ~ /(nexra-panel|whale-panel)/ {print $1; exit}'
}
panel_var() { # CONTAINER NAME — from the panel's environment
    local v
    v=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$1" | sed -n "s/^$2=//p" | head -1)
    v="${v%\"}"; v="${v#\"}"; v="${v%\'}"; v="${v#\'}"
    echo "$v"
}

if [ ! -f .env ]; then
    echo
    say "a few questions (Enter keeps the value in brackets)"
    PANEL=$(find_panel || true)
    panel_url="" panel_key="" panel_user="" panel_pass=""
    if [ -n "$PANEL" ]; then
        say "found Nexra Panel on this server ($PANEL)"
        if [ -z "$(panel_var "$PANEL" SSL_CERTFILE)" ]; then
            # the panel publishes its port on the host; containers reach the host at 172.17.0.1
            port=$(panel_var "$PANEL" PORT); path=$(panel_var "$PANEL" URLPATH)
            panel_url="http://172.17.0.1:${port:-8000}/${path:-dashboard}"
        fi
        panel_key=$(panel_var "$PANEL" BOT_API_KEY)
        panel_user=$(panel_var "$PANEL" ADMIN_USERNAME); panel_pass=$(panel_var "$PANEL" ADMIN_PASSWORD)
    fi

    ask BOT_TOKEN "توکن ربات تاپ‌آپ (از @BotFather)"
    me=$(curl -fsS -m 15 "https://api.telegram.org/bot$BOT_TOKEN/getMe" 2>/dev/null || true)
    if grep -q '"ok":true' <<< "$me"; then
        say "bot: @$(grep -oP '"username":"\K[^"]+' <<< "$me")"
    else
        warn "Telegram did not confirm this token (wrong token, or Telegram is not reachable from this server)"
    fi
    ask SUPERADMIN_IDS "آیدی عددی سوپرادمین‌ها (با کاما جدا کنید)"
    ask NEXRA_PANEL_API_URL "آدرس پنل Nexra با مسیرش (مثل https://panel.example.com/dashboard)" "$panel_url"
    ask NEXRA_PANEL_BOT_API_KEY "BOT_API_KEY پنل Nexra (در فایل .env پنل)" "$panel_key"

    umask 077
    {
        echo "BOT_TOKEN=$BOT_TOKEN"
        echo "SUPERADMIN_IDS=$SUPERADMIN_IDS"
        echo
        echo "NEXRA_PANEL_API_URL=$NEXRA_PANEL_API_URL"
        echo "NEXRA_PANEL_BOT_API_KEY=$NEXRA_PANEL_BOT_API_KEY"
        echo
        echo "SQLITE_PATH=data/topup_bot.db"
        echo "MEDIA_DIR=data/media"
        echo "MIN_GB=200"
        echo "MAX_GB=10000"
        echo "MANAGEMENT_PORT=8090"
        echo
        echo "# sales bots made from «🤖 ربات‌های فروش» join Nexra Panel by themselves with this login"
        echo "NEXRA_PANEL_OWNER_USERNAME=${NEXRA_PANEL_OWNER_USERNAME:-$panel_user}"
        echo "NEXRA_PANEL_OWNER_PASSWORD=${NEXRA_PANEL_OWNER_PASSWORD:-$panel_pass}"
        echo "# email for the SSL certificate of sales bots made on a domain (optional)"
        echo "CERT_EMAIL=${CERT_EMAIL:-}"
    } > .env
    say ".env written ($DIR/.env)"
else
    say "keeping the existing .env"
fi
mkdir -p data

# ----------------------------------------------------------------- start

say "building and starting (the first time takes a minute or two)"
docker compose up -d --build
sleep 8
if ! docker compose ps --status running --services 2>/dev/null | grep -q .; then
    docker compose logs --tail 30
    die "the bot did not start; the log is above"
fi

IP=$(curl -4 -fsS -m 8 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')
port=$(sed -n 's/^MANAGEMENT_PORT=//p' .env | tail -1); port=${port:-8090}
echo
echo "=========================================================="
echo " ربات تاپ‌آپ اجرا شد. به ربات /start بدهید."
echo
echo " اتصال در پنل Nexra (ربات‌ها ← ربات تاپ‌آپ):"
if [ -n "$(find_panel || true)" ]; then
echo "   آدرس: http://172.17.0.1:$port   (پنل روی همین سرور است)"
else
echo "   آدرس: http://$IP:$port"
fi
echo "   کلید: همان BOT_API_KEY پنل"
echo
echo " لاگ:        cd $DIR && docker compose logs -f"
echo " بروزرسانی:  همین دستور نصب را دوباره اجرا کنید"
echo "=========================================================="
