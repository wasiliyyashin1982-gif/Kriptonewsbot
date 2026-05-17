# ⚡ БЫСТРЫЙ ТУТОРИАЛ: От нуля до первого сообщения (30 мин)

---

## 🎬 Шаг 1: Создание бота в Telegram (5 мин)

### Что вы будете делать:
1. Открыть Telegram
2. Найти BotFather
3. Создать бота
4. Получить токен

### Пошагово:

```
1. Откройте Telegram
2. В поле поиска введите: @BotFather
3. Откройте чат
4. Отправьте: /newbot
5. BotFather спросит имя бота
   → Введите: News Digester Bot
   → (или любое другое имя на русском)
6. BotFather спросит username
   → Введите: your_news_bot_2024
   → (username должен быть уникален и заканчиваться на _bot)
7. ✅ Получите сообщение типа:

   Congratulations! Your bot has been created. 
   You can now add a description, about section and commands. 
   Use this token to access the HTTP API:

   YOUR_TELEGRAM_BOT_TOKEN
   
   Keep your token secure and store it safely!

8. ✅ СКОПИРУЙТЕ ЭТОТ ТОКЕН - ОН ВАМ ОЧЕНЬ НУЖЕН!
```

---

## 🎬 Шаг 2: Получение своего Chat ID (5 мин)

### Что вы будете делать:
1. Отправить боту сообщение
2. Получить свой Chat ID
3. Сохранить его

### Пошагово:

```
1. В чате с BotFather нажмите на своего бота
   (там где написан username your_news_bot_2024)

2. В открытом чате бота отправьте любое сообщение
   → Например: /start
   → Или просто: привет

3. Откройте в браузере эту ссылку:
   https://api.telegram.org/botYOUR_TELEGRAM_BOT_TOKEN/getUpdates
   
   (Замените YOUR_TELEGRAM_BOT_TOKEN на ваш токен)

4. Вы получите ответ типа:
   
   {
     "ok": true,
     "result": [
       {
         "update_id": 123456789,
         "message": {
           "message_id": 1,
           "date": 1700000000,
           "chat": {
             "id": 987654321,  ← ВОТ ЭТО ЧИСЛО!
             "first_name": "Ivan",
             "type": "private"
           },
           "text": "привет"
         }
       }
     ]
   }

5. ✅ СКОПИРУЙТЕ ЭТО ЧИСЛО (987654321) - ВАША CHAT ID
```

---

## 🎬 Шаг 3: Создание файла конфигурации (5 мин)

### Команды для быстрого создания:

```bash
# Перейдите в удобную папку
cd ~/Desktop
# или
cd ~/Documents
# или создайте новую:
mkdir myclaw-newsbot && cd myclaw-newsbot

# Создайте структуру папок
mkdir config data logs

# Создайте файл .env (конфигурация)
# Копируем ниже содержимое!
cat > config/.env << 'EOF'
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID
LOG_LEVEL=INFO
SCHEDULE_TIMEZONE=Europe/Moscow
EOF

# Создайте RSS конфиг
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
    }
  ],
  "schedule": {
    "times": ["08:00", "13:00", "18:00"],
    "timezone": "Europe/Moscow"
  }
}
EOF

# Создайте requirements.txt
cat > requirements.txt << 'EOF'
feedparser==6.0.10
python-telegram-bot==20.7
requests==2.31.0
python-dotenv==1.0.0
schedule==1.2.0
EOF

# Установите зависимости
pip install -r requirements.txt
```

**Результат:**
```
myclaw-newsbot/
├── config/
│   ├── .env
│   └── rss_feeds.json
├── data/
├── logs/
└── requirements.txt
```

---

## 🎬 Шаг 4: Создание главного скрипта (5 мин)

Создайте файл `main.py` (скопируйте ниже):

```bash
cat > main.py << 'EOF'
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
EOF
```

---

## 🎬 Шаг 5: Первый запуск (3 мин)

```bash
# Убедитесь, что находитесь в папке myclaw-newsbot
pwd  # должно вывести путь с myclaw-newsbot

# Запустите бот
python main.py
```

### Что должно вывести:

```
2024-01-15 10:30:45,123 - INFO - 🚀 Запуск NewsBot
2024-01-15 10:30:45,456 - INFO - Token: 1234567890...
2024-01-15 10:30:45,789 - INFO - Chat ID: 987654321
============================================================
🔄 Цикл в 10:30:45
============================================================
2024-01-15 10:30:46,123 - INFO - 📥 Загружаю: Habr
2024-01-15 10:30:48,456 - INFO - ✅ Отправлено 5 статей
2024-01-15 10:30:48,789 - INFO - ✅ Готово. Статей: 5

⏰ Работает. Ctrl+C для остановки
```

### И вы должны получить сообщение в Telegram!

---

## ❌ ЧАСТЫЕ ОШИБКИ И РЕШЕНИЯ

### Ошибка 1: "ModuleNotFoundError: No module named 'feedparser'"

**Причина:** Не установлены зависимости

**Решение:**
```bash
pip install -r requirements.txt
```

---

### Ошибка 2: "Invalid token provided"

**Причина:** Неправильный токен в `.env`

**Решение:**
1. Откройте `.env` в текстовом редакторе
2. Проверьте, что TELEGRAM_BOT_TOKEN скопирован ровно
3. Убедитесь, нет ли пробелов в начале/конце
4. Сохраните и перезапустите: `python main.py`

---

### Ошибка 3: "Chat not found"

**Причина:** Неправильный Chat ID в `.env`

**Решение:**
1. Откройте: https://api.telegram.org/bot[ВАШ_ТОКЕН]/getUpdates
2. Найдите число в `"chat":{"id":123456789}`
3. Скопируйте это число в `.env`
4. Сохраните и перезапустите

---

### Ошибка 4: "Connection timeout"

**Причина:** Нет интернета или сайты недоступны

**Решение:**
1. Проверьте интернет: `ping google.com`
2. Проверьте RSS-ленты (откройте в браузере)
3. Перезагрузитесь или переподключитесь к VPN

---

### Ошибка 5: "No such file or directory: 'config/.env'"

**Причина:** Неправильная структура папок

**Решение:**
```bash
# Проверьте структуру
ls -la
ls -la config/
ls -la data/

# Если чего-то нет, создайте:
mkdir -p config data logs
```

---

### Ошибка 6: Бот запущен, но в Telegram ничего не приходит

**Решение:**

1. Проверьте логи:
```bash
tail -f logs/bot.log
```

2. Ищите в логах строку "✅ Отправлено"
3. Если видите "❌ Ошибка" - читайте сообщение об ошибке
4. Если логов нет - проверьте, что файл `logs/bot.log` создан

---

## 🎯 БЫСТРАЯ ПРОВЕРКА ВСЕГО

```bash
# 1. Все ли на месте?
test -f config/.env && echo "✓ .env есть" || echo "✗ .env нет"
test -f config/rss_feeds.json && echo "✓ rss_feeds.json есть" || echo "✗ нет"
test -f main.py && echo "✓ main.py есть" || echo "✗ нет"
test -f requirements.txt && echo "✓ requirements.txt есть" || echo "✗ нет"

# 2. Все ли установлено?
python -c "import feedparser; print('✓ feedparser OK')" 2>/dev/null || echo "✗ feedparser не установлен"
python -c "import telegram; print('✓ telegram OK')" 2>/dev/null || echo "✗ telegram не установлен"
python -c "import schedule; print('✓ schedule OK')" 2>/dev/null || echo "✗ schedule не установлен"

# 3. Конфиг корректен?
python -c "import json; json.load(open('config/rss_feeds.json')); print('✓ JSON синтаксис OK')" && echo "✓ JSON OK"

# 4. Токен и Chat ID?
grep -q "TELEGRAM_BOT_TOKEN" config/.env && echo "✓ TOKEN есть"
grep -q "TELEGRAM_CHAT_ID" config/.env && echo "✓ CHAT_ID есть"

# Если все ✓ - можно запускать!
```

---

## 🚀 ГОТОВО!

Если вы прошли все шаги и получили сообщение в Telegram - **ПОЗДРАВЛЯЕМ!** 🎉

Теперь можно:

1. **Добавить больше RSS-лент** в `config/rss_feeds.json`
2. **Настроить расписание** (время в `times`)
3. **Настроить фильтры** (ключевые слова)
4. **Развернуть на сервер** (VPS/Heroku/Google Cloud)

---

## 💡 СЛЕДУЮЩИЕ ШАГИ

### Для локального тестирования:
```bash
# Добавьте RSS-ленты в config/rss_feeds.json
# Измените время рассылок
# Перезапустите бот
python main.py
```

### Для развертывания на сервер:
1. Арендуйте VPS (DigitalOcean, Hetzner, AWS)
2. Установите Python 3.8+
3. Скопируйте ваш проект на сервер
4. Используйте systemd или supervisor для фонового запуска
5. Готово!

---

**Вопросы? Посмотрите логи и ищите ошибки! 📚**

**Успехов с проектом! 🚀**
