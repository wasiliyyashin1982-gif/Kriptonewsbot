#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NewsBot Demo - Telegram news aggregator
Демонстрационная версия для тестирования без интернета
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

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
                    parts = line.split('=', 1)
                    if len(parts) == 2:
                        key, value = parts
                        env[key.strip()] = value.strip()
    
    return env

def load_test_articles():
    """Загружает тестовые статьи для демонстрации"""
    test_file = DATA_DIR / 'test_articles.json'
    
    if test_file.exists():
        with open(test_file, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
        
        all_articles = []
        for feed in test_data.get('feeds', []):
            for article in feed.get('articles', []):
                all_articles.append({
                    'feed': feed['name'],
                    'title': article['title'],
                    'link': article['link'],
                    'summary': article['summary'],
                })
        
        return all_articles
    
    return []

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

def filter_articles(articles, config):
    """Фильтрует статьи по ключевым словам"""
    feeds_config = config.get('feeds', [])
    seen = load_seen_articles()
    
    filtered = []
    updated_seen = seen.copy()
    
    for article in articles:
        article_id = article['link']
        
        # Пропускаем уже обработанные
        if article_id in seen:
            continue
        
        # Проверяем по фиду какие ключевые слова применяются
        feed_config = next(
            (f for f in feeds_config if f['name'] == article['feed']),
            None
        )
        
        if not feed_config:
            continue
        
        keywords = feed_config.get('keywords', [])
        
        if keywords:
            text_to_check = (article['title'] + ' ' + article['summary']).lower()
            has_keyword = any(kw.lower() in text_to_check for kw in keywords)
            
            if has_keyword:
                filtered.append(article)
                updated_seen[article_id] = datetime.now().isoformat()
        else:
            filtered.append(article)
            updated_seen[article_id] = datetime.now().isoformat()
    
    save_seen_articles(updated_seen)
    return filtered

def load_feeds_config():
    """Загружает конфиг RSS-лент"""
    feeds_file = CONFIG_DIR / 'rss_feeds.json'
    
    if feeds_file.exists():
        with open(feeds_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {'feeds': [], 'schedule': {'times': ['08:00', '13:00', '18:00']}}

def format_message(articles):
    """Форматирует сообщение для Telegram"""
    if not articles:
        return "ℹ️ Нет новых статей"
    
    message = f"📰 *НОВОСТИ* ({len(articles)} статей)\n"
    message += f"_Обновлено: {datetime.now().strftime('%H:%M %d.%m.%Y')}_\n\n"
    
    for i, article in enumerate(articles[:10], 1):
        message += f"{i}. *{article['title'][:60]}*\n"
        message += f"   Источник: `{article['feed']}`\n"
        if article['link']:
            message += f"   [Читать →]({article['link']})\n"
        message += "\n"
    
    return message

def send_to_telegram(articles, env):
    """
    Отправляет статьи в Telegram
    ТРЕБУЕТ: TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID в .env
    ТРЕБУЕТ: Установленный пакет python-telegram-bot
    """
    token = env.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat_id = env.get('TELEGRAM_CHAT_ID', '').strip()
    
    if token.startswith('PLACEHOLDER') or chat_id.startswith('PLACEHOLDER'):
        log('⚠️  ОШИБКА: Token или Chat ID не установлены!', 'WARNING')
        log('⚠️  Отредактируйте config/.env и добавьте реальные значения', 'WARNING')
        return False
    
    if not token or not chat_id:
        log('⚠️  ОШИБКА: Token и Chat ID пусты!', 'WARNING')
        return False
    
    try:
        # Пытаемся импортировать telegram библиотеку
        from telegram import Bot
        from telegram.error import TelegramError
        
        bot = Bot(token=token)
        message = format_message(articles)
        
        # Отправляем сообщение
        bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode='Markdown',
            disable_web_page_preview=True
        )
        
        log(f'✅ Отправлено {len(articles)} статей в Telegram')
        return True
    
    except ImportError:
        log('❌ Библиотека python-telegram-bot не установлена!', 'ERROR')
        log('Установите: pip install python-telegram-bot --break-system-packages', 'WARNING')
        return False
    
    except Exception as e:
        log(f'❌ Ошибка отправки в Telegram: {e}', 'ERROR')
        return False

def save_articles_locally(articles):
    """Сохраняет статьи в JSON локально"""
    output_file = DATA_DIR / 'latest_articles.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    
    log(f'💾 Статьи сохранены в {output_file}')
    return output_file

def news_cycle(use_test_data=True):
    """Полный цикл: загрузка -> фильтрация -> отправка"""
    log("=" * 70)
    log(f"🔄 ЦИКЛ НОВОСТЕЙ в {datetime.now().strftime('%H:%M:%S')}")
    log("=" * 70)
    
    try:
        # Загружаем конфиг
        config = load_feeds_config()
        env = load_env()
        
        # Загружаем статьи
        if use_test_data:
            log("📥 Загружаю статьи из тестовых данных...")
            articles = load_test_articles()
        else:
            log("📥 Загружаю статьи из RSS...")
            # Здесь будет реальный парсинг RSS
            articles = []
        
        if not articles:
            log("❌ Не загружены статьи", 'WARNING')
            return
        
        log(f"✅ Загружено {len(articles)} статей")
        
        # Фильтруем по ключевым словам
        filtered = filter_articles(articles, config)
        
        if not filtered:
            log("ℹ️ Нет статей соответствующих критериям фильтрации")
            return
        
        log(f"✅ После фильтрации: {len(filtered)} статей")
        
        # Сохраняем локально
        save_articles_locally(filtered)
        
        # Отправляем в Telegram (если Token установлен)
        if env.get('TELEGRAM_BOT_TOKEN', '').startswith('PLACEHOLDER'):
            log("ℹ️ Token не установлен - пропускаю отправку в Telegram", 'INFO')
            log("📝 Форматированное сообщение:")
            log(format_message(filtered))
        else:
            send_to_telegram(filtered, env)
        
        log("✅ ЦИКЛ ЗАВЕРШЕН УСПЕШНО\n")
        
    except Exception as e:
        log(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}", 'ERROR')
        import traceback
        log(traceback.format_exc(), 'ERROR')

def main():
    """Главная функция"""
    log("🚀 ЗАПУСК NEWSBOT (демо-версия)")
    log("=" * 70)
    
    env = load_env()
    token = env.get('TELEGRAM_BOT_TOKEN', 'NOT SET')
    chat_id = env.get('TELEGRAM_CHAT_ID', 'NOT SET')
    
    log(f"📋 Конфигурация:")
    log(f"   Token: {token[:15]}..." if len(token) > 15 else f"   Token: {token}")
    log(f"   Chat ID: {chat_id}")
    log("")
    
    # Запускаем цикл с тестовыми данными
    news_cycle(use_test_data=True)
    
    log("📚 ВАЖНАЯ ИНФОРМАЦИЯ:")
    log("")
    log("1. Для реальной работы установите зависимости:")
    log("   pip install feedparser schedule python-telegram-bot --break-system-packages")
    log("")
    log("2. Добавьте ваш Token и Chat ID в config/.env")
    log("")
    log("3. Добавьте реальные RSS-источники в config/rss_feeds.json")
    log("")
    log("4. Используйте полную версию main.py с расписанием (см. документацию)")
    log("")

if __name__ == '__main__':
    main()
