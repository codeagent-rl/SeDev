from flask import Flask, render_template, request, redirect, url_for, session, flash
from utils import (
    ensure_data_files,
    get_all_cultures,
    get_culture_by_id,
    get_facts_by_culture,
    search_cultures_and_facts,
    read_users,
    add_user,
    verify_user,
    get_fact_by_id,
    get_user_bookmarks,
    add_bookmark,
    remove_bookmark,
)
import os

app = Flask(__name__)
app.secret_key = "culture-facts-secret-key-2026"  # simple secret for session

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
ensure_data_files(DATA_DIR)


def login_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login"))
        return func(*args, **kwargs)

    return wrapper


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            flash("Username and password are required.", "danger")
            return render_template("register.html")
        users = read_users(DATA_DIR)
        if username in users:
            flash("Username already exists. Choose another.", "danger")
            return render_template("register.html")
        add_user(DATA_DIR, username, password)
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if verify_user(DATA_DIR, username, password):
            session["username"] = username
            flash(f"Welcome, {username}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "danger")
            return render_template("login.html")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    q = request.args.get("q", "").strip()
    if q:
        cultures = search_cultures_and_facts(DATA_DIR, q)
    else:
        cultures = get_all_cultures(DATA_DIR)
    return render_template("dashboard.html", cultures=cultures, query=q)


@app.route("/culture/<culture_id>")
@login_required
def culture_detail(culture_id):
    culture = get_culture_by_id(DATA_DIR, culture_id)
    if not culture:
        flash("Culture not found.", "danger")
        return redirect(url_for("dashboard"))
    facts = get_facts_by_culture(DATA_DIR, culture_id)
    user = session.get("username")
    bookmarks = set(get_user_bookmarks(DATA_DIR, user))
    return render_template(
        "culture.html", culture=culture, facts=facts, bookmarks=bookmarks
    )


@app.route("/bookmarks")
@login_required
def bookmarks_page():
    user = session.get("username")
    bookmarked_fact_ids = get_user_bookmarks(DATA_DIR, user)
    facts = [get_fact_by_id(DATA_DIR, fid) for fid in bookmarked_fact_ids]
    facts = [f for f in facts if f is not None]
    return render_template("bookmarks.html", facts=facts)


@app.route("/bookmark/add", methods=["POST"])
@login_required
def bookmark_add():
    fact_id = request.form.get("fact_id")
    user = session.get("username")
    if not fact_id:
        flash("No fact selected.", "danger")
        return redirect(url_for("dashboard"))
    add_bookmark(DATA_DIR, user, fact_id)
    flash("Added to bookmarks.", "success")
    next_page = request.form.get("next") or url_for("dashboard")
    return redirect(next_page)


@app.route("/bookmark/remove", methods=["POST"])
@login_required
def bookmark_remove():
    fact_id = request.form.get("fact_id")
    user = session.get("username")
    if not fact_id:
        flash("No fact selected.", "danger")
        return redirect(url_for("bookmarks_page"))
    remove_bookmark(DATA_DIR, user, fact_id)
    flash("Removed from bookmarks.", "info")
    next_page = request.form.get("next") or url_for("bookmarks_page")
    return redirect(next_page)


if __name__ == "__main__":
    app.run(debug=True)