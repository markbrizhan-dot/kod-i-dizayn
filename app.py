# app.py
# Сайт студии "Код и Дизайн"
# Учебная практика, ПМ.08

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "kod_i_dizayn_secret_key"

DB_NAME = "site.db"


def init_db():
    # создаём базу, если её ещё нет
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                project_type TEXT,
                comment TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()


def save_order(name, contact, project_type, comment):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (name, contact, project_type, comment) VALUES (?, ?, ?, ?)",
        (name, contact, project_type, comment)
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/portfolio")
def portfolio():
    return render_template("portfolio.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/reviews")
def reviews():
    return render_template("reviews.html")


@app.route("/contacts", methods=["GET", "POST"])
def contacts():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Заполните все поля формы.")
            return redirect(url_for("contacts"))

        # тут можно было бы отправить письмо, но для учебного проекта
        # просто сохраняем в базу как заявку
        save_order(name, email, "Обратная связь", message)
        flash("Сообщение отправлено. Мы свяжемся с вами.")
        return redirect(url_for("contacts"))

    return render_template("contacts.html")


@app.route("/order", methods=["GET", "POST"])
def order():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        contact = request.form.get("contact", "").strip()
        project_type = request.form.get("project_type", "").strip()
        comment = request.form.get("comment", "").strip()
        agree = request.form.get("agree")

        # простая валидация
        if not name:
            flash("Введите имя.")
            return redirect(url_for("order"))
        if not contact:
            flash("Введите телефон или email.")
            return redirect(url_for("order"))
        if not agree:
            flash("Нужно согласие на обработку данных.")
            return redirect(url_for("order"))

        save_order(name, contact, project_type, comment)
        flash("Заявка отправлена! Мы ответим в течение рабочего дня.")
        return redirect(url_for("order"))

    return render_template("order.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)