import os
import sqlite3
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, abort
)

app = Flask(__name__)

# В продакшене обязательно задайте через переменные окружения
app.secret_key = os.environ.get("SECRET_KEY", "dev-change-me")
DB_PATH = os.environ.get("DB_PATH", "moms.db")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "change-admin-token")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                city TEXT,
                child_age TEXT,
                about TEXT,
                consent INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    city = request.form.get("city", "").strip()
    child_age = request.form.get("child_age", "").strip()
    about = request.form.get("about", "").strip()
    consent = request.form.get("consent") == "1"

    if not full_name or not phone or not consent:
        flash("Заполните обязательные поля: ФИО, телефон и согласие.", "error")
        return redirect(url_for("index"))

    created_at = datetime.utcnow().isoformat(timespec="seconds") + "Z"

    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO applications
            (full_name, phone, email, city, child_age, about, consent, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            full_name, phone, email, city, child_age,
            about, 1 if consent else 0, created_at
        ))
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("success"))


@app.route("/success")
def success():
    return render_template("success.html")


@app.route("/admin")
def admin():
    token = request.args.get("token", "")
    if token != ADMIN_TOKEN:
        abort(403)

    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT * FROM applications ORDER BY id DESC
        """).fetchall()
    finally:
        conn.close()

    return render_template("admin.html", applications=rows)


if __name__ == "__main__":
    # Для локальной разработки.
    # В продакшене используйте gunicorn.
    app.run(debug=True)