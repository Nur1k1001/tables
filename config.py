# -*- coding: utf-8 -*-
"""
config.py — НАСТРОЙКИ.
Если у тебя другой пароль/порт PostgreSQL или нужен другой порт сайта — меняй только здесь.
"""

# Подключение к PostgreSQL (pgAdmin 4)
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "construction_db",
    "user": "postgres",
    "password": "2010",
}

# Сколько дней человек остаётся «вошедшим» на сайте
SESSION_DAYS = 7

# Где открывается сайт: http://127.0.0.1:8000
HOST = "127.0.0.1"
PORT = 8000
