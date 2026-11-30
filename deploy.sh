#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  cp .env.example .env
  sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 16)/" .env
  echo "已建立 .env，資料庫密碼是隨機產生的；請把 USER_AGENT 改成你自己的聯絡方式"
fi

mkdir -p raw
docker compose up -d --build --remove-orphans
docker compose ps
