# -*- coding: utf-8 -*-
"""
main.py — ГЛАВНЫЙ ФАЙЛ. Запускай его:   python main.py
Как устроен проект (все файлы лежат в одной папке):
  main.py          — запуск сайта (этот файл)
  config.py        — настройки: пароль/порт базы, порт сайта
  schema.py        — SQL-таблицы
  database.py      — связь с PostgreSQL (pgAdmin 4)
  auth.py          — пароли, вход, сессии
  tables.py        — описание разделов (поля, статусы, чеки)
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from config import HOST, PORT
from database import init_db


@asynccontextmanager
async def lifespan(app):
    try:
        init_db()  # при запуске: подключиться к базе и создать таблицы
    except Exception as e:
        print("НЕ УДАЛОСЬ ПОДКЛЮЧИТЬСЯ К БАЗЕ ДАННЫХ:", e)
        print("Проверьте: запущен ли PostgreSQL, создана ли база construction_db, "
              "верны ли пароль и порт в config.py.")
        raise
    yield


app = FastAPI(title="Строительство объектов", lifespan=lifespan)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT)
