# 🎨 РАСШИРЕНИЯ И УЛУЧШЕНИЯ ДЛЯ БОТА

Когда базовый бот будет работать, вы можете добавить эти фишки!

---

## 1️⃣ ИСПОЛЬЗОВАНИЕ CLAUDE API ДЛЯ РЕЗЮМЕ

Вместо просто копирования текста статей, используйте Claude для создания кратких резюме.

### Установка:
```bash
pip install anthropic
```

### Код (`scripts/summarize.py`):

```python
from anthropic import Anthropic

def summarize_articles(articles):
    """Создает резюме статей с помощью Claude"""
    client = Anthropic()
    
    for article in articles:
        prompt = f"""Создай краткое резюме этой новостной статьи в 1-2 предложения.
        
Заголовок: {article['title']}
Содержание: {article['summary'][:500]}

Резюме (только суть, без лишних деталей):"""
        
        message = client.messages.create(
            model="claude-opus-4-1-20250805",
            max_tokens=100,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        article['summary_short'] = message.content[0].text
    
    return articles
```

### Использование:
```python
# В main.py добавьте:
from scripts.summarize import summarize_articles

# После fetch_articles():
articles = fetch_articles()
articles = summarize_articles(articles)  # <- резюме через Claude
send_to_telegram(articles)
```

---

## 2️⃣ КАТЕГОРИЗАЦИЯ НОВОСТЕЙ

Автоматически группировать новости по темам.

### Код:

```python
def categorize_articles(articles, categories=None):
    """Группирует статьи по категориям"""
    if categories is None:
        categories = {
            '🤖 AI & ML': ['AI', 'ML', 'neural', 'machine learning'],
            '🐍 Python': ['Python', 'Django', 'Flask'],
            '⚡ DevOps': ['DevOps', 'Docker', 'Kubernetes'],
            '🌐 Web': ['JavaScript', 'React', 'Node'],
            '📊 Data': ['Data', 'analytics', 'SQL'],
        }
    
    categorized = {cat: [] for cat in categories}
    uncategorized = []
    
    for article in articles:
        text = (article['title'] + ' ' + article['summary']).lower()
        found = False
        
        for category, keywords in categories.items():
            if any(kw.lower() in text for kw in keywords):
                categorized[category].append(article)
                found = True
                break
        
        if not found:
            uncategorized.append(article)
    
    return categorized, uncategorized
```

### Использование:
```python
categorized, uncategorized = categorize_articles(articles)

# Отправить по категориям
for category, items in categorized.items():
    if items:
        send_category_digest(category, items)
```

---

## 3️⃣ СОХРАНЕНИЕ В БД (SQLite)

Сохранять все статьи в базу данных для истории и поиска.

### Установка:
```bash
pip install sqlite3  # встроен в Python
```

### Код (`scripts/database.py`):

```python
import sqlite3
from datetime import datetime

class NewsDatabase:
    def __init__(self, db_path='data/news.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Создает таблицу если ее нет"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS articles
                     (id TEXT PRIMARY KEY,
                      title TEXT,
                      link TEXT,
                      feed TEXT,
                      summary TEXT,
                      added_at TIMESTAMP,
                      sent_at TIMESTAMP)''')
        conn.commit()
        conn.close()
    
    def add_article(self, article_id, title, link, feed, summary):
        """Добавляет статью в БД"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''INSERT OR IGNORE INTO articles 
                     (id, title, link, feed, summary, added_at)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (article_id, title, link, feed, summary, datetime.now()))
        conn.commit()
        conn.close()
    
    def mark_as_sent(self, article_id):
        """Отмечает статью как отправленную"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE articles SET sent_at = ? WHERE id = ?',
                  (datetime.now(), article_id))
        conn.commit()
        conn.close()
    
    def get_articles(self, limit=10, days=7):
        """Получает последние статьи за N дней"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(f'''SELECT * FROM articles 
                      WHERE added_at > datetime('now', '-{days} days')
                      ORDER BY added_at DESC
                      LIMIT ?''', (limit,))
        articles = c.fetchall()
        conn.close()
        return articles
    
    def search(self, query):
        """Ищет статьи по ключевому слову"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''SELECT * FROM articles 
                     WHERE title LIKE ? OR summary LIKE ?
                     ORDER BY added_at DESC''',
                  (f'%{query}%', f'%{query}%'))
        articles = c.fetchall()
        conn.close()
        return articles
```

### Использование:
```python
from scripts.database import NewsDatabase

db = NewsDatabase()

# Сохранить статью
db.add_article(article_id, title, link, feed, summary)

# Получить старые статьи
old_articles = db.get_articles(days=30)

# Искать
results = db.search('Python')
```

---

## 4️⃣ ВЕБ-ИНТЕРФЕЙС (Flask)

Простой веб-интерфейс для управления ботом.

### Установка:
```bash
pip install flask
```

### Код (`scripts/web_interface.py`):

```python
from flask import Flask, render_template, request, jsonify
from scripts.database import NewsDatabase
import json

app = Flask(__name__)
db = NewsDatabase()

@app.route('/')
def index():
    """Главная страница"""
    articles = db.get_articles(limit=20)
    return render_template('index.html', articles=articles)

@app.route('/api/articles')
def api_articles():
    """API для получения статей"""
    limit = request.args.get('limit', 20, type=int)
    articles = db.get_articles(limit=limit)
    return jsonify({'articles': articles})

@app.route('/api/search', methods=['POST'])
def api_search():
    """API для поиска"""
    query = request.json.get('query', '')
    results = db.search(query)
    return jsonify({'results': results})

@app.route('/api/stats')
def api_stats():
    """Статистика"""
    articles = db.get_articles(days=30, limit=1000)
    return jsonify({
        'total': len(articles),
        'sources': list(set(a[3] for a in articles)),
        'period': '30 дней'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

### Запуск:
```bash
python -m scripts.web_interface
# Откройте http://localhost:5000
```

---

## 5️⃣ ИНТЕГРАЦИЯ С TELEGRAM КОМАНДАМИ

Добавить команды для взаимодействия с ботом.

### Код:

```python
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    await update.message.reply_text(
        "👋 Привет! Я бот-новостник.\n"
        "/latest - последние новости\n"
        "/search - поиск по темам\n"
        "/stats - статистика"
    )

async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /latest"""
    db = NewsDatabase()
    articles = db.get_articles(limit=5)
    
    message = "📰 *Последние новости:*\n\n"
    for article in articles:
        message += f"• *{article[1]}*\n"
        message += f"  [{article[4][:30]}...]({article[2]})\n\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /search"""
    if not context.args:
        await update.message.reply_text("Используйте: /search ключевое_слово")
        return
    
    query = ' '.join(context.args)
    db = NewsDatabase()
    results = db.search(query)
    
    message = f"🔍 *Результаты поиска '{query}':* ({len(results)})\n\n"
    for article in results[:5]:
        message += f"• {article[1]}\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

# В main.py:
# app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
# app.add_handler(CommandHandler("start", start))
# app.add_handler(CommandHandler("latest", latest))
# app.add_handler(CommandHandler("search", search_command))
# app.run_polling()
```

---

## 6️⃣ ОТПРАВКА ДИДЖЕСТА НА EMAIL

Отправлять красивый HTML-диджест по email.

### Установка:
```bash
pip install smtplib email
```

### Код:

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email_digest(articles, email_to):
    """Отправляет диджест на email"""
    email_from = "your_email@gmail.com"
    password = "your_app_password"  # Используйте App Password для Gmail!
    
    # Создаем HTML
    html = f"""
    <html>
    <body style="font-family: Arial;">
        <h2>📰 Дневной дайджест новостей</h2>
        <p>Вот свежие новости за день:</p>
        <ul>
    """
    
    for article in articles:
        html += f"""
        <li>
            <strong>{article['title']}</strong><br>
            Источник: {article['feed']}<br>
            <a href="{article['link']}">Читать →</a>
        </li>
        """
    
    html += """
        </ul>
        <hr>
        <p><small>Автоматическое письмо от NewsBot</small></p>
    </body>
    </html>
    """
    
    # Отправляем
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "📰 Дневной дайджест новостей"
    msg['From'] = email_from
    msg['To'] = email_to
    
    msg.attach(MIMEText(html, 'html'))
    
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(email_from, password)
            server.send_message(msg)
        logger.info("✅ Email отправлен")
    except Exception as e:
        logger.error(f"❌ Ошибка email: {e}")

# Использование:
# send_email_digest(articles, 'your_email@gmail.com')
```

---

## 7️⃣ ДЕПЛОЙ НА HEROKU

Запуск бота 24/7 в облаке бесплатно.

### Файл `Procfile`:

```
worker: python main.py
```

### Файл `runtime.txt`:

```
python-3.11.0
```

### Команды:

```bash
# Установка Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Логин
heroku login

# Создание приложения
heroku create your-newsbot-name

# Установка переменных
heroku config:set TELEGRAM_BOT_TOKEN="ваш токен"
heroku config:set TELEGRAM_CHAT_ID="ваш chat id"

# Деплой
git push heroku main

# Просмотр логов
heroku logs --tail
```

---

## 8️⃣ МОНИТОРИНГ И АЛЕРТЫ

Получайте уведомления об ошибках.

### Код:

```python
def send_alert(message):
    """Отправляет алерт об ошибке"""
    payload = {
        'chat_id': TELEGRAM_ALERT_CHAT_ID,
        'text': f"⚠️ АЛЕРТ: {message}",
        'parse_mode': 'Markdown'
    }
    
    try:
        requests.post(TELEGRAM_API_URL, json=payload)
    except:
        pass

# Использование:
try:
    articles = fetch_articles()
except Exception as e:
    send_alert(f"Ошибка загрузки RSS: {str(e)}")
```

---

## 9️⃣ КЭШИРОВАНИЕ И ОПТИМИЗАЦИЯ

Кэшируйте результаты для более быстрой работы.

```python
from functools import lru_cache
from datetime import datetime, timedelta

class CachedFetcher:
    def __init__(self, cache_time_minutes=30):
        self.cache_time = timedelta(minutes=cache_time_minutes)
        self.last_update = {}
        self.cache = {}
    
    @lru_cache(maxsize=128)
    def fetch_with_cache(self, feed_url):
        """Кэширует результаты"""
        if feed_url in self.cache:
            if datetime.now() - self.last_update[feed_url] < self.cache_time:
                return self.cache[feed_url]
        
        # Загружаем
        parsed = feedparser.parse(feed_url)
        self.cache[feed_url] = parsed.entries
        self.last_update[feed_url] = datetime.now()
        
        return parsed.entries
```

---

## 🎯 ПРИМЕРЫ ИНТЕГРАЦИЙ

### С OpenWeather API:
```python
# Отправляйте погоду вместе с новостями
import requests

def get_weather(city='Moscow'):
    url = f"https://api.openweathermap.org/data/2.5/weather"
    params = {'q': city, 'appid': 'YOUR_API_KEY'}
    response = requests.get(url, params=params).json()
    return response['main']['temp']
```

### С календарем событий:
```python
# Напоминайте о событиях вместе с новостями
import icalendar

def get_upcoming_events():
    # Парсим ICS файл
    cal = icalendar.Calendar.from_ical(ics_content)
    return cal.walk('VEVENT')
```

### С аналитикой (Google Analytics):
```python
# Отправляйте трафик-статистику
from google.analytics.data_v1beta import BetaAnalyticsDataClient

def get_page_views():
    # Google Analytics интеграция
    pass
```

---

## 🚀 РЕКОМЕНДУЕМЫЙ ПОРЯДОК ВНЕДРЕНИЯ

1. **Базовый бот** (уже работает) ✅
2. **Категоризация** (5 мин для добавления)
3. **SQLite БД** (15 мин)
4. **Команды Telegram** (20 мин)
5. **Web-интерфейс** (30 мин)
6. **Email-диджесты** (20 мин)
7. **Heroku деплой** (30 мин)
8. **Мониторинг** (15 мин)

---

## 💡 ИДЕИ ДАЛЬНЕЙШЕГО РАЗВИТИЯ

- [ ] Интеграция с ChatGPT для анализа сентимента
- [ ] Рекомендации (что вам нравится, то показываем чаще)
- [ ] Групповые подписки (разные группы - разные темы)
- [ ] Мобильное приложение
- [ ] Синхронизация с Slack/Discord
- [ ] Голосовые сообщения (Text-to-Speech)
- [ ] Интеграция с Notion/Obsidian для сохранения
- [ ] Анализ трендов по времени

---

**Когда будете готовы добавлять эти фишки - дайте мне знать! Помогу с кодом.** 🚀
