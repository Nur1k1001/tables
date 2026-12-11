# -*- coding: utf-8 -*-
"""
auth.py — ВХОД И ПАРОЛИ.
Пароль никогда не хранится как есть: соль + PBKDF2-хэш.
Сессия хранится в таблице sessions, а в браузере лежит только случайный токен (cookie).
"""
import hashlib
import hmac
import secrets

from fastapi.responses import RedirectResponse

from config import SESSION_DAYS
from database import db_all, db_one


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return salt + "$" + digest


def check_password(password, stored):
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    new_digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return hmac.compare_digest(new_digest, digest)


def hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def start_session(user_id):
    """Создаёт сессию в таблице sessions и кладёт токен в cookie браузера."""
    token = secrets.token_urlsafe(32)
    db_all("DELETE FROM sessions WHERE expires_at < CURRENT_TIMESTAMP")
    db_all(
        "INSERT INTO sessions (user_id, token_hash, expires_at) "
        "VALUES (%s, %s, CURRENT_TIMESTAMP + (%s * INTERVAL '1 day'))",
        (user_id, hash_token(token), SESSION_DAYS),
    )
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("session", token, max_age=SESSION_DAYS * 86400, httponly=True, samesite="lax")
    return response


def end_session(request):
    """Выход: удаляет сессию из базы и cookie из браузера."""
    token = request.cookies.get("session")
    if token:
        db_all("DELETE FROM sessions WHERE token_hash = %s", (hash_token(token),))
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("session")
    return response


def current_user(request):
    """Кто сейчас вошёл? Возвращает {'id':..., 'email':...} или None."""
    token = request.cookies.get("session")
    if not token:
        return None
    return db_one(
        "SELECT u.id, u.email FROM sessions s JOIN users u ON u.id = s.user_id "
        "WHERE s.token_hash = %s AND s.expires_at > CURRENT_TIMESTAMP",
        (hash_token(token),),
    )


def redirect_login():
    return RedirectResponse("/login", status_code=303)
