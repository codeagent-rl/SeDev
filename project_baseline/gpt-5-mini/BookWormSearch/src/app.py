from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import hashlib
from utils import (
    ensure_data_files,
    load_users,
    save_user,
    load_books,
    get_book_by_id,
    load_reading_list,
    add_to_reading_list,
    remove_from_reading_list,
    save_reading_list,
)

app = Flask(__name__)
app.secret_key = "change_this_to_a_random_secret_in_production"

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ensure_data_files(DATA_DIR)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@app.route("/")
def index():
    if session.get("username"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("username"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template("register.html")
        if password != password2:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        users = load_users(DATA_DIR)
        if username in users:
            flash("Username already exists.", "error")
            return render_template("register.html")

        save_user(DATA_DIR, username, hash_password(password))
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("username"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        users = load_users(DATA_DIR)
        pw_hash = hash_password(password)
        if username in users and users[username]["password_hash"] == pw_hash:
            session["username"] = username
            flash(f"Welcome, {username}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")
            return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if not session.get("username"):
        return redirect(url_for("login"))

    q = request.args.get("q", "").strip()
    books = load_books(DATA_DIR)
    results = []

    if q:
        ql = q.lower()
        keywords = [k for k in ql.split() if k]
        for b in books:
            searchable = " ".join(
                [str(b.get("title", "")), str(b.get("author", "")), str(b.get("summary", "")), str(b.get("description", ""))]
            ).lower()
            if all(k in searchable for k in keywords):
                results.append(b)
    else:
        # show all when no query (or could be popular)
        results = books

    return render_template("dashboard.html", books=results, query=q)


@app.route("/book/<book_id>", methods=["GET", "POST"])
def book_detail(book_id):
    if not session.get("username"):
        return redirect(url_for("login"))

    book = get_book_by_id(DATA_DIR, book_id)
    if not book:
        flash("Book not found.", "error")
        return redirect(url_for("dashboard"))

    username = session["username"]
    reading_list = load_reading_list(DATA_DIR, username)

    in_list = book_id in reading_list

    return render_template("book.html", book=book, in_list=in_list)


@app.route("/add/<book_id>", methods=["POST"])
def add_book(book_id):
    if not session.get("username"):
        return redirect(url_for("login"))

    username = session["username"]
    book = get_book_by_id(DATA_DIR, book_id)
    if not book:
        flash("Book not found.", "error")
        return redirect(url_for("dashboard"))

    add_to_reading_list(DATA_DIR, username, book_id)
    flash(f"'{book.get('title')}' has been added to your reading list.", "success")
    return redirect(url_for("book_detail", book_id=book_id))


@app.route("/reading-list")
def reading_list_view():
    if not session.get("username"):
        return redirect(url_for("login"))

    username = session["username"]
    book_ids = load_reading_list(DATA_DIR, username)
    books = []
    for bid in book_ids:
        b = get_book_by_id(DATA_DIR, bid)
        if b:
            books.append(b)

    return render_template("reading_list.html", books=books)


@app.route("/remove/<book_id>", methods=["POST"])
def remove_book(book_id):
    if not session.get("username"):
        return redirect(url_for("login"))

    username = session["username"]
    remove_from_reading_list(DATA_DIR, username, book_id)
    flash("Book removed from your reading list.", "info")
    return redirect(url_for("reading_list_view"))


@app.route("/clear-reading-list", methods=["POST"])
def clear_reading_list():
    if not session.get("username"):
        return redirect(url_for("login"))

    username = session["username"]
    save_reading_list(DATA_DIR, username, [])
    flash("Your reading list has been cleared.", "info")
    return redirect(url_for("reading_list_view"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)