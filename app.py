from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "kod_i_dizayn_key"

DB_NAME = "site.db"

# цвета аватарок: каждому нику по сумме кодов букв достается один цвет
AVATAR_COLORS = ["#2D6CDF", "#2E9E5B", "#C2571B", "#7A3FA8", "#B02E4C", "#0F8C8C"]


def avatar_color(username):
    # выбираем цвет аватарки по нику (один и тот же ник - всегда один цвет)
    n = sum(ord(c) for c in username)
    return AVATAR_COLORS[n % len(AVATAR_COLORS)]


# создаем таблицы, если их еще нет (IF NOT EXISTS, чтобы не падало при повторном запуске)
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            project_type TEXT,
            comment TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS review_votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            vote INTEGER NOT NULL,
            UNIQUE (review_id, user_id)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (review_id, user_id)
        )
    """)
    conn.commit()
    conn.close()
    seed_demo_data()
    seed_extra_reviews()


# если аккаунтов еще нет - добавляем демо-данные, чтобы страница отзывов не была пустой
# официальный аккаунт студии: ник KodIDizayn, email info@kodidizayn.ru, пароль admin123
def seed_demo_data():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] > 0:
        conn.close()
        return

    users = [
        ("KodIDizayn", "info@kodidizayn.ru", generate_password_hash("admin123"), 1),
        ("Анна_К", "anna@mail.ru", generate_password_hash("parol123"), 0),
        ("Дмитрий", "dmitry@mail.ru", generate_password_hash("parol123"), 0),
        ("Марина_С", "marina@mail.ru", generate_password_hash("parol123"), 0),
    ]
    for u in users:
        cur.execute(
            "INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)", u)

    reviews = [
        (2, 5, "Сделали лендинг для кофейни за неделю, всё чётко. Отдельное спасибо за адаптив под телефоны."),
        (3, 4, "Магазин запустили в срок, помогли с настройкой оплаты. Единственное - хотелось бы побольше примеров в портфолио."),
        (4, 5, "Записей через сайт стало больше, форма простая и удобная. Поддержка отвечает быстро."),
    ]
    for r in reviews:
        cur.execute("INSERT INTO reviews (user_id, rating, text) VALUES (?, ?, ?)", r)

    replies = [
        (1, 1, "Анна, спасибо за отзыв! Рады сотрудничеству, если понадобятся обновления - пишите."),
        (2, 1, "Дмитрий, спасибо! Мы как раз готовим новые кейсы - скоро добавим их в портфолио."),
    ]
    for rep in replies:
        cur.execute("INSERT INTO replies (review_id, user_id, text) VALUES (?, ?, ?)", rep)

    # демо-голоса: (id отзыва, id пользователя, 1 - лайк, -1 - дизлайк)
    votes = [
        (1, 3, 1), (1, 4, 1),
        (2, 2, 1), (2, 4, -1),
        (3, 2, 1), (3, 3, 1),
    ]
    for v in votes:
        cur.execute("INSERT INTO review_votes (review_id, user_id, vote) VALUES (?, ?, ?)", v)

    conn.commit()
    conn.close()


# дополнительные демо-отзывы: добавляются по одному, если такого текста еще нет,
# чтобы на главной странице и на странице отзывов было побольше блоков
EXTRA_REVIEWS = [
    ("Ольга_П", "olga@mail.ru", 5,
     "Сайт для салона красоты сделали за две недели. Понравилось, что показывали промежуточные версии и быстро вносили правки."),
    ("Сергей_В", "sergey@mail.ru", 4,
     "Сделали корпоративный сайт с каталогом. Всё работает, но хотелось бы больше настроек в админке."),
    ("Наталья_Ф", "natalia@mail.ru", 5,
     "Помогли перенести старый сайт на новый и настроить онлайн-запись. Клиенты стали записываться чаще."),
]


def seed_extra_reviews():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    for username, email, rating, text in EXTRA_REVIEWS:
        # находим демо-пользователя по нику или создаем нового
        cur.execute("SELECT id FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        if row is None:
            cur.execute(
                "INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, 0)",
                (username, email, generate_password_hash("parol123"))
            )
            user_id = cur.lastrowid
        else:
            user_id = row[0]
        # отзыв добавляем, только если такого текста еще нет (защита от дублей при перезапуске)
        cur.execute("SELECT COUNT(*) FROM reviews WHERE text = ?", (text,))
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO reviews (user_id, rating, text) VALUES (?, ?, ?)",
                        (user_id, rating, text))
    conn.commit()
    conn.close()


# получаем одного пользователя по id (для шапки сайта и проверок входа)
def get_user_by_id(user_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


# текущий пользователь доступен во всех шаблонах как current_user
@app.context_processor
def inject_user():
    user = None
    if "user_id" in session:
        user = get_user_by_id(session["user_id"])
    return {"current_user": user, "avatar_color": avatar_color}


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
    # последние 4 отзыва для главной страницы: аватарка, ник, галочка, звезды и дата.
    # данные те же, что на странице отзывов, но без лайков и ответов, чтобы карточки были компактные
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    rows = cur.execute("""
        SELECT reviews.rating, reviews.text, reviews.created_at,
               users.username, users.is_admin
        FROM reviews
        JOIN users ON reviews.user_id = users.id
        ORDER BY reviews.created_at DESC, reviews.id DESC
        LIMIT 4
    """).fetchall()
    conn.close()

    home_reviews = []
    for row in rows:
        r = dict(row)
        # цвет аватарки по нику автора
        r["color"] = avatar_color(r["username"])
        home_reviews.append(r)

    return render_template("index.html", home_reviews=home_reviews)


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
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    user = current_user()

    # голосовать и жаловаться можно только после регистрации,
    # поэтому «мой голос» и «моя жалоба» есть только у вошедших
    voter_id = user["id"] if user else None

    # фильтр отзывов: новые (по умолчанию), полезные, худшие
    filter_name = request.args.get("filter", "new")
    if filter_name not in ("new", "useful", "worst"):
        filter_name = "new"

    rows = cur.execute("""
        SELECT reviews.id, reviews.user_id, reviews.rating, reviews.text, reviews.created_at,
               users.username, users.is_admin
        FROM reviews
        JOIN users ON reviews.user_id = users.id
        ORDER BY reviews.created_at DESC, reviews.id DESC
    """).fetchall()

    reviews_list = []
    for row in rows:
        r = dict(row)
        # цвет аватарки по нику автора
        r["color"] = avatar_color(r["username"])

        # считаем лайки и дизлайки отзыва
        cur.execute("SELECT COUNT(*) FROM review_votes WHERE review_id = ? AND vote = 1", (r["id"],))
        r["likes"] = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM review_votes WHERE review_id = ? AND vote = -1", (r["id"],))
        r["dislikes"] = cur.fetchone()[0]

        # мой голос по этому отзыву (чтобы подсветить кнопку)
        r["my_vote"] = 0
        if voter_id:
            cur.execute("SELECT vote FROM review_votes WHERE review_id = ? AND user_id = ?",
                        (r["id"], voter_id))
            v = cur.fetchone()
            if v:
                r["my_vote"] = v[0]

        # жалобы на отзыв: количество видит только администратор,
        # а my_complaint прячет кнопку «Пожаловаться», если жалоба уже отправлена
        cur.execute("SELECT COUNT(*) FROM complaints WHERE review_id = ?", (r["id"],))
        r["complaints"] = cur.fetchone()[0]
        r["my_complaint"] = False
        if voter_id:
            cur.execute("SELECT 1 FROM complaints WHERE review_id = ? AND user_id = ?",
                        (r["id"], voter_id))
            r["my_complaint"] = cur.fetchone() is not None

        # ответы на отзыв (вместе с данными авторов)
        reply_rows = cur.execute("""
            SELECT replies.id, replies.user_id, replies.text, replies.created_at,
                   users.username, users.is_admin
            FROM replies
            JOIN users ON replies.user_id = users.id
            WHERE replies.review_id = ?
            ORDER BY replies.created_at, replies.id
        """, (r["id"],)).fetchall()
        replies_list = []
        for rep in reply_rows:
            d = dict(rep)
            d["color"] = avatar_color(d["username"])
            replies_list.append(d)
        r["replies"] = replies_list

        reviews_list.append(r)

    # средняя оценка по всем отзывам
    cur.execute("SELECT AVG(rating), COUNT(*) FROM reviews")
    avg, total = cur.fetchone()
    conn.close()

    # сортировка отзывов по выбранному фильтру.
    # лайки и дизлайки уже посчитаны выше, поэтому сортируем прямо в Python
    if filter_name == "useful":
        # полезные - у кого больше всего лайков, при равенстве смотрим разницу с дизлайками
        reviews_list.sort(key=lambda r: (r["likes"] - r["dislikes"], r["likes"]),
                          reverse=True)
    elif filter_name == "worst":
        # худшие - у кого больше всего дизлайков, при равенстве ниже оценка
        reviews_list.sort(key=lambda r: (r["dislikes"] - r["likes"], -r["rating"]),
                          reverse=True)

    return render_template("reviews.html",
                           reviews=reviews_list,
                           avg_rating=round(avg, 1) if avg is not None else None,
                           reviews_count=total,
                           active_filter=filter_name)


def current_user():
    if "user_id" not in session:
        return None
    return get_user_by_id(session["user_id"])


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        # проверки формы (сообщения об ошибках показываются через flash)
        if len(username) < 3:
            flash("Ник должен быть не короче 3 символов.", "error")
            return redirect(url_for("register"))
        if "@" not in email or "." not in email:
            flash("Введите корректный email.", "error")
            return redirect(url_for("register"))
        if len(password) < 6:
            flash("Пароль должен быть не короче 6 символов.", "error")
            return redirect(url_for("register"))
        if password != password2:
            flash("Пароли не совпадают.", "error")
            return redirect(url_for("register"))
        password_hash = generate_password_hash(password)
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, 0)",
                (username, email, password_hash)
            )
        except sqlite3.IntegrityError:
            conn.close()
            flash("Такой ник или email уже занят.", "error")
            return redirect(url_for("register"))
        conn.commit()
        new_user_id = cur.lastrowid
        conn.close()

        # после регистрации сразу входим в аккаунт
        session["user_id"] = new_user_id
        flash("Регистрация выполнена. Вы вошли в аккаунт.")
        return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_name = request.form.get("login", "").strip().lower()
        password = request.form.get("password", "")

        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        # войти можно и по нику, и по email.
        # lower() в SQLite не работает с русскими буквами, поэтому
        # сравниваем в нижнем регистре на стороне Python
        cur.execute("SELECT * FROM users")
        row = None
        for u in cur.fetchall():
            if u["email"].lower() == login_name or u["username"].lower() == login_name:
                row = u
                break
        conn.close()

        if row and check_password_hash(row["password"], password):
            session["user_id"] = row["id"]
            flash("Вы вошли как " + row["username"] + ".")
            return redirect(url_for("index"))
        flash("Неверный логин или пароль.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Вы вышли из аккаунта.")
    return redirect(url_for("index"))


@app.route("/reset", methods=["GET", "POST"])
def reset():
    # шаг 1: находим аккаунт по email и "отправляем" письмо с кодом
    if request.method == "POST" and request.form.get("step") == "find":
        email = request.form.get("email", "").strip().lower()
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM users")
        user = None
        for u in cur.fetchall():
            if u["email"].lower() == email:
                user = u
                break
        conn.close()

        if user is None:
            flash("Аккаунт с таким email не найден.", "error")
            return redirect(url_for("reset"))

        # в настоящем сайте на email ушло бы письмо, в учебном проекте
        # просто показываем код прямо на странице
        code = str(random.randint(100000, 999999))
        session["reset_email"] = user["email"]
        session["reset_code"] = code
        return render_template("reset.html", found=True, email=user["email"],
                               username=user["username"], code=code)

    # шаг 2: проверяем код и сохраняем новый пароль
    if request.method == "POST" and request.form.get("step") == "save":
        email = session.get("reset_email")
        code_saved = session.get("reset_code")
        if not email or not code_saved:
            flash("Сначала запросите код восстановления.", "error")
            return redirect(url_for("reset"))

        code = request.form.get("code", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()

        if user is None:
            conn.close()
            flash("Аккаунт с таким email не найден.", "error")
            return redirect(url_for("reset"))
        if code != code_saved:
            conn.close()
            flash("Код неверный. Посмотрите код еще раз выше.", "error")
            return render_template("reset.html", found=True, email=email,
                                   username=user["username"], code=code_saved)
        if len(password) < 6:
            conn.close()
            flash("Пароль должен быть не короче 6 символов.", "error")
            return render_template("reset.html", found=True, email=email,
                                   username=user["username"], code=code_saved)
        if password != password2:
            conn.close()
            flash("Пароли не совпадают.", "error")
            return render_template("reset.html", found=True, email=email,
                                   username=user["username"], code=code_saved)

        cur.execute("UPDATE users SET password = ? WHERE id = ?",
                    (generate_password_hash(password), user["id"]))
        conn.commit()
        conn.close()
        session.pop("reset_email", None)
        session.pop("reset_code", None)
        flash("Пароль изменен. Войдите с новым паролем.")
        return redirect(url_for("login"))

    return render_template("reset.html")


@app.route("/review/add", methods=["POST"])
def review_add():
    # писать отзыв может только вошедший пользователь
    if "user_id" not in session:
        flash("Войдите, чтобы оставить отзыв.", "error")
        return redirect(url_for("login"))

    text = request.form.get("text", "").strip()
    try:
        rating = int(request.form.get("rating", ""))
    except ValueError:
        rating = 0

    if rating < 1 or rating > 5:
        flash("Поставьте оценку от 1 до 5 звёзд.", "error")
        return redirect(url_for("reviews"))
    if len(text) < 10:
        flash("Отзыв слишком короткий - напишите хотя бы 10 символов.", "error")
        return redirect(url_for("reviews"))

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO reviews (user_id, rating, text) VALUES (?, ?, ?)",
                (session["user_id"], rating, text))
    conn.commit()
    conn.close()
    flash("Спасибо! Ваш отзыв опубликован.")
    return redirect(url_for("reviews"))


@app.route("/review/<int:review_id>/vote", methods=["POST"])
def review_vote(review_id):
    # голосовать могут только зарегистрированные пользователи, которые вошли в аккаунт
    if "user_id" not in session:
        flash("Голосовать могут только зарегистрированные пользователи. Войдите в аккаунт.", "error")
        return redirect(url_for("login"))
    voter_id = session["user_id"]

    vote = request.form.get("vote", "")
    if vote not in ("1", "-1"):
        return redirect(url_for("reviews"))
    vote = int(vote)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT vote FROM review_votes WHERE review_id = ? AND user_id = ?",
                (review_id, voter_id))
    row = cur.fetchone()

    if row is None:
        # голоса еще нет - добавляем
        cur.execute("INSERT INTO review_votes (review_id, user_id, vote) VALUES (?, ?, ?)",
                    (review_id, voter_id, vote))
        my_vote = vote
    elif row[0] == vote:
        # повторный клик по той же кнопке снимает голос
        cur.execute("DELETE FROM review_votes WHERE review_id = ? AND user_id = ?",
                    (review_id, voter_id))
        my_vote = 0
    else:
        # был дизлайк, стал лайк (или наоборот)
        cur.execute("UPDATE review_votes SET vote = ? WHERE review_id = ? AND user_id = ?",
                    (vote, review_id, voter_id))
        my_vote = vote

    conn.commit()

    # новые счетчики лайков и дизлайков
    cur.execute("SELECT COUNT(*) FROM review_votes WHERE review_id = ? AND vote = 1", (review_id,))
    likes = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM review_votes WHERE review_id = ? AND vote = -1", (review_id,))
    dislikes = cur.fetchone()[0]
    conn.close()

    # голосование без перезагрузки страницы: script.js отправляет fetch и получает JSON
    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({"likes": likes, "dislikes": dislikes, "my_vote": my_vote})

    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/review/<int:review_id>/reply", methods=["POST"])
def review_reply(review_id):
    if "user_id" not in session:
        flash("Войдите, чтобы отвечать на отзывы.", "error")
        return redirect(url_for("login"))

    text = request.form.get("text", "").strip()
    if len(text) < 2:
        flash("Ответ слишком короткий.", "error")
        return redirect(url_for("reviews"))

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO replies (review_id, user_id, text) VALUES (?, ?, ?)",
                (review_id, session["user_id"], text))
    conn.commit()
    conn.close()
    flash("Ответ добавлен.")
    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/review/<int:review_id>/edit", methods=["POST"])
def review_edit(review_id):
    # редактировать отзыв может только его автор
    if "user_id" not in session:
        flash("Войдите, чтобы редактировать свои отзывы.", "error")
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM reviews WHERE id = ?", (review_id,))
    row = cur.fetchone()

    if row is None:
        conn.close()
        flash("Отзыв не найден.", "error")
        return redirect(url_for("reviews"))
    if row["user_id"] != session["user_id"]:
        conn.close()
        flash("Редактировать можно только свои отзывы.", "error")
        return redirect(url_for("reviews"))

    # форма редактирования открывается прямо на странице отзывов,
    # отдельной страницы больше нет, поэтому метод только POST
    text = request.form.get("text", "").strip()
    try:
        rating = int(request.form.get("rating", ""))
    except ValueError:
        rating = 0

    if rating < 1 or rating > 5:
        conn.close()
        flash("Поставьте оценку от 1 до 5 звёзд.", "error")
        return redirect(url_for("reviews") + "#review-" + str(review_id))
    if len(text) < 10:
        conn.close()
        flash("Отзыв слишком короткий - напишите хотя бы 10 символов.", "error")
        return redirect(url_for("reviews") + "#review-" + str(review_id))

    cur.execute("UPDATE reviews SET rating = ?, text = ? WHERE id = ?",
                (rating, text, review_id))
    conn.commit()
    conn.close()
    flash("Отзыв обновлен.")
    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/review/<int:review_id>/delete", methods=["POST"])
def review_delete(review_id):
    # удалить отзыв может его автор или администратор студии
    if "user_id" not in session:
        flash("Войдите, чтобы удалять отзывы.", "error")
        return redirect(url_for("login"))

    user = current_user()
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM reviews WHERE id = ?", (review_id,))
    row = cur.fetchone()

    if row is None:
        conn.close()
        flash("Отзыв не найден.", "error")
        return redirect(url_for("reviews"))
    if row["user_id"] != session["user_id"] and not user["is_admin"]:
        conn.close()
        flash("Удалить можно только свой отзыв.", "error")
        return redirect(url_for("reviews"))

    # удаляем отзыв и все связанные данные: голоса, ответы, жалобы
    cur.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    cur.execute("DELETE FROM review_votes WHERE review_id = ?", (review_id,))
    cur.execute("DELETE FROM replies WHERE review_id = ?", (review_id,))
    cur.execute("DELETE FROM complaints WHERE review_id = ?", (review_id,))
    conn.commit()
    conn.close()
    flash("Отзыв удален.")
    return redirect(url_for("reviews"))


@app.route("/review/<int:review_id>/complain", methods=["POST"])
def review_complain(review_id):
    # пожаловаться могут только зарегистрированные пользователи, одна жалоба с аккаунта
    if "user_id" not in session:
        flash("Жаловаться могут только зарегистрированные пользователи. Войдите в аккаунт.", "error")
        return redirect(url_for("login"))
    voter_id = session["user_id"]

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM complaints WHERE review_id = ? AND user_id = ?",
                (review_id, voter_id))
    if cur.fetchone() is not None:
        conn.close()
        flash("Вы уже отправляли жалобу на этот отзыв.")
        return redirect(url_for("reviews") + "#review-" + str(review_id))

    cur.execute("INSERT INTO complaints (review_id, user_id) VALUES (?, ?)",
                (review_id, voter_id))
    conn.commit()
    conn.close()
    flash("Ваша жалоба отправлена администрации сайта на проверку.")
    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/reply/<int:reply_id>/edit", methods=["POST"])
def reply_edit(reply_id):
    # редактировать ответ может только его автор
    if "user_id" not in session:
        flash("Войдите, чтобы редактировать свои ответы.", "error")
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM replies WHERE id = ?", (reply_id,))
    row = cur.fetchone()

    if row is None:
        conn.close()
        flash("Ответ не найден.", "error")
        return redirect(url_for("reviews"))
    if row["user_id"] != session["user_id"]:
        conn.close()
        flash("Редактировать можно только свои ответы.", "error")
        return redirect(url_for("reviews"))

    # ответ тоже редактируется прямо на странице отзывов, метод только POST
    text = request.form.get("text", "").strip()
    if len(text) < 2:
        conn.close()
        flash("Ответ слишком короткий.", "error")
        return redirect(url_for("reviews"))

    review_id = row["review_id"]
    cur.execute("UPDATE replies SET text = ? WHERE id = ?", (text, reply_id))
    conn.commit()
    conn.close()
    flash("Ответ обновлен.")
    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/reply/<int:reply_id>/delete", methods=["POST"])
def reply_delete(reply_id):
    # удалить ответ может его автор или администратор студии
    if "user_id" not in session:
        flash("Войдите, чтобы удалять ответы.", "error")
        return redirect(url_for("login"))

    user = current_user()
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM replies WHERE id = ?", (reply_id,))
    row = cur.fetchone()

    if row is None:
        conn.close()
        flash("Ответ не найден.", "error")
        return redirect(url_for("reviews"))
    if row["user_id"] != session["user_id"] and not user["is_admin"]:
        conn.close()
        flash("Удалить можно только свой ответ.", "error")
        return redirect(url_for("reviews"))

    review_id = row["review_id"]
    cur.execute("DELETE FROM replies WHERE id = ?", (reply_id,))
    conn.commit()
    conn.close()
    flash("Ответ удален.")
    return redirect(url_for("reviews") + "#review-" + str(review_id))


@app.route("/contacts", methods=["GET", "POST"])
def contacts():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Заполните все поля формы.", "error")
            return redirect(url_for("contacts"))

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

        if not name:
            flash("Введите имя.", "error")
            return redirect(url_for("order"))
        if not contact:
            flash("Введите телефон или email.", "error")
            return redirect(url_for("order"))
        if not agree:
            flash("Нужно согласие на обработку данных.", "error")
            return redirect(url_for("order"))

        save_order(name, contact, project_type, comment)
        flash("Заявка отправлена! Мы ответим в течение рабочего дня.")
        return redirect(url_for("order"))

    return render_template("order.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)