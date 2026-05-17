#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NewsBot - Telegram news aggregator
Версия без зависимостей для локального тестирования
"""

import json
import urllib.request
import urllib.error
import urllib.parse
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Конфигурация
CONFIG_DIR = Path(__file__).parent / 'config'
DATA_DIR = Path(__file__).parent / 'data'
LOGS_DIR = Path(__file__).parent / 'logs'

# Создаем папки если нет
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Логирование
LOG_FILE = LOGS_DIR / 'bot.log'

def log(message, level='INFO'):
    """Логирует сообщение в файл и консоль"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_message = f'{timestamp} - {level} - {message}'
    print(log_message)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_message + '\n')

def load_env():
    """Загружает переменные окружения из .env"""
    env = {}
    env_file = CONFIG_DIR / '.env'
    
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    env[key.strip()] = value.strip()
    
    return env

def load_feeds():
    """Загружает конфиг RSS-лент"""
    feeds_file = CONFIG_DIR / 'rss_feeds.json'
    
    if feeds_file.exists():
        with open(feeds_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {'feeds': [], 'schedule': {'times': ['08:00', '13:00', '18:00']}}

def load_seen_articles():
    """Загружает список уже обработанных статей"""
    seen_file = DATA_DIR / 'seen_articles.json'
    
    if seen_file.exists():
        with open(seen_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {}

def save_seen_articles(seen):
    """Сохраняет список обработанных статей"""
    seen_file = DATA_DIR / 'seen_articles.json'
    
    with open(seen_file, 'w', encoding='utf-8') as f:
        json.dump(seen, f, ensure_ascii=False, indent=2)

def parse_rss_simple(url):
    """
    Простой RSS парсер без зависимостей
    Парсит только базовые элементы
    """
    try:
        # Добавляем User-Agent чтобы избежать блокировок
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=10) as response:
            content = response.read().decode('utf-8')
        
        # Очень простой парсинг (без XML парсера)
        articles = []
        
        # Ищем <item> элементы
        import re
        items = re.findall(r'<item>.*?</item>', content, re.DOTALL)
        
        for item in items[:10]:  # Максимум 10 статей
            # Заголовок: поддержка CDATA
            title_match = re.search(r'<title[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', item, re.DOTALL)
            title = (title_match.group(1).strip() if title_match else 'No title')

            # Ссылка: 1) <link>url</link>  2) CDATA  3) Atom href=  4) <guid>
            link = ''
            link_match = re.search(r'<link[^>]*>(?:<!\[CDATA\[)?(https?://[^\s<\]]+?)(?:\]\]>)?</link>', item)
            if link_match:
                link = link_match.group(1).strip()
            if not link:
                link_match = re.search(r'<link[^>]+href=["\']([^"\']+)["\']', item)
                if link_match:
                    link = link_match.group(1).strip()
            if not link:
                guid_match = re.search(r'<guid[^>]*>(?:<!\[CDATA\[)?(https?://[^\s<\]]+?)(?:\]\]>)?</guid>', item)
                if guid_match:
                    link = guid_match.group(1).strip()

            # Описание: поддержка CDATA, очистка HTML
            desc_match = re.search(r'<description[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>', item, re.DOTALL)
            raw_desc = desc_match.group(1).strip() if desc_match else ''
            description = strip_html(raw_desc)[:300]
            
            # ID для отслеживания
            article_id = link or title
            
            articles.append({
                'title': title[:100],
                'link': link,
                'summary': description[:200],
                'id': article_id
            })
        
        return articles
    
    except Exception as e:
        log(f'❌ Ошибка при парсинге {url}: {e}', 'ERROR')
        return []

def fetch_articles():
    """Загружает свежие статьи из всех RSS-лент"""
    feeds_config = load_feeds()
    seen = load_seen_articles()
    all_articles = []
    
    for feed in feeds_config.get('feeds', []):
        if not feed.get('enabled', True):
            continue
        
        log(f"📥 Загружаю: {feed['name']}")
        
        articles = parse_rss_simple(feed['url'])
        
        for article in articles:
            article_id = article['id']
            
            # Пропускаем уже обработанные
            if article_id in seen:
                continue
            
            # Проверяем ключевые слова
            text_to_check = (article['title'] + ' ' + article['summary']).lower()
            
            has_keyword = any(
                kw.lower() in text_to_check
                for kw in feed.get('keywords', [])
            )
            
            if has_keyword or not feed.get('keywords'):
                all_articles.append({
                    'feed': feed['name'],
                    'title': article['title'],
                    'link': article['link'],
                    'summary': article['summary'],
                })
                
                seen[article_id] = datetime.now().isoformat()
        
        save_seen_articles(seen)
    
    return all_articles

def strip_html(text):
    """Убирает HTML теги и лишние пробелы из текста"""
    import re
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)   # &amp; &nbsp; и т.д.
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def translate_text(text):
    """Переводит текст на русский через Google Translate (без API ключа)"""
    if not text:
        return text
    try:
        url = 'https://translate.googleapis.com/translate_a/single'
        params = urllib.parse.urlencode({
            'client': 'gtx',
            'sl': 'auto',
            'tl': 'ru',
            'dt': 't',
            'q': text,
        })
        request = urllib.request.Request(
            f'{url}?{params}',
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            translated = ''.join(part[0] for part in result[0] if part[0])
            return translated
    except Exception as e:
        log(f'⚠️ Ошибка перевода: {e}', 'WARNING')
        return text

def translate_articles(articles):
    """Переводит заголовки и описания всех статей на русский"""
    log(f'🌐 Перевожу {len(articles)} статей...')
    for article in articles:
        article['title_ru'] = translate_text(article['title'])
        if article.get('summary'):
            article['summary_ru'] = translate_text(article['summary'][:250])
        else:
            article['summary_ru'] = ''
    log('✅ Перевод завершён')
    return articles

def save_articles_to_file(articles):
    """Сохраняет статьи в JSON для проверки"""
    output_file = DATA_DIR / 'latest_articles.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    
    log(f'✅ Статьи сохранены в {output_file}')

def format_message(articles):
    """Форматирует сообщение для Telegram"""
    message = f"📰 *НОВОСТИ* ({len(articles)} статей)\n"
    message += f"_Обновлено: {datetime.now().strftime('%H:%M %d.%m.%Y')}_\n\n"
    
    for i, article in enumerate(articles[:10], 1):
        title = article.get('title_ru') or article['title']
        summary = article.get('summary_ru') or article.get('summary', '')
        message += f"{i}. *{title[:100]}*\n"
        if summary:
            message += f"   _{summary[:150]}_\n"
        message += f"   {article['feed']}"
        if article['link']:
            message += f" · [Читать →]({article['link']})"
        message += "\n\n"
    
    return message

def simulate_telegram_send(articles):
    """Отправляет сообщение в Telegram через Bot API"""
    env = load_env()
    token = env.get('TELEGRAM_BOT_TOKEN', '')
    chat_id = env.get('TELEGRAM_CHAT_ID', '')

    if not token or not chat_id:
        log('❌ TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не установлены в config/.env', 'ERROR')
        return False

    message = format_message(articles)

    url = f'https://api.telegram.org/bot{token}/sendMessage'
    payload = urllib.parse.urlencode({
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'Markdown',
        'disable_web_page_preview': 'true',
    }).encode('utf-8')

    try:
        request = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode('utf-8'))
            if result.get('ok'):
                log(f'✅ Отправлено {len(articles)} статей в Telegram (chat {chat_id})')
                return True
            else:
                log(f'❌ Telegram вернул ошибку: {result}', 'ERROR')
    except Exception as e:
        log(f'❌ Ошибка отправки в Telegram: {e}', 'ERROR')

    return False

MONTHS_RU = {
    'January': 'января', 'February': 'февраля', 'March': 'марта',
    'April': 'апреля', 'May': 'мая', 'June': 'июня',
    'July': 'июля', 'August': 'августа', 'September': 'сентября',
    'October': 'октября', 'November': 'ноября', 'December': 'декабря',
}
DAYS_RU = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
SAMARA_OFFSET = 4  # UTC+4

def fetch_calendar_events():
    """Загружает события высокой важности на ближайшие 7 дней через TradingView"""
    now_utc = datetime.utcnow()
    week_later = now_utc + timedelta(days=7)
    from_str = now_utc.strftime('%Y-%m-%dT00:00:00.000Z')
    to_str = week_later.strftime('%Y-%m-%dT23:59:59.000Z')

    url = (
        f'https://economic-calendar.tradingview.com/events'
        f'?from={urllib.parse.quote(from_str)}&to={urllib.parse.quote(to_str)}'
        f'&countries=US,EU,GB,CN'
    )
    try:
        request = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Origin': 'https://www.tradingview.com',
            'Referer': 'https://www.tradingview.com/',
        })
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode('utf-8'))
            events = data if isinstance(data, list) else data.get('result', [])
            # Только высокая важность (importance == 1)
            return [e for e in events if e.get('importance') == 1]
    except Exception as e:
        log(f'⚠️ Ошибка загрузки календаря: {e}', 'WARNING')
        return []

def parse_event_date(date_str):
    """Парсит ISO дату события (UTC) и конвертирует в самарское время"""
    try:
        dt_utc = datetime.strptime(date_str[:19], '%Y-%m-%dT%H:%M:%S')
        return dt_utc + timedelta(hours=SAMARA_OFFSET)
    except Exception:
        return None

def format_date_ru(dt):
    """Форматирует дату по-русски с днём недели"""
    month = MONTHS_RU.get(dt.strftime('%B'), dt.strftime('%B'))
    day_name = DAYS_RU[dt.weekday()]
    return f"{day_name}, {dt.day} {month}"

def format_calendar_message(events):
    """Форматирует пост с экономическим календарём"""
    if not events:
        return None

    now_local = datetime.utcnow() + timedelta(hours=SAMARA_OFFSET)
    week_end = now_local + timedelta(days=7)

    parsed = []
    for e in events:
        dt = parse_event_date(e.get('date', ''))
        if dt and now_local.date() <= dt.date() <= week_end.date():
            parsed.append((dt, e))
    parsed.sort(key=lambda x: x[0])

    if not parsed:
        return None

    message = "📅 *ЭКОНОМИЧЕСКИЙ КАЛЕНДАРЬ*\n"
    message += f"_{now_local.strftime('%d.%m')} — {week_end.strftime('%d.%m.%Y')}_\n"
    message += "_Только события высокой важности_ 🟢\n\n"

    current_day = None
    for dt, event in parsed:
        if dt.date() != current_day:
            current_day = dt.date()
            message += f"📆 *{format_date_ru(dt)}*\n"

        title = event.get('title_ru') or event.get('title', '')
        country = event.get('country', '')
        time_str = dt.strftime('%H:%M')
        forecast = str(event.get('forecast', '') or '')
        previous = str(event.get('previous', '') or '')

        message += f"  🟢 {title} `{country}` — {time_str}\n"
        if forecast or previous:
            parts = []
            if forecast:
                parts.append(f"Прогноз: {forecast}")
            if previous:
                parts.append(f"Пред: {previous}")
            message += f"     _{'  |  '.join(parts)}_\n"

    return message

def send_calendar_post(events):
    """Отправляет пост с календарём в Telegram"""
    env = load_env()
    token = env.get('TELEGRAM_BOT_TOKEN', '')
    chat_id = env.get('TELEGRAM_CHAT_ID', '')

    if not token or not chat_id:
        return False

    message = format_calendar_message(events)
    if not message:
        log('ℹ️ Нет событий для календаря на ближайшие 7 дней')
        return False

    url = f'https://api.telegram.org/bot{token}/sendMessage'
    payload = urllib.parse.urlencode({
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'Markdown',
        'disable_web_page_preview': 'true',
    }).encode('utf-8')

    try:
        request = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode('utf-8'))
            if result.get('ok'):
                log('✅ Календарь отправлен в Telegram')
                return True
            else:
                log(f'❌ Telegram вернул ошибку: {result}', 'ERROR')
    except Exception as e:
        log(f'❌ Ошибка отправки календаря: {e}', 'ERROR')

    return False

def run_news():
    """Только новости"""
    log("=" * 60)
    log(f"📰 Новости — {datetime.now().strftime('%H:%M:%S')}")
    log("=" * 60)
    try:
        articles = fetch_articles()
        if articles:
            articles = translate_articles(articles)
        save_articles_to_file(articles)
        if articles:
            simulate_telegram_send(articles)
            log(f"✅ Отправлено статей: {len(articles)}")
        else:
            log("ℹ️ Нет новых статей")
    except Exception as e:
        log(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}", 'ERROR')

def run_calendar():
    """Только календарь"""
    log("=" * 60)
    log(f"📅 Календарь — {datetime.now().strftime('%H:%M:%S')}")
    log("=" * 60)
    try:
        cal_events = fetch_calendar_events()
        if cal_events:
            log(f'🌐 Перевожу {len(cal_events)} событий...')
            for event in cal_events:
                event['title_ru'] = translate_text(event['title'])
            send_calendar_post(cal_events)
        else:
            log('ℹ️ Нет событий в календаре')
    except Exception as e:
        log(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}", 'ERROR')

def news_cycle():
    """Новости + календарь вместе"""
    run_news()
    run_calendar()

def send_message(token, chat_id, text):
    """Отправляет сообщение в конкретный чат"""
    url = f'https://api.telegram.org/bot{token}/sendMessage'
    payload = urllib.parse.urlencode({
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'Markdown',
        'disable_web_page_preview': 'true',
    }).encode('utf-8')
    try:
        request = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        log(f'❌ Ошибка отправки: {e}', 'ERROR')
        return {}

def handle_command(token, chat_id, command, user_name):
    """Обрабатывает команду от пользователя"""
    log(f'📨 Команда {command} от {user_name} (chat {chat_id})')

    if command in ('/start', '/help'):
        text = (
            "👋 *Привет! Я KriptoNews бот*\n\n"
            "Доступные команды:\n"
            "📰 /news — свежие крипто-новости\n"
            "📅 /calendar — экономический календарь на неделю\n"
            "📌 /all — новости + календарь вместе"
        )
        send_message(token, chat_id, text)

    elif command == '/news':
        send_message(token, chat_id, "⏳ Загружаю новости, подождите...")
        articles = fetch_articles()
        if articles:
            articles = translate_articles(articles)
            msg = format_message(articles)
            send_message(token, chat_id, msg)
        else:
            send_message(token, chat_id, "ℹ️ Нет новых статей на данный момент.")

    elif command == '/calendar':
        send_message(token, chat_id, "⏳ Загружаю календарь, подождите...")
        events = fetch_calendar_events()
        if events:
            for event in events:
                event['title_ru'] = translate_text(event['title'])
            msg = format_calendar_message(events)
            if msg:
                send_message(token, chat_id, msg)
            else:
                send_message(token, chat_id, "ℹ️ Нет событий на ближайшую неделю.")
        else:
            send_message(token, chat_id, "ℹ️ Не удалось загрузить календарь.")

    elif command == '/all':
        send_message(token, chat_id, "⏳ Загружаю всё, подождите...")
        articles = fetch_articles()
        if articles:
            articles = translate_articles(articles)
            send_message(token, chat_id, format_message(articles))
        events = fetch_calendar_events()
        if events:
            for event in events:
                event['title_ru'] = translate_text(event['title'])
            msg = format_calendar_message(events)
            if msg:
                send_message(token, chat_id, msg)

def run_bot():
    """Интерактивный режим — слушает команды пользователей"""
    env = load_env()
    token = env.get('TELEGRAM_BOT_TOKEN', '')
    if not token:
        log('❌ Нет токена в config/.env', 'ERROR')
        return

    log('🤖 Бот запущен и ждёт команды...')
    log('   /start, /help — справка')
    log('   /news — новости')
    log('   /calendar — календарь')
    log('   /all — всё вместе')
    log('   Остановить: Ctrl+C')

    offset = 0
    while True:
        try:
            url = (
                f'https://api.telegram.org/bot{token}/getUpdates'
                f'?offset={offset}&timeout=30'
            )
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=35) as response:
                data = json.loads(response.read().decode('utf-8'))

            for update in data.get('result', []):
                offset = update['update_id'] + 1
                msg = update.get('message', {})
                text = msg.get('text', '')
                chat_id = msg.get('chat', {}).get('id')
                user = msg.get('from', {}).get('username', 'unknown')

                if not text or not chat_id:
                    continue

                # Берём только команду (без @botname и аргументов)
                command = text.split()[0].split('@')[0].lower()
                if command in ('/start', '/help', '/news', '/calendar', '/all'):
                    handle_command(token, chat_id, command, user)

        except KeyboardInterrupt:
            log('👋 Бот остановлен.')
            break
        except Exception as e:
            log(f'⚠️ Ошибка polling: {e}', 'WARNING')
            time.sleep(5)

def main():
    import sys
    env = load_env()

    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'

    if mode == 'bot':
        log("🤖 Запуск интерактивного бота")
        run_bot()
    else:
        log("🚀 Запуск NewsBot")
        log(f"Token: {env.get('TELEGRAM_BOT_TOKEN', 'NOT SET')[:10]}...")
        log(f"Chat ID: {env.get('TELEGRAM_CHAT_ID', 'NOT SET')}")
        if mode == 'news':
            run_news()
        elif mode == 'calendar':
            run_calendar()
        else:
            news_cycle()
        log("✅ Готово. Проверьте logs/bot.log для деталей.")

if __name__ == '__main__':
    main()
