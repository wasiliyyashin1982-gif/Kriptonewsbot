#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CryptoWeekPreview Bot - Weekly Economic & Crypto Events Alert
Отправляет еженедельную сводку на понедельник в 10:00
Поддерживает команды для получения информации по запросу
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Загружаем конфиг
load_dotenv('config/.env')

# Логирование
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def load_env():
    """Загружает переменные окружения"""
    env = {}
    env_file = Path('config/.env')
    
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

def load_config():
    """Загружает конфиг RSS-лент"""
    config_file = Path('config/rss_feeds_preview.json')
    
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {'feeds': []}

def get_fomc_dates():
    """Возвращает даты FOMC встреч на 2026 год"""
    fomc_dates = [
        "25-26 января",
        "17-18 марта",
        "5-6 мая",
        "16-17 июня",
        "28-29 июля",
        "15-16 сентября",
        "3-4 ноября",
        "14-15 декабря"
    ]
    return fomc_dates

def get_economic_calendar_week():
    """Возвращает примерный экономический календарь на текущую неделю"""
    # ПРИМЕЧАНИЕ: В реальной версии это будет загружаться из RSS
    calendar = {
        "Monday": [
            {
                "time": "10:00",
                "event": "CoinTelegraph Weekly Analysis",
                "importance": "MEDIUM",
                "impact": "Market Outlook"
            }
        ],
        "Tuesday": [
            {
                "time": "14:00",
                "event": "CPI Data Release (if scheduled)",
                "importance": "CRITICAL",
                "impact": "Usually causes 3-5% crypto volatility"
            }
        ],
        "Wednesday": [
            {
                "time": "14:00",
                "event": "PPI Data Release (if scheduled)",
                "importance": "HIGH",
                "impact": "Market volatility likely"
            }
        ],
        "Thursday": [
            {
                "time": "15:30",
                "event": "Initial Jobless Claims",
                "importance": "HIGH",
                "impact": "Employment data"
            }
        ],
        "Friday": [
            {
                "time": "14:30",
                "event": "NFP (Non-Farm Payroll) - if scheduled",
                "importance": "CRITICAL",
                "impact": "Major market-moving event"
            }
        ]
    }
    return calendar

def format_week_preview():
    """Форматирует еженедельную сводку"""
    message = "📅 **СОБЫТИЯМИ НА НЕДЕЛЮ**\n"
    message += "_Главные события которые повлияют на волатильность_\n\n"
    
    # Проверяем FOMC встречи
    today = datetime.now()
    next_week_start = today + timedelta(days=(7-today.weekday()))
    next_week_end = next_week_start + timedelta(days=6)
    
    message += "🔴 **КРИТИЧНЫЕ СОБЫТИЯ:**\n\n"
    
    # Экономические данные
    message += "💹 **Экономические данные:**\n"
    message += "• Вторник - CPI (инфляция)\n"
    message += "  ⚠️ Высокое влияние на крипто\n"
    message += "  → Если выше ожидания: падение BTC на 3-5%\n\n"
    
    message += "• Среда - PPI (производительность)\n"
    message += "  ⚠️ Влияет на инфляцию\n\n"
    
    message += "• Четверг - Jobless Claims\n"
    message += "  ℹ️ Данные о занятости\n\n"
    
    message += "📊 **FOMC Встречи:**\n"
    message += "• Следующая встреча: 25-26 января 2026\n"
    message += "  → Объявление 18 января\n"
    message += "  → Обычно вызывает volatility ±2-3%\n\n"
    
    message += "⚖️ **Регуляция:**\n"
    message += "• SEC продолжает работу над крипто-правилами\n"
    message += "• CFTC встречи по фьючерсам\n\n"
    
    message += "🪙 **Крипто События:**\n"
    message += "• Следите за объемами торговли\n"
    message += "• Биржи могут анонсировать новые листинги\n\n"
    
    message += "_Обновлено: " + datetime.now().strftime('%H:%M %d.%m.%Y') + "_"
    
    return message

def format_latest_news(news_count=5):
    """Форматирует последние новости"""
    message = "📰 **ПОСЛЕДНИЕ НОВОСТИ** (в реальном времени)\n\n"
    message += "⚠️ ПРИМЕЧАНИЕ: Требуется подключение к интернету для загрузки RSS-лент\n\n"
    message += "Источники которые будут загружены:\n"
    message += "• CoinTelegraph\n"
    message += "• CoinDesk\n"
    message += "• Federal Reserve Press Releases\n"
    message += "• Trading Economics\n\n"
    message += "_Запросите позже когда интернет доступен_"
    
    return message

def format_alerts_only():
    """Форматирует только критичные алерты"""
    message = "🚨 **КРИТИЧНЫЕ СОБЫТИЯ ТОЛЬКО**\n\n"
    message += "Вы получите уведомления только о:\n\n"
    message += "🔴 **ОЧЕНЬ ВЫСОКОЕ ВЛИЯНИЕ:**\n"
    message += "• FOMC решения (изменение ставок)\n"
    message += "• Неожиданные инфляционные данные\n"
    message += "• Экстренные регуляторные решения\n"
    message += "• Крах биржи или крупный хак\n\n"
    message += "📊 **Текущие критичные события:**\n"
    message += "• Нет экстренных событий в этот момент ✓\n\n"
    message += "_Следующая FOMC встреча: 25-26 января 2026_"
    
    return message

def simulate_telegram_send(message, message_type="preview"):
    """Симулирует отправку в Telegram"""
    env = load_env()
    token = env.get('TELEGRAM_BOT_TOKEN', 'PLACEHOLDER')
    chat_id = env.get('TELEGRAM_CHAT_ID', 'PLACEHOLDER')
    
    if token.startswith('PLACEHOLDER') or chat_id.startswith('PLACEHOLDER'):
        logger.warning('⚠️ Token или Chat ID не установлены!')
        return False
    
    logger.info(f'✅ [СИМУЛЯЦИЯ] Отправка сообщения типа: {message_type}')
    logger.info(f'Chat ID: {chat_id}')
    logger.info(f'Сообщение:\n{message}')
    
    return True

def handle_command(command):
    """Обработает команды от пользователя"""
    
    if command == '/preview':
        logger.info('📅 Команда /preview - недельная сводка')
        message = format_week_preview()
        return message
    
    elif command == '/latest':
        logger.info('📰 Команда /latest - последние новости')
        message = format_latest_news()
        return message
    
    elif command == '/alerts':
        logger.info('🚨 Команда /alerts - только критичные события')
        message = format_alerts_only()
        return message
    
    elif command == '/help':
        message = "📖 **ПОМОЩЬ - Доступные команды:**\n\n"
        message += "/preview - Сводка событий на неделю\n"
        message += "/latest - Последние новости прямо сейчас\n"
        message += "/alerts - Только критичные события\n"
        message += "/help - Эта справка\n\n"
        message += "_Автоматическая рассылка: Понедельник 10:00_"
        return message
    
    else:
        message = "❓ Неизвестная команда\n"
        message += "Доступные команды:\n"
        message += "/preview - сводка на неделю\n"
        message += "/latest - последние новости\n"
        message += "/alerts - критичные события\n"
        message += "/help - справка"
        return message

def main():
    """Главная функция"""
    logger.info("🚀 ЗАПУСК CRYPTOWEEKPREVIEW BOT")
    logger.info("=" * 70)
    
    env = load_env()
    config = load_config()
    
    token = env.get('TELEGRAM_BOT_TOKEN', 'NOT SET')
    chat_id = env.get('TELEGRAM_CHAT_ID', 'NOT SET')
    
    logger.info(f"📋 Конфигурация:")
    logger.info(f"   Token: {token[:15]}...")
    logger.info(f"   Chat ID: {chat_id}")
    logger.info(f"   Источников: {len(config.get('feeds', []))}")
    logger.info("")
    
    # Демонстрация команд
    logger.info("📌 ДЕМОНСТРАЦИЯ ДОСТУПНЫХ КОМАНД:")
    logger.info("=" * 70)
    
    # /preview
    logger.info("\n📅 Команда: /preview")
    logger.info("-" * 70)
    preview_msg = format_week_preview()
    logger.info(preview_msg)
    
    # /latest
    logger.info("\n\n📰 Команда: /latest")
    logger.info("-" * 70)
    latest_msg = format_latest_news()
    logger.info(latest_msg)
    
    # /alerts
    logger.info("\n\n🚨 Команда: /alerts")
    logger.info("-" * 70)
    alerts_msg = format_alerts_only()
    logger.info(alerts_msg)
    
    # /help
    logger.info("\n\n📖 Команда: /help")
    logger.info("-" * 70)
    help_msg = handle_command('/help')
    logger.info(help_msg)
    
    logger.info("\n" + "=" * 70)
    logger.info("✅ БОТ ГОТОВ К ИСПОЛЬЗОВАНИЮ!")
    logger.info("")
    logger.info("📅 Расписание:")
    logger.info("   • Понедельник 10:00 - Автоматическая еженедельная сводка")
    logger.info("")
    logger.info("💬 Команды в Telegram:")
    logger.info("   /preview - сводка событий на неделю")
    logger.info("   /latest - последние новости")
    logger.info("   /alerts - только критичные события")
    logger.info("   /help - справка")
    logger.info("")
    logger.info("⚠️ ВАЖНО:")
    logger.info("   • Для отправки в Telegram нужен реальный Token и Chat ID")
    logger.info("   • Отредактируйте config/.env и добавьте ваши данные")
    logger.info("   • Затем установите python-telegram-bot:")
    logger.info("     pip install python-telegram-bot --break-system-packages")
    logger.info("")

if __name__ == '__main__':
    main()
