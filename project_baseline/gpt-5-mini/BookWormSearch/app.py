from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_ROOT, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.txt")
BOOKS_FILE = os.path.join(DATA_DIR, "books.txt")
READINGLIST_PREFIX = os.path.join(DATA_DIR, "readinglist_")  # append username + .txt

app = Flask(__name__)
app.secret_key = "dev-secret-key-please-change"

# -------------------------
# Helper functions for data
# -------------------------
def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_users():
    ensure_data_dir()
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # username:password
            parts = line.split(":", 1)
            if len(parts) == 2:
                users[parts[0]] = parts[1]
    return users

def save_user(username, password):
    ensure_data_dir()
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}:{password}\n")

def load_books():
    ensure_data_dir()
    books = []
    if not os.path.exists(BOOKS_FILE):
        return books
    with open(BOOKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # id|title|author|summary|description
            parts = line.split("|", 4)
            if len(parts) >= 5:
                book = {
                    "id": parts[0],
                    "title": parts[1],
                    "author": parts[2],
                    "summary": parts[3],
                    "description": parts[4],
                }
                books.append(book)
    return books

def get_book_by_id(book_id):
    books = load_books()
    for b in books:
        if b["id"] == str(book_id):
            return b
    return None

def search_books(query):
    if not query:
        return load_books()
    query = query.lower()
    results = []
    for b in load_books():
        if (query in b["title"].lower() or
            query in b["author"].lower() or
            query in b["summary"].lower() or
            query in b["description"].lower()):
            results.append(b)
    return results

def reading_list_file(username):
    ensure_data_dir()
    safe = "".join(c for c in username if c.isalnum() or c in ("_", "-")).strip()
    return f"{READINGLIST_PREFIX}{safe}.txt"

def load_reading_list(username):
    path = reading_list_file(username)
    if not os.path.exists(path):
        return []
    ids = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                ids.append(line)
    # convert ids to book objects when possible
    books = []
    for bid in ids:
        b = get_book_by_id(bid)
        if b:
            books.append(b)
    return books

def add_to_reading_list(username, book_id):
    path = reading_list_file(username)
    ids = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            ids = [line.strip() for line in f if line.strip()]
    if str(book_id) in ids:
        return False
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{book_id}\n")
    return True

def remove_from_reading_list(username, book_id):
    path = reading_list_file(username)
    if not os.path.exists(path):
        return False
    with open(path, "r", encoding="utf-8") as f:
        ids = [line.strip() for line in f if line.strip()]
    if str(book_id) not in ids:
        return False
    ids = [i for i in ids if i != str(book_id)]
    with open(path, "w", encoding="utf-8") as f:
        for i in ids:
            f.write(f"{i}\n")
    return True

# -------------------------
# Routes
# -------------------------
@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        users = load_users()
        if username in users and users[username] == password:
            session["username"] = username
            flash("登录成功", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("用户名或密码错误", "danger")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("请输入用户名和密码", "warning")
            return render_template("register.html")
        users = load_users()
        if username in users:
            flash("用户名已存在", "danger")
            return render_template("register.html")
        save_user(username, password)
        # create empty reading list file
        open(reading_list_file(username), "a", encoding="utf-8").close()
        flash("注册成功，请登录", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    q = request.args.get("q", "").strip()
    results = search_books(q)
    return render_template("dashboard.html", query=q, results=results)

@app.route("/book/<book_id>")
def book_details(book_id):
    if "username" not in session:
        return redirect(url_for("login"))
    book = get_book_by_id(book_id)
    if not book:
        flash("未找到该书籍", "warning")
        return redirect(url_for("dashboard"))
    # check if in reading list
    rl = load_reading_list(session["username"])
    in_list = any(b["id"] == book_id for b in rl)
    return render_template("book_details.html", book=book, in_list=in_list)

@app.route("/add/<book_id>", methods=["POST"])
def add_book(book_id):
    if "username" not in session:
        return redirect(url_for("login"))
    book = get_book_by_id(book_id)
    if not book:
        flash("书籍不存在", "warning")
        return redirect(url_for("dashboard"))
    added = add_to_reading_list(session["username"], book_id)
    if added:
        flash("已添加到阅读清单", "success")
    else:
        flash("该书已在阅读清单中", "info")
    return redirect(url_for("book_details", book_id=book_id))

@app.route("/reading-list")
def reading_list():
    if "username" not in session:
        return redirect(url_for("login"))
    rl = load_reading_list(session["username"])
    return render_template("reading_list.html", list=rl)

@app.route("/remove/<book_id>", methods=["POST"])
def remove_book(book_id):
    if "username" not in session:
        return redirect(url_for("login"))
    removed = remove_from_reading_list(session["username"], book_id)
    if removed:
        flash("已从阅读清单移除", "success")
    else:
        flash("移除失败或书籍不在清单中", "warning")
    return redirect(url_for("reading_list"))

@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("已登出", "info")
    return redirect(url_for("login"))

# -------------------------
# Initialize sample data
# -------------------------
def init_sample_data():
    ensure_data_dir()
    # sample users
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            f.write("alice:password1\n")
            f.write("bob:secret\n")
            f.write("charlie:12345\n")
    # sample books
    if not os.path.exists(BOOKS_FILE):
        sample_books = [
            ("1", "The Great Gatsby", "F. Scott Fitzgerald",
             "A story of the mysteriously wealthy Jay Gatsby and his love for Daisy Buchanan.",
             "The Great Gatsby is a 1925 novel by American writer F. Scott Fitzgerald. Set in the Jazz Age on Long Island, the novel depicts narrator Nick Carraway's interactions with mysterious millionaire Jay Gatsby and Gatsby's obsession with the beautiful former debutante Daisy Buchanan."),
            ("2", "To Kill a Mockingbird", "Harper Lee",
             "A novel about the serious issues of rape and racial inequality.",
             "Published in 1960, it was immediately successful and has become a classic of modern American literature. The narrator is Scout Finch, who lives with her brother Jem and their widowed father Atticus, a middle-aged lawyer."),
            ("3", "1984", "George Orwell",
             "A dystopian social science fiction novel and cautionary tale about totalitarianism.",
             "Published in 1949, the novel is set in Airstrip One, a province of the superstate Oceania. It follows Winston Smith, a low-ranking member of the Party, who quietly hates the Party and dreams of rebellion."),
            ("4", "Pride and Prejudice", "Jane Austen",
             "A romantic novel that charts the emotional development of the protagonist Elizabeth Bennet.",
             "First published in 1813, the novel revolves around Elizabeth Bennet, the dynamics of manners, upbringing, morality and education in early 19th-century England."),
            ("5", "The Hobbit", "J.R.R. Tolkien",
             "Bilbo Baggins goes on an unexpected journey to win a share of the treasure guarded by Smaug the dragon.",
             "A fantasy novel and children's book by English author J. R. R. Tolkien. The Hobbit is set within Tolkien's fictional universe and follows the quest of home-loving hobbit Bilbo Baggins to gain a share of the treasure guarded by the dragon, Smaug."),
        ]
        with open(BOOKS_FILE, "w", encoding="utf-8") as f:
            for b in sample_books:
                f.write("|".join(b) + "\n")
    # sample reading lists
    for uname, sample_ids in [("alice", ["1", "3"]), ("bob", ["2"]), ("charlie", [])]:
        path = reading_list_file(uname)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                for bid in sample_ids:
                    f.write(f"{bid}\n")

if __name__ == "__main__":
    init_sample_data()
    app.run(debug=True, host="0.0.0.0", port=9001)