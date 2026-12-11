# -*- coding: utf-8 -*-
"""
schema.py — ТАБЛИЦЫ (твой SQL из pgAdmin 4).
IF NOT EXISTS — если таблица уже есть, ничего не ломается.

Исправлено: в sessions было DEFAULT NEW() — такой функции в PostgreSQL нет,
из-за этого SQL падал с ошибкой. Теперь DEFAULT CURRENT_TIMESTAMP.
"""

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS company (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    financer TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES company(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    address TEXT,
    description TEXT,
    start_date DATE,
    end_date DATE,
    status TEXT NOT NULL DEFAULT 'Планируется'
);

CREATE TABLE IF NOT EXISTS teams (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Активна'
);

CREATE TABLE IF NOT EXISTS workers (
    id SERIAL PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL,
    phone TEXT,
    status TEXT NOT NULL DEFAULT 'Работает'
);

CREATE TABLE IF NOT EXISTS attendance (
    id SERIAL PRIMARY KEY,
    worker_id INTEGER NOT NULL REFERENCES workers(id) ON DELETE CASCADE,
    work_date DATE NOT NULL,
    arrival TIME,
    departure TIME,
    status TEXT NOT NULL,
    note TEXT
);

CREATE TABLE IF NOT EXISTS purchases (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
    item_name TEXT NOT NULL,
    quantity NUMERIC(12,2) NOT NULL DEFAULT 1,
    unit TEXT DEFAULT 'шт.',
    unit_price NUMERIC(12,2) NOT NULL DEFAULT 0,
    supplier TEXT,
    purchase_date DATE NOT NULL DEFAULT CURRENT_DATE,
    receipt_number TEXT,
    receipt_note TEXT
);

CREATE TABLE IF NOT EXISTS rentals (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
    equipment_name TEXT NOT NULL,
    lessor TEXT,
    rent_from DATE,
    rent_to DATE,
    price NUMERIC(12,2) NOT NULL DEFAULT 0,
    receipt_number TEXT,
    receipt_note TEXT
);

CREATE TABLE IF NOT EXISTS funding (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES company(id) ON DELETE SET NULL,
    source_name TEXT NOT NULL,
    amount NUMERIC(14,2) NOT NULL DEFAULT 0,
    funding_date DATE NOT NULL DEFAULT CURRENT_DATE,
    purpose TEXT
);
"""
