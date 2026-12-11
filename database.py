# -*- coding: utf-8 -*-
"""
database.py — СВЯЗЬ С POSTGRESQL (pgAdmin 4 ↔ Python).
Все остальные файлы работают с базой только через функции отсюда.
"""
import psycopg2
from psycopg2.extras import RealDictCursor

from config import DB_CONFIG
from schema import SCHEMA


def get_conn():
    """Открывает новое соединение с базой construction_db."""
    return psycopg2.connect(**DB_CONFIG)


def db_all(sql, params=None):
    """Выполняет запрос, СОХРАНЯЕТ изменения в базе и возвращает список строк (словарей)."""
    conn = get_conn()
    try:
        with conn:  # если ошибки нет — commit (данные сохранились)
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, params)
                return cur.fetchall() if cur.description else []
    finally:
        conn.close()


def db_one(sql, params=None):
    """То же самое, но возвращает одну строку (или None)."""
    rows = db_all(sql, params)
    return rows[0] if rows else None


def init_db():
    """Создаёт таблицы и печатает их список (как в твоём коде проверки)."""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(SCHEMA)
                cur.execute(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name;"
                )
                tables = [row[0] for row in cur.fetchall()]
    finally:
        conn.close()
    print("Таблицы в базе:", tables)
