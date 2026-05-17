# 🚀 Полный гайд: MyClaw + News Bot на RSS

## Часть 1: Подготовка окружения

### Требования:
- Python 3.8+
- Git
- pip (менеджер пакетов Python)
- Telegram Bot Token (получим в процессе)

### Шаг 1: Установка Python зависимостей

```bash
# Обновляем pip
python3 -m pip install --upgrade pip

# Устанавливаем необходимые библиотеки для работы с RSS и Telegram
pip install python-telegram-bot feedparser requests aiohttp python-dotenv schedule
```

---

## Часть 2: Установка MyClaw

### Вариант 1: Установка из GitHub (рекомендуется)

```bash
# Клонируем репозиторий MyClaw
git clone https://github.com/MyClaw/myclaw.git
cd myclaw

# Устанавливаем зависимости
pip install -r requirements.txt

# Проверяем установку
python3 -m myclaw --version
```

### Вариант 2: Установка через pip (если доступно)

```bash
pip install myclaw
```

### Вариант 3: Docker (самый простой способ)

```bash
# Если у вас установлен Docker
docker pull myclaw/myclaw:latest
docker run -d --name myclaw -v $(pwd)/config:/app/config myclaw/myclaw:latest
```

---

## Часть 3: Создание Telegram бота

### Шаг 1: Создаем бота через BotFather

1. Откройте Telegram
2. Найдите и откройте чат с **@BotFather**
3. Отправьте команду `/newbot`
4. Следуйте инструкциям:
   - Введите имя бота: `NewsBot` или что-то похожее
   - Введите username: `your_username_newsbot` (должен быть уникален и заканчиваться на _bot)

5. **BotFather выдаст вам токен**, похожий на:
   ```
   YOUR_TELEGRAM_BOT_TOKEN
   ```

6. Сохраните этот токен — он вам нужен для конфигурации!

---

## Часть 4: Структура проекта

Создайте следующую структуру папок:

```
myclaw-newsbot/
├── config/
│   ├── bot_config.yaml
│   ├── rss_feeds.json
│   └── .env
├── scripts/
│   ├── fetch_rss.py
│   ├── process_news.py
│   └── send_to_telegram.py
├── logs/
│   └── bot.log
├── data/
│   └── seen_articles.json
└── main.py
```

**Создайте папки:**
```bash
mkdir -p myclaw-newsbot/{config,scripts,logs,data}
cd myclaw-newsbot
```

---

## Часть 5: Конфигурационные файлы

### Файл 1: `.env` (в папке config/)

Создайте файл `config/.env`:

```env
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID
LOG_LEVEL=INFO
SCHEDULE_TIMEZONE=Europe/Moscow
```

**Где получить CHAT_ID:**
1. Отправьте любое сообщение боту (чтобы он был в диалоге)
2. Откройте в браузере: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
3. Найдите `"chat":{"id":<ВОТ_ЭТО_ЧИСЛО>}`

### Файл 2: `config/rss_feeds.json`

```json
{
  "feeds": [
    {
      "name": "Habr - AI",
      "url": "https://habr.com/ru/feed/",
      "keywords": ["искусственный интеллект", "AI", "ML", "нейросеть"],
      "enabled": true
    },
    {
      "name": "Medium - Technology",
      "url": "https://medium.com/feed/tag/technology",
      "keywords": ["technology", "software", "programming"],
      "enabled": true
    },
    {
      "name": "BBC News",
      "url": "http://feeds.bbc.co.uk/news/rss.xml",
      "keywords": ["technology", "business", "science"],
      "enabled": true
    },
    {
      "name": "TechCrunch",
      "url": "https://techcrunch.com/feed/",
      "keywords": ["startup", "technology", "funding"],
      "enabled": true
    }
  ],
  "schedule": {
    "times": ["08:00", "13:00", "18:00"],
    "timezone": "Europe/Moscow"
  }
}
```

### Файл 3: `config/bot_config.yaml`

```yaml
bot:
  name: NewsBot
  description: "Бот для рассылки новостей из RSS"
  
telegram:
  token: ${TELEGRAM_BOT_TOKEN}
  chat_id: ${TELEGRAM_CHAT_ID}
  
processing:
  max_articles_per_feed: 5
  min_content_length: 100
  
storage:
  seen_articles_file: data/seen_articles.json
  
logging:
  level: ${LOG_LEVEL}
  file: logs/bot.log
```

---

## Часть 6: Основной скрипт (`scripts/fetch_rss.py`)

```python
import feedparser
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RSSFetcher:
    def __init__(self, feeds_config_path):
        with open(feeds_config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        self.seen_articles = self._load_seen_articles()
    
    def _load_seen_articles(self):
        """Загружаем уже обработанные статьи"""
        path = Path('data/seen_articles.json')
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_seen_articles(self):
        """Сохраняем список обработанных статей"""
        with open('data/seen_articles.json', 'w', encoding='utf-8') as f:
            json.dump(self.seen_articles, f, ensure_ascii=False, indent=2)
    
    def fetch_articles(self):
        """Получаем свежие статьи из всех RSS-лент"""
        all_articles = []
        
        for feed in self.config['feeds']:
            if not feed.get('enabled', True):
                continue
            
            logger.info(f"Загружаю: {feed['name']}")
            
            try:
                parsed = feedparser.parse(feed['url'])
                articles = parsed.entries[:feed.get('limit', 10)]
                
                for article in articles:
                    article_id = article.get('id') or article.get('link')
                    
                    # Пропускаем уже обработанные
                    if article_id in self.seen_articles:
                        continue
                    
                    # Проверяем ключевые слова
                    title = article.get('title', '').lower()
                    summary = article.get('summary', '').lower()
                    
                    has_keyword = any(
                        keyword.lower() in title or keyword.lower() in summary
                        for keyword in feed.get('keywords', [])
                    )
                    
                    if has_keyword or not feed.get('keywords'):
                        all_articles.append({
                            'feed': feed['name'],
                            'title': article.get('title', 'No title'),
                            'link': article.get('link', ''),
                            'summary': article.get('summary', ''),
                            'published': article.get('published', datetime.now().isoformat()),
                        })
                        
                        self.seen_articles[article_id] = datetime.now().isoformat()
                
                self._save_seen_articles()
                
            except Exception as e:
                logger.error(f"Ошибка при загрузке {feed['name']}: {e}")
        
        return all_articles

if __name__ == '__main__':
    fetcher = RSSFetcher('config/rss_feeds.json')
    articles = fetcher.fetch_articles()
    
    # Сохраняем в JSON для обработки
    with open('data/fresh_articles.json', 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Загружено {len(articles)} новых статей")
```

---

## Часть 7: Скрипт обработки новостей (`scripts/process_news.py`)

```python
import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class NewsProcessor:
    def __init__(self):
        self.system_prompt = """Ты - профессиональный новостной аналитик. 
Твоя задача - обработать список новостей и создать краткую сводку.

Требования:
- Каждую новость пересказать в 1-2 предложения
- Выделить самое важное
- Использовать простой и понятный язык
- Форматировать с использованием markdown
- Добавить эмодзи для наглядности"""
    
    def format_articles(self, articles):
        """Форматируем статьи для обработки"""
        text = "📰 НОВЫЕ СТАТЬИ:\n\n"
        
        for i, article in enumerate(articles, 1):
            text += f"{i}. **{article['title']}**\n"
            text += f"   Источник: {article['feed']}\n"
            text += f"   Ссылка: {article['link']}\n"
            text += f"   Описание: {article['summary'][:200]}...\n\n"
        
        return text

if __name__ == '__main__':
    with open('data/fresh_articles.json', 'r', encoding='utf-8') as f:
        articles = json.load(f)
    
    processor = NewsProcessor()
    formatted = processor.format_articles(articles)
    
    with open('data/formatted_news.txt', 'w', encoding='utf-8') as f:
        f.write(formatted)
    
    print(formatted)
```

---

## Часть 8: Скрипт отправки в Telegram (`scripts/send_to_telegram.py`)

```python
import requests
import json
import logging
from pathlib import Path
from dotenv import load_dotenv
import os

# Загружаем переменные из .env
load_dotenv('config/.env')

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

logger = logging.getLogger(__name__)

class TelegramSender:
    def __init__(self, token, chat_id):
        self.token = token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    def send_message(self, message):
        """Отправляем сообщение в Telegram"""
        payload = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'Markdown'
        }
        
        try:
            response = requests.post(self.api_url, json=payload)
            if response.status_code == 200:
                logger.info("✅ Сообщение отправлено")
                return True
            else:
                logger.error(f"❌ Ошибка: {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ Ошибка отправки: {e}")
            return False
    
    def send_articles_as_news(self, articles):
        """Отправляем список статей красиво отформатированным"""
        message = "📰 **СВОДКА НОВОСТЕЙ**\n\n"
        
        for article in articles[:10]:  # Максимум 10 статей
            message += f"🔹 *{article['title']}*\n"
            message += f"Источник: `{article['feed']}`\n"
            message += f"[Читать →]({article['link']})\n\n"
        
        message += f"_Обновлено: {datetime.now().strftime('%H:%M %d.%m.%Y')}_"
        
        return self.send_message(message)

if __name__ == '__main__':
    with open('data/fresh_articles.json', 'r', encoding='utf-8') as f:
        articles = json.load(f)
    
    sender = TelegramSender(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
    sender.send_articles_as_news(articles)
```

---

## Часть 9: Главный скрипт с расписанием (`main.py`)

```python
import schedule
import time
import logging
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Загружаем конфиг
sys.path.insert(0, str(Path(__file__).parent))
load_dotenv('config/.env')

from scripts.fetch_rss import RSSFetcher
from scripts.send_to_telegram import TelegramSender
import json
import os

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def news_cycle():
    """Полный цикл: получение -> обработка -> отправка"""
    logger.info("=" * 50)
    logger.info(f"🔄 Запуск цикла новостей в {datetime.now().strftime('%H:%M:%S')}")
    logger.info("=" * 50)
    
    try:
        # 1. Загружаем новости
        logger.info("📥 Загружаю RSS-ленты...")
        fetcher = RSSFetcher('config/rss_feeds.json')
        articles = fetcher.fetch_articles()
        logger.info(f"✅ Загружено {len(articles)} новых статей")
        
        if not articles:
            logger.info("ℹ️ Нет новых статей")
            return
        
        # 2. Отправляем в Telegram
        logger.info("📤 Отправляю в Telegram...")
        sender = TelegramSender(
            os.getenv('TELEGRAM_BOT_TOKEN'),
            os.getenv('TELEGRAM_CHAT_ID')
        )
        sender.send_articles_as_news(articles)
        
        logger.info("✅ Цикл завершен успешно")
        
    except Exception as e:
        logger.error(f"❌ Ошибка в цикле новостей: {e}", exc_info=True)

def schedule_jobs():
    """Расписание рассылок"""
    times = ["08:00", "13:00", "18:00"]
    
    for time_str in times:
        schedule.every().day.at(time_str).do(news_cycle)
        logger.info(f"📅 Расписание: рассылка в {time_str}")

if __name__ == '__main__':
    logger.info("🚀 Запуск NewsBot...")
    logger.info(f"Token: {os.getenv('TELEGRAM_BOT_TOKEN')[:10]}...")
    logger.info(f"Chat ID: {os.getenv('TELEGRAM_CHAT_ID')}")
    
    # Запускаем один раз при старте
    news_cycle()
    
    # Расписание
    schedule_jobs()
    
    logger.info("⏰ Ожидаю расписание... (нажмите Ctrl+C для остановки)")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен")
        sys.exit(0)
```

---

## Часть 10: Первый запуск

### Шаг 1: Проверка конфига

```bash
cd myclaw-newsbot

# Проверяем, что все файлы на месте
ls -la config/
ls -la scripts/
```

### Шаг 2: Установка зависимостей

```bash
pip install -r requirements.txt
# или вручную:
pip install python-telegram-bot feedparser requests python-dotenv schedule
```

### Шаг 3: Первый запуск

```bash
# Запуск цикла один раз
python3 scripts/fetch_rss.py
python3 scripts/send_to_telegram.py

# Если все работает, запускаем основной бот
python3 main.py
```

### Шаг 4: Проверка логов

```bash
# Посмотреть логи
tail -f logs/bot.log

# Или все одновременно в терминале
```

---

## 🔧 Типичные проблемы и решения

### ❌ "Invalid token provided"
**Решение:** Проверьте TELEGRAM_BOT_TOKEN в `.env`. Скопируйте ровно, без пробелов.

### ❌ "Chat not found"
**Решение:** Проверьте TELEGRAM_CHAT_ID. Откройте ссылку:
```
https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
```
И найдите `chat.id`

### ❌ "Module not found"
**Решение:** Установите все зависимости:
```bash
pip install --upgrade pip
pip install feedparser requests python-telegram-bot python-dotenv schedule
```

### ❌ "Connection timeout"
**Решение:** Проверьте интернет-соединение и доступ к RSS-лентам

### ⏰ "Время не совпадает"
**Решение:** Проверьте часовой пояс в `config/rss_feeds.json`

---

## 🎯 Следующие шаги

1. **Добавьте больше RSS-лент** - отредактируйте `config/rss_feeds.json`
2. **Настройте время рассылок** - измените `times` в конфиге
3. **Улучшите обработку текста** - используйте Claude API для резюме
4. **Добавьте фильтрацию** - по темам и ключевым словам
5. **Развернитесь на сервер** - используйте VPS и systemd

---

## 📚 Полезные ресурсы

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Feedparser документация](https://pythonhosted.org/feedparser/)
- [Schedule библиотека](https://schedule.readthedocs.io/)
- [Python asyncio для асинхронных задач](https://docs.python.org/3/library/asyncio.html)

**Успехов! 🚀**
