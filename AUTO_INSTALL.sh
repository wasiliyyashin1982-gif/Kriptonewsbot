#!/bin/bash
# 🚀 АВТОМАТИЧЕСКАЯ УСТАНОВКА NEWSBOT
# Скопируйте ВСЮ команду ниже и вставьте в терминал
# Она создаст всю структуру проекта автоматически!

# ВАЖНО: Замените ЭТИ ЗНАЧЕНИЯ перед запуском:
# YOUR_TELEGRAM_TOKEN = токен от @BotFather
# YOUR_CHAT_ID = ваш Chat ID
# YOUR_NAME = ваше имя для README

set -e  # Выход при любой ошибке

echo "🚀 Запуск автоматической установки NewsBot..."

# Создаем папки
mkdir -p myclaw-newsbot/{config,data,logs}
cd myclaw-newsbot

echo "📁 Папки созданы"

# Создаем .env
cat > config/.env << 'EOF'
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID
LOG_LEVEL=INFO
SCHEDULE_TIMEZONE=Europe/Moscow
EOF

echo "✅ config/.env создан (отредактируйте вручную!)"

# Создаем RSS конфиг
cat > config/rss_feeds.json << 'EOF'
{
  "feeds": [
    {
      "name": "Habr",
      "url": "https://habr.com/ru/feed/",
      "keywords": ["AI", "Python", "DevOps"],
      "limit": 10,
      "enabled": true
    },
    {
      "name": "BBC News",
      "url": "http://feeds.bbc.co.uk/news/rss.xml",
      "keywords": ["technology", "science"],
      "limit": 5,
      "enabled": true
    },
    {
      "name": "TechCrunch",
      "url": "https://techcrunch.com/feed/",
      "keywords": ["startup", "technology"],
      "limit": 10,
      "enabled": true
    }
  ],
  "schedule": {
    "times": ["08:00", "13:00", "18:00"],
    "timezone": "Europe/Moscow"
  }
}
EOF

echo "✅ config/rss_feeds.json создан"

# Создаем requirements.txt
cat > requirements.txt << 'EOF'
feedparser==6.0.10
python-telegram-bot==20.7
requests==2.31.0
python-dotenv==1.0.0
schedule==1.2.0
EOF

echo "✅ requirements.txt создан"

# Создаем main.py
cat > main.py << 'EOFMAIN'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import schedule
import time
import logging
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import json
import os

# Загружаем конфиг
sys.path.insert(0, str(Path(__file__).parent))
load_dotenv('config/.env')

import feedparser
import requests

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Переменные
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

def load_seen_articles():
    path = Path('data/seen_articles.json')
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_seen_articles(seen):
    Path('data').mkdir(exist_ok=True)
    with open('data/seen_articles.json', 'w', encoding='utf-8') as f:
        json.dump(seen, f, ensure_ascii=False, indent=2)

def load_feeds():
    with open('config/rss_feeds.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def fetch_articles():
    feeds_config = load_feeds()
    seen = load_seen_articles()
    all_articles = []
    
    for feed in feeds_config['feeds']:
        if not feed.get('enabled', True):
            continue
        
        logger.info(f"📥 Загружаю: {feed['name']}")
        
        try:
            parsed = feedparser.parse(feed['url'])
            entries = parsed.entries[:feed.get('limit', 10)]
            
            for entry in entries:
                article_id = entry.get('id') or entry.get('link')
                
                if article_id in seen:
                    continue
                
                title = entry.get('title', '').lower()
                summary = entry.get('summary', '').lower()
                
                has_keyword = any(
                    kw.lower() in title or kw.lower() in summary
                    for kw in feed.get('keywords', [])
                )
                
                if has_keyword or not feed.get('keywords'):
                    all_articles.append({
                        'feed': feed['name'],
                        'title': entry.get('title', 'No title'),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', '')[:500],
                    })
                    
                    seen[article_id] = datetime.now().isoformat()
            
            save_seen_articles(seen)
            
        except Exception as e:
            logger.error(f"❌ Ошибка: {feed['name']}: {e}")
    
    return all_articles

def send_to_telegram(articles):
    if not articles:
        logger.info("ℹ️ Нет новых статей")
        return
    
    message = f"📰 *НОВОСТИ* ({len(articles)} статей)\n"
    message += f"_Обновлено: {datetime.now().strftime('%H:%M %d.%m.%Y')}_\n\n"
    
    for i, article in enumerate(articles[:10], 1):
        message += f"{i}. *{article['title'][:50]}...*\n"
        message += f"   `{article['feed']}`\n"
        message += f"   [Читать →]({article['link']})\n\n"
    
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    try:
        response = requests.post(TELEGRAM_API_URL, json=payload, timeout=10)
        if response.status_code == 200:
            logger.info(f"✅ Отправлено {len(articles)} статей")
        else:
            logger.error(f"❌ Ошибка: {response.text}")
    except Exception as e:
        logger.error(f"❌ Ошибка отправки: {e}")

def news_cycle():
    logger.info("=" * 60)
    logger.info(f"🔄 Цикл в {datetime.now().strftime('%H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        articles = fetch_articles()
        send_to_telegram(articles)
        logger.info(f"✅ Готово. Статей: {len(articles)}\n")
    except Exception as e:
        logger.error(f"❌ ОШИБКА: {e}", exc_info=True)

if __name__ == '__main__':
    logger.info("🚀 Запуск NewsBot")
    logger.info(f"Token: {TELEGRAM_BOT_TOKEN[:10]}...")
    logger.info(f"Chat ID: {TELEGRAM_CHAT_ID}")
    
    Path('logs').mkdir(exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    
    # Первый запуск
    news_cycle()
    
    # Расписание
    times = ["08:00", "13:00", "18:00"]
    for t in times:
        schedule.every().day.at(t).do(news_cycle)
        logger.info(f"📅 {t}")
    
    logger.info("\n⏰ Работает. Ctrl+C для остановки\n")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("\n🛑 Остановлено")
        sys.exit(0)
EOFMAIN

echo "✅ main.py создан"

# Создаем README.md
cat > README.md << 'EOFREADME'
# 📰 NewsBot - Telegram новостной бот

Автоматический бот для рассылки новостей из RSS-лент в Telegram.

## Быстрый старт

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Отредактируйте `config/.env`:
- Добавьте ваш TELEGRAM_BOT_TOKEN (от @BotFather)
- Добавьте ваш TELEGRAM_CHAT_ID

3. Запустите бот:
```bash
python main.py
```

## Добавление RSS-источников

Отредактируйте `config/rss_feeds.json` и добавьте новый источник в массив `feeds`.

## Помощь

Смотрите документацию в соседних файлах!
EOFREADME

echo "✅ README.md создан"

# Создаем .gitignore
cat > .gitignore << 'EOF'
config/.env
data/
logs/
__pycache__/
*.pyc
.DS_Store
.idea/
.vscode/
venv/
*.egg-info/
EOF

echo "✅ .gitignore создан"

echo ""
echo "════════════════════════════════════════════════════════════"
echo "✅ УСТАНОВКА ЗАВЕРШЕНА!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📝 СЛЕДУЮЩИЕ ШАГИ:"
echo ""
echo "1️⃣  ОТРЕДАКТИРУЙТЕ config/.env"
echo "   - Замените TELEGRAM_BOT_TOKEN на ваш токен от @BotFather"
echo "   - Замените TELEGRAM_CHAT_ID на ваш Chat ID"
echo ""
echo "2️⃣  ПРОВЕРЬТЕ config/rss_feeds.json"
echo "   - Добавьте свои RSS-источники если нужно"
echo "   - Настройте ключевые слова"
echo ""
echo "3️⃣  УСТАНОВИТЕ ЗАВИСИМОСТИ"
echo "   pip install -r requirements.txt"
echo ""
echo "4️⃣  ЗАПУСТИТЕ БОТ"
echo "   python main.py"
echo ""
echo "════════════════════════════════════════════════════════════"
echo "📁 Структура проекта:"
ls -la | grep myclaw-newsbot/ 2>/dev/null || echo "myclaw-newsbot/ - создана"
echo ""
echo "💡 Документация:"
echo "   - INSTALLATION_GUIDE_RU.md"
echo "   - CONFIG_FILES_READY.md"
echo "   - QUICK_START_TUTORIAL.md"
echo ""
echo "🎉 Удачи с вашим проектом!"
echo "════════════════════════════════════════════════════════════"
