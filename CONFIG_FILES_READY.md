# ⚡ Готовые конфигурационные файлы

Скопируйте эти файлы в соответствующие папки вашего проекта.

---

## 1️⃣ Файл: `config/.env`

**Где создать:** `myclaw-newsbot/config/.env`

```env
# Telegram Bot Token (получите от @BotFather)
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN

# Telegram Chat ID (ваш ID для получения сообщений)
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID

# Уровень логирования (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO

# Часовой пояс
SCHEDULE_TIMEZONE=Europe/Moscow
```

**Как получить значения:**

**TELEGRAM_BOT_TOKEN:**
1. Откройте Telegram → найдите @BotFather
2. Отправьте `/newbot`
3. Введите имя и username бота
4. Скопируйте выданный токен

**TELEGRAM_CHAT_ID:**
1. Отправьте боту любое сообщение
2. Откройте в браузере: `https://api.telegram.org/bot{YOUR_TOKEN}/getUpdates`
3. Найдите строку `"chat":{"id":123456789}`
4. Скопируйте это число

---

## 2️⃣ Файл: `config/rss_feeds.json`

**Где создать:** `myclaw-newsbot/config/rss_feeds.json`

```json
{
  "feeds": [
    {
      "name": "Habr - Разработка",
      "url": "https://habr.com/ru/feed/",
      "keywords": [
        "разработка",
        "программирование",
        "Python",
        "JavaScript",
        "DevOps",
        "AI",
        "ML"
      ],
      "limit": 10,
      "enabled": true
    },
    {
      "name": "Medium - Technology",
      "url": "https://medium.com/feed/tag/technology",
      "keywords": [
        "technology",
        "programming",
        "software",
        "development"
      ],
      "limit": 10,
      "enabled": true
    },
    {
      "name": "BBC News - Technology",
      "url": "http://feeds.bbc.co.uk/news/technology/rss.xml",
      "keywords": [
        "technology",
        "AI",
        "innovation"
      ],
      "limit": 5,
      "enabled": true
    },
    {
      "name": "TechCrunch",
      "url": "https://techcrunch.com/feed/",
      "keywords": [
        "startup",
        "funding",
        "technology",
        "AI",
        "innovation"
      ],
      "limit": 10,
      "enabled": true
    },
    {
      "name": "The Verge",
      "url": "https://www.theverge.com/rss/index.xml",
      "keywords": [
        "technology",
        "gadgets",
        "AI"
      ],
      "limit": 8,
      "enabled": true
    }
  ],
  "schedule": {
    "times": [
      "08:00",
      "13:00",
      "18:00"
    ],
    "timezone": "Europe/Moscow"
  }
}
```

**Как добавить свои RSS-ленты:**

Найти RSS-ленту любого сайта:
1. На сайте найдите кнопку RSS или значок ![RSS](rss.png)
2. Скопируйте URL (например: `https://example.com/rss`)
3. Добавьте в массив `feeds`

**Примеры популярных лент:**

| Источник | RSS URL |
|----------|---------|
| Habr | `https://habr.com/ru/feed/` |
| Medium (тег) | `https://medium.com/feed/tag/technology` |
| BBC News | `http://feeds.bbc.co.uk/news/rss.xml` |
| CNN | `http://rss.cnn.com/rss/edition.rss` |
| Reuters | `https://www.reutersagency.com/feed` |
| HackerNews | `https://news.ycombinator.com/rss` |

---

## 3️⃣ Файл: `config/bot_config.yaml`

**Где создать:** `myclaw-newsbot/config/bot_config.yaml`

```yaml
# Конфигурация NewsBot

bot:
  name: NewsBot
  version: "1.0.0"
  description: "Автоматический бот для рассылки новостей из RSS"
  author: "Your Name"

telegram:
  # Token из переменных окружения (не вставляйте сюда!)
  token: "${TELEGRAM_BOT_TOKEN}"
  chat_id: "${TELEGRAM_CHAT_ID}"
  # Максимальная длина сообщения (Telegram ограничивает до 4096)
  max_message_length: 4000

# Обработка статей
processing:
  # Сколько статей максимум берем из одной ленты
  max_articles_per_feed: 5
  # Минимальная длина описания статьи
  min_content_length: 50
  # Убиваем дубликаты
  remove_duplicates: true
  # Максимум статей в одной рассылке
  max_articles_per_digest: 15

# Хранилище данных
storage:
  # Файл с уже отправленными статьями (чтобы не спамить)
  seen_articles_file: "data/seen_articles.json"
  # Время жизни записи об "увиденной" статье (в днях)
  seen_articles_ttl: 7

# Логирование
logging:
  level: "${LOG_LEVEL}"
  file: "logs/bot.log"
  # Ротация логов
  rotation:
    max_bytes: 10485760  # 10 MB
    backup_count: 5

# Расписание
schedule:
  timezone: "${SCHEDULE_TIMEZONE}"
  # Время отправки (в виде "HH:MM")
  times:
    - "08:00"
    - "13:00"
    - "18:00"

# Форматирование сообщений
formatting:
  # Использовать Markdown в Telegram
  use_markdown: true
  # Добавлять эмодзи
  use_emoji: true
  # Максимум заголовков в одной рассылке
  max_titles: 10
  # Добавлять источник
  include_source: true
  # Добавлять время публикации
  include_timestamp: true
```

---

## 4️⃣ Файл: `requirements.txt`

**Где создать:** `myclaw-newsbot/requirements.txt`

```
# RSS парсинг
feedparser==6.0.10

# Telegram Bot API
python-telegram-bot==20.7

# HTTP запросы
requests==2.31.0
aiohttp==3.9.1

# Асинхронность
asyncio-contextmanager==1.0.0

# Переменные окружения
python-dotenv==1.0.0

# Расписание задач
schedule==1.2.0

# Логирование
python-json-logger==2.0.7

# Обработка URL
urllib3==2.1.0

# Date/Time
python-dateutil==2.8.2
pytz==2023.3

# Работа с JSON
ujson==5.9.0

# Для MyClaw (если используете)
# myclaw==0.1.0  # раскомментируйте, если установлено
```

**Установка всех зависимостей:**
```bash
pip install -r requirements.txt
```

---

## 5️⃣ Файл: `main.py` (упрощенная версия для старта)

**Где создать:** `myclaw-newsbot/main.py`

```python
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

# ========== ЛОГИРОВАНИЕ ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ========== ПЕРЕМЕННЫЕ ==========
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

# ========== ФУНКЦИИ ==========

def load_seen_articles():
    """Загружаем уже отправленные статьи"""
    path = Path('data/seen_articles.json')
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_seen_articles(seen):
    """Сохраняем отправленные статьи"""
    Path('data').mkdir(exist_ok=True)
    with open('data/seen_articles.json', 'w', encoding='utf-8') as f:
        json.dump(seen, f, ensure_ascii=False, indent=2)

def load_feeds():
    """Загружаем конфиг RSS-лент"""
    with open('config/rss_feeds.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def fetch_articles():
    """Загружаем свежие статьи из RSS-лент"""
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
                
                # Пропускаем уже обработанные
                if article_id in seen:
                    continue
                
                # Проверяем ключевые слова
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
                        'published': entry.get('published', datetime.now().isoformat()),
                    })
                    
                    seen[article_id] = datetime.now().isoformat()
            
            save_seen_articles(seen)
            
        except Exception as e:
            logger.error(f"❌ Ошибка при загрузке {feed['name']}: {e}")
    
    return all_articles

def send_to_telegram(articles):
    """Отправляем статьи в Telegram"""
    if not articles:
        logger.info("ℹ️ Нет новых статей для отправки")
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
            logger.info(f"✅ Отправлено {len(articles)} статей в Telegram")
        else:
            logger.error(f"❌ Ошибка Telegram: {response.text}")
    except Exception as e:
        logger.error(f"❌ Ошибка отправки: {e}")

def news_cycle():
    """Полный цикл: загрузка → отправка"""
    logger.info("=" * 60)
    logger.info(f"🔄 ЗАПУСК ЦИКЛА в {datetime.now().strftime('%H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        articles = fetch_articles()
        send_to_telegram(articles)
        logger.info(f"✅ Цикл завершен. Найдено {len(articles)} новых статей\n")
    except Exception as e:
        logger.error(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}", exc_info=True)

# ========== ГЛАВНОЕ ==========

if __name__ == '__main__':
    logger.info("🚀 Запуск NewsBot")
    logger.info(f"Token: {TELEGRAM_BOT_TOKEN[:10]}...")
    logger.info(f"Chat ID: {TELEGRAM_CHAT_ID}")
    
    # Создаем папки если нет
    Path('logs').mkdir(exist_ok=True)
    Path('data').mkdir(exist_ok=True)
    
    # Первый запуск
    news_cycle()
    
    # Расписание
    times = ["08:00", "13:00", "18:00"]
    for t in times:
        schedule.every().day.at(t).do(news_cycle)
        logger.info(f"📅 Расписание: {t}")
    
    logger.info("\n⏰ Бот работает. Нажмите Ctrl+C для остановки\n")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("\n🛑 Бот остановлен пользователем")
        sys.exit(0)
```

---

## 📁 Структура папок

Создайте эту структуру:

```
myclaw-newsbot/
├── config/
│   ├── .env                      ← Переменные окружения
│   ├── rss_feeds.json           ← Конфиг RSS-лент
│   └── bot_config.yaml          ← Основная конфигурация
├── data/
│   └── seen_articles.json       ← Создается автоматически
├── logs/
│   └── bot.log                  ← Создается автоматически
├── main.py                      ← Основной скрипт
├── requirements.txt             ← Зависимости
└── README.md                    ← Описание проекта
```

**Быстрое создание:**
```bash
mkdir -p myclaw-newsbot/{config,data,logs}
cd myclaw-newsbot
touch config/.env config/rss_feeds.json config/bot_config.yaml
touch main.py requirements.txt
```

---

## ✅ Чек-лист перед первым запуском

- [ ] Создал папку `myclaw-newsbot`
- [ ] Создал все конфиг-файлы в `config/`
- [ ] Заполнил `.env` с реальным Token и Chat ID
- [ ] Установил зависимости: `pip install -r requirements.txt`
- [ ] Создал папки `data/` и `logs/`
- [ ] Скопировал `main.py`
- [ ] Запустил тест: `python main.py`

---

## 🚀 Команды для быстрого старта

```bash
# 1. Создание проекта
mkdir myclaw-newsbot && cd myclaw-newsbot
mkdir -p config data logs

# 2. Создание файлов (скопируйте содержимое выше)
# Скопируйте:
#   - config/.env
#   - config/rss_feeds.json
#   - config/bot_config.yaml
#   - main.py
#   - requirements.txt

# 3. Установка
pip install -r requirements.txt

# 4. Первый запуск
python main.py

# 5. Для фонового запуска (в отдельном терминале)
nohup python main.py > logs/output.log 2>&1 &

# 6. Просмотр логов
tail -f logs/bot.log
```

**Готово! Ваш бот должен начать работать! 🎉**
