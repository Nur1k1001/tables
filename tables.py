from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from database import db_all, db_one

STATUS_PROJECT = ["Планируется", "В работе", "Приостановлен", "Завершён"]
STATUS_TEAM = ["Активна", "На перерыве", "Расформирована"]
STATUS_WORKER = ["На работе", "В отпуске", "В больничном", "Уволен"]
STATUS_ATTENDANCE = ["Присутствует", "Отсутствует", "Опоздал", "Больничный", "Отпуск"]
ROLES = ["Прораб", "Каменщик", "Плотник", "Бетонщик", "Арматурщик", "Электрик", "Сантехник", "Сварщик", "Штукатур", "Маляр", "Кровельщик", "Крановщик", "Разнорабочий"]
UNITS = ["шт.", "м", "м²", "м³", "т", "кг", "л", "мешок", "упаковка"]


def F(name, label, kind= "text", required=False, default=None, ref=None, options=None):
    return {"name": name, "label": label, "kind": kind, "required": required, "default": default, "ref": ref, "options": options}



TABLES = {
    "company": {
        "title": "Компании",
        "hint": "Названия компании кто их финансирует",
        "fields": [
            F("name", "Название компании", required=True),
            F("financer", "Финансист"),
            F("description", "Описание", "textarea"),
        ],
    },
    "projects": {
        "title": "Проекты",
        "hint": "Адрес, сроки и статус каждого строительного объекта.",
        "fields": [ 
            F("company_id", "Компания", "ref", ref=("company", "name")),
            F("name", "Название объекта", required=True),
            F("address", "Адрес"),
            F("description", "Описание", "textarea"),
            F("start_date", "Дата начала", "date"),
            F("end_date", "Дата окончания", "date"),
            F("status", "Статус", "select", True, options=STATUS_PROJECT),
        ],
        "date_pairs": [("start_date", "end_date")],
    },
    "teams": {
        "title": "Бригады",
        "hint": "Состав бригад и их статус.",
        "fields": [
            F("project_id", "Проект", "ref", ref=("projects", "name")),
            F("name", "Название бригады", required=True),
            F("description", "Описание", "textarea"),
            F("status", "Статус", "select", True, options=STATUS_TEAM),
        ],
    },
    "workers": {
        "title": "Рабочие",
        "hint": "Список рабочих с их ролями и статусами.",
        "fields": [
            F("team_id", "Бригада", "ref", ref=("teams", "name")),
            F("full_name", "ФИО", required=True),
            F("role", "Роль", "select", True, options=ROLES),
            F("phone", "Телефон"),
            F("status", "Статус", "select", True, options=STATUS_WORKER),
        ],
    },
    "attendance": {
        "title": "Посещаемость",
        "hint": "Отслеживание посещаемости рабочих на строительных объектах.",
        "fields": [
            F("worker_id", "Рабочий", "ref", ref=("workers", "full_name")),
            F("work_date", "Дата", "date", required=True),
            F("arrival", "Приход", "time"),
            F("departure", "Уход", "time"),
            F("status", "Статус", "select", True, options=STATUS_ATTENDANCE),
            F("notes", "Заметка"),
        ],
        "order": "t.work_date DESC, t.id DESC",
    },
    "purchases": {
        "title": "Закупки",
        "hint": "Список закупок с указанием проекта, даты, стоимости и единиц измерения.",
        "fields": [
            F("project_id", "Проект", "ref", ref=("projects", "name")),
            F("purchase_date", "Дата закупки", "date", required=True),
            F("item_name", "Наименование товара/услуги", required=True),
            F("quantity", "Количество"),
            F("unit", "Единица измерения", "select", True, options=UNITS),
            F("unit_price", "Цена за единицу"),
            F("supplier", "Поставщик"),
            F("receipt_number", "Номер накладной"),
            F("receipt_note", "Примечание к накладной"),
        ],
        "extra": [{"key": "total", "label": "Сумма", "sql": "t.quantity * t.unit_price", "kind": "number"}],
        "sum": ("total", "Итого по покупкам"),
        "receipt":  {"prefix": "ПОК", "total": "total", "title": "Чек покупки"},
    },
    "rentals":{
        "title": "Аренда",
        "hint": "Аренда техники и оборудования и сколько она стоит. На каждую аренду сохраняется чек.",
        "fields": [
            F("project_id", "Объект", "ref", ref=("projects", "name")),
            F("equipment_name", "Техника / оборудование", required=True),
            F("lessor", "Арендодатель"),
            F("rent_from", "Аренда с", "date"),
            F("rent_to", "Аренда по", "date"),
            F("price", "Стоимость аренды", "number", True, default="0"),
            F("receipt_number", "Номер чека (если пусто — создастся сам)"),
            F("receipt_note", "Примечание к чеку", "textarea"),
        ],
        "extra": [{
            "key": "days", "label": "Дней",
            "sql": "CASE WHEN t.rent_from IS NOT NULL AND t.rent_to IS NOT NULL "
                   "THEN t.rent_to - t.rent_from + 1 END",
            "kind": "int",
        }],
        "date_pairs": [("rent_from", "rent_to")],
        "sum": ("price", "Итого по аренде"),
        "receipt": {"prefix": "АР", "total": "price", "title": "Чек аренды"},
    },
    "funding": {
        "title": "Финансирование",
        "hint": "Деньги, которые получила компания: кто дал и на что.",
        "fields": [
            F("company_id", "Компания", "ref", ref=("company", "name")),
            F("source_name", "Кто финансирует (источник)", required=True),
            F("amount", "Сумма", "number", True, default="0"),
            F("funding_date", "Дата", "date", True, default="today"),
            F("purpose", "На что (цель)"),
        ],
        "sum": ("amount", "Итого финансирования"),
    },
}


# сообщения после действий (?msg = added в адресе)
MESSAGES = {
    "added": "Запись добавлена ✔",
    "updated": "Изменения сохранены ✔",
    "deleted": "Запись удалена ✔",
}




# РАБОТА С ДАННЫМИ: читать, проверять, добавлять, менять, удалять



def _check(key):
    if key not in TABLES:
        raise ValueError(f"Unknown table: {key}")
    return TABLES[key]



# ---- ЧТЕНИЯ ------
def select_sql(key, where=""):
    """Собирает SELECT: сама таблица + названия из связанных таблиц + вычисляемые колонки."""
    cfg = _check(key)
    cols = ["t.*"]
    joins = []
    for i, f in enumerate(cfg["fields"]):
        if f["kind"] == "ref":
            tbl, col = f["ref"]
            joins.append("LEFT JOIN %s r%d ON r%d.id = t.%s" % (tbl, i, i, f["name"]))
            cols.append("r%d.%s AS %s__label" % (i, col, f["name"]))
    for e in cfg.get("extra", []):
        cols.append("%s AS %s" % (e["sql"], e["key"]))
    sql = "SELECT %s FROM %s t %s" % (", ".join(cols), key, " ".join(joins))
    if where:
        sql += " WHERE " + where
    return sql + " ORDER BY " + cfg.get("order", "t.id DESC")


def fetch_rows(key):
    """Все записи раздела (для списка)."""
    return db_all(select_sql(key))


def fetch_full(key, rid):
    """Одна запись с названиями связей и суммами (для чека)."""
    return db_one(select_sql(key, "t.id = %s"), (rid,))


def fetch_raw(key, rid):
    """Одна запись как в таблице (для формы редактирования)."""
    _check(key)
    return db_one("SELECT * FROM %s WHERE id = %%s" % key, (rid,))


def ref_options(f):
    """Варианты для выпадающего списка (например, список компаний)."""
    tbl, col = f["ref"]
    return db_all("SELECT id, %s AS label FROM %s ORDER BY label" % (col, tbl))




# ------ ПРОВЕРКА ВВЕДЁННЫХ ДАННЫХ ----------
def raw_from_form(key, form):
    """Берёт из формы только нужные поля и убирает лишние пробелы."""
    return {f["name"]: str(form.get(f["name"]) or "").strip() for f in _check(key)["fields"]}


def parse_values(key, raw):
    """Проверяет данные из формы. Возвращает (данные, None) или (None, текст ошибки)."""
    cfg = _check(key)
    data = {}
    for f in cfg["fields"]:
        name, kind, label = f["name"], f["kind"], f["label"]
        s = raw.get(name, "")
        if s == "":
            if f["required"]:
                return None, "Заполните поле «%s»." % label.split(" (")[0]
            data[name] = None
            continue
        try:
            if kind == "number":
                n = Decimal(s.replace(",", ".").replace(" ", ""))
                if n < 0 or n >= Decimal(10) ** 10:
                    raise ValueError("number out of range")
                data[name] = n
            elif kind == "date":
                data[name] = date.fromisoformat(s)
            elif kind == "time":
                try:
                    data[name] = datetime.strptime(s, "%H:%M").time()
                except ValueError:
                    data[name] = datetime.strptime(s, "%H:%M:%S").time()
            elif kind == "ref":
                data[name] = int(s)
            else:
                data[name] = s[:2000]
        except (ValueError, InvalidOperation, ArithmeticError):
            return None, "Неверное значение в поле «%s»." % label.split(" (")[0]
    for first, second in cfg.get("date_pairs", []):
        if data.get(first) and data.get(second) and data[second] < data[first]:
            return None, "Конечная дата не может быть раньше начальной."
    return data, None


# ---------- запись ----------
def insert_row(key, data):
    cfg = _check(key)
    cols = [f["name"] for f in cfg["fields"]]
    sql = "INSERT INTO %s (%s) VALUES (%s) RETURNING id" % (key, ", ".join(cols), ", ".join(["%s"] * len(cols)))
    row = db_one(sql, [data[c] for c in cols])
    receipt = cfg.get("receipt")
    if receipt and not data.get("receipt_number"):
        number = "%s-%05d" % (receipt["prefix"], row["id"])  # номер чека создаётся автоматически
        db_all("UPDATE %s SET receipt_number = %%s WHERE id = %%s" % key, (number, row["id"]))


def update_row(key, rid, data):
    cols = [f["name"] for f in _check(key)["fields"]]
    sets = ", ".join("%s = %%s" % c for c in cols)
    db_all("UPDATE %s SET %s WHERE id = %%s" % (key, sets), [data[c] for c in cols] + [rid])


def delete_row(key, rid):
    _check(key)
    db_all("DELETE FROM %s WHERE id = %%s" % key, (rid,))


# ---------- данные для главной страницы ----------
def dashboard_totals():
    return db_one(
        "SELECT "
        "(SELECT COALESCE(SUM(amount), 0) FROM funding) AS funding, "
        "(SELECT COALESCE(SUM(quantity * unit_price), 0) FROM purchases) AS purchases, "
        "(SELECT COALESCE(SUM(price), 0) FROM rentals) AS rentals, "
        "(SELECT COUNT(*) FROM projects) AS projects, "
        "(SELECT COUNT(*) FROM teams) AS teams, "
        "(SELECT COUNT(*) FROM workers) AS workers"
    )


def dashboard_projects():
    return db_all(
        "SELECT p.id, p.name, p.status, "
        "COALESCE((SELECT SUM(quantity * unit_price) FROM purchases WHERE project_id = p.id), 0) AS purchases_sum, "
        "COALESCE((SELECT SUM(price) FROM rentals WHERE project_id = p.id), 0) AS rentals_sum "
        "FROM projects p ORDER BY p.id DESC"
    )

