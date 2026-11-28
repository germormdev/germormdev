#!/bin/sh
# Собрать tailwind.css витрины из tailwind.config.js (аудит 28.11.2026: Tailwind больше не с CDN).
# Нужен Tailwind CLI 3.4.17 (standalone, без node): путь в TAILWIND, иначе ищется tailwindcss в PATH
# или ~/dev/tools-tw/tailwindcss-macos-arm64 (мак). Сборка детерминирована: тот же вход — тот же файл.
set -e
cd "$(dirname "$0")/.."
TW="${TAILWIND:-$(command -v tailwindcss || echo "$HOME/dev/tools-tw/tailwindcss-macos-arm64")}"
[ -x "$TW" ] || { echo "ОТКАЗ: нет Tailwind CLI 3.4.17 ($TW); github.com/tailwindlabs/tailwindcss/releases/tag/v3.4.17"; exit 2; }
"$TW" -c tailwind.config.js -i tailwind.src.css -o tailwind.css --minify
echo "tailwind.css: $(wc -c < tailwind.css) байт"
