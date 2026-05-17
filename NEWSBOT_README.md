# 📰 NewsBot - Telegram News Aggregator

Автоматический бот для рассылки новостей из RSS-лент в Telegram.

## ✨ Возможности

- ✅ Парсинг RSS-лент
- ✅ Фильтрация по ключевым словам
- ✅ Удаление дубликатов
- ✅ Красивое форматирование сообщений
- ✅ Полное логирование
- ✅ Конфигурация через JSON

## 📁 Структура проекта

```
myclaw-newsbot/
├── config/
│   ├── .env                 # Переменные окружения (Token, Chat ID)
│   └── rss_feeds.json      # Конфиг источников новостей
├── data/
│   ├── seen_articles.json  # Кэш отправленных статей
│   ├── latest_articles.json # Последние загруженные статьи
│   └── test_articles.json   # Тестовые данные
├── logs/
│   └── bot.log             # Логи работы
├── main.py                 # Полная версия с расписанием (требует зависимостей)
├── main_demo.py            # Демо-версия (работает без интернета!)
├── requirements.txt        # Зависимости Python
└── README.md              # Этот файл
```

## 🚀 Быстрый старт

### Демо (работает сейчас!)

Запустите демо-версию чтобы увидеть как это работает:

```bash
python3 main_demo.py
```

Это загружает тестовые статьи и показывает как они обрабатываются.

### Реальная версия (требует интернета)

1. **Установите зависимости:**
```bash
pip install feedparser schedule python-telegram-bot --break-system-packages
```

2. **Получите Telegram Token:**
   - Откройте Telegram
   - Найдите @BotFather
   - Отправьте `/newbot`
   - Скопируйте выданный Token

3. **Получите Chat ID:**
   - Отправьте боту сообщение
   - Откройте: `https://api.telegram.org/bot{YOUR_TOKEN}/getUpdates`
   - Найдите `"chat":{"id":123456789}`
   - Скопируйте это число

4. **Отредактируйте config/.env:**
```env
TELEGRAM_BOT_TOKEN=ВАШ_ТОКЕН
TELEGRAM_CHAT_ID=ВАШ_CHAT_ID
LOG_LEVEL=INFO
SCHEDULE_TIMEZONE=Europe/Moscow
```

5. **Добавьте RSS-источники в config/rss_feeds.json:**
```json
{
  "feeds": [
    {
      "name": "Habr",
      "url": "https://habr.com/ru/feed/",
      "keywords": ["AI", "Python"],
      "limit": 10,
      "enabled": true
    }
  ]
}
```

6. **Запустите бот:**
```bash
python3 main.py
```

## 📋 Файлы конфигурации

### config/.env
```env
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID
LOG_LEVEL=INFO
SCHEDULE_TIMEZONE=Europe/Moscow
```

### config/rss_feeds.json
```json
{
  "feeds": [
    {
      "name": "Habr",
      "url": "https://habr.com/ru/feed/",
      "keywords": ["AI", "Python", "DevOps"],
      "limit": 10,
      "enabled": true
    }
  ],
  "schedule": {
    "times": ["08:00", "13:00", "18:00"],
    "timezone": "Europe/Moscow"
  }
}
```

## 📚 Примеры RSS-источников

| Источник | URL |
|----------|-----|
| Habr | https://habr.com/ru/feed/ |
| BBC News | http://feeds.bbc.co.uk/news/rss.xml |
| TechCrunch | https://techcrunch.com/feed/ |
| Medium (tag) | https://medium.com/feed/tag/technology |
| HackerNews | https://news.ycombinator.com/rss |

## 🔧 Команды

```bash
# Запустить демо (без интернета)
python3 main_demo.py

# Запустить полную версию (требует зависимостей и интернета)
python3 main.py

# Посмотреть логи
cat logs/bot.log

# Смотреть логи в реальном времени
tail -f logs/bot.log

# Очистить кэш отправленных статей
rm data/seen_articles.json

# Проверить JSON конфиг
python3 -c "import json; json.load(open('config/rss_feeds.json')); print('✓ OK')"
```

## 🐛 Типичные проблемы

### "ModuleNotFoundError: No module named 'feedparser'"
Установите зависимости:
```bash
pip install feedparser schedule python-telegram-bot --break-system-packages
```

### "Invalid token provided"
Проверьте TELEGRAM_BOT_TOKEN в config/.env (должен быть скопирован ровно).

### "Chat not found"
Получите Chat ID через API:
```
https://api.telegram.org/bot{YOUR_TOKEN}/getUpdates
```

### "Connection timeout"
Проверьте интернет и доступность RSS-лент (откройте URL в браузере).

## 📊 Структура логов

Логи хранятся в `logs/bot.log`:

```
2026-05-16 05:29:57 - INFO - 🚀 ЗАПУСК NEWSBOT (демо-версия)
2026-05-16 05:29:57 - INFO - 📥 Загружаю статьи из тестовых данных...
2026-05-16 05:29:57 - INFO - ✅ Загружено 7 статей
2026-05-16 05:29:57 - INFO - ✅ После фильтрации: 6 статей
2026-05-16 05:29:57 - INFO - ✅ ЦИКЛ ЗАВЕРШЕН УСПЕШНО
```

## 🎯 Как это работает

1. **Загрузка** - Бот загружает RSS-ленты и извлекает статьи
2. **Фильтрация** - Статьи фильтруются по ключевым словам
3. **Дедубликация** - Уже отправленные статьи исключаются
4. **Форматирование** - Сообщение красиво оформляется
5. **Отправка** - Отправляется в Telegram
6. **Логирование** - Все действия логируются

## 🚫 Ограничения

**Без интернета:**
- ❌ Не может загружать реальные RSS-ленты
- ❌ Не может отправлять в Telegram (требует API)
- ✅ Но демо-версия показывает как все работает

**Требует:**
- Python 3.8+
- Для реальной работы: feedparser, schedule, python-telegram-bot

## 🔮 Планы развития

- [ ] Интеграция с Claude API для резюме статей
- [ ] Web-интерфейс для управления
- [ ] SQLite база данных
- [ ] Email-диджесты
- [ ] Развертывание на Heroku
- [ ] Telegram команды (/latest, /search)
- [ ] Категоризация новостей

## 📝 Лицензия

MIT

## 👨‍💻 Автор

Создано для финального проекта курса MyClaw.

---

**Начните с:**
```bash
python3 main_demo.py
```

Успехов! 🚀
