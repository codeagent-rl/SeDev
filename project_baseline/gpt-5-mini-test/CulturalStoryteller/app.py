from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash

# Configuration
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
STORIES_FILE = os.path.join(DATA_DIR, "stories.txt")
BOOKMARKS_DIR = os.path.join(DATA_DIR, "bookmarks")

app = Flask(__name__)
app.secret_key = "replace_with_a_secure_random_secret_key"


# Utility functions for file-based storage

def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BOOKMARKS_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            f.write("")  # create empty file
    if not os.path.exists(STORIES_FILE):
        # create some sample stories
        sample_stories = [
            {
                "id": "s1",
                "title": "The Moon Rabbit",
                "culture": "East Asian",
                "categories": ["Folktale", "Myth"],
                "summary": "A rabbit that lives on the moon making rice cakes.",
                "text": "Long ago, a kind rabbit offered itself to a hungry traveler and was placed on the moon as reward..."
            },
            {
                "id": "s2",
                "title": "Anansi and the Moss-Covered Rock",
                "culture": "West African",
                "categories": ["Trickster", "Folktale"],
                "summary": "Anansi the spider tricks others to get food but faces consequences.",
                "text": "Anansi discovered a mysterious moss-covered rock that put animals to sleep when they stepped on it..."
            },
            {
                "id": "s3",
                "title": "The Crane Wife",
                "culture": "Japanese",
                "categories": ["Romance", "Myth"],
                "summary": "A man marries a crane in human form with a tragic secret.",
                "text": "A mysterious woman appears at a stranger's home one snowy night. She saves him; they marry but secrets remain..."
            },
            {
                "id": "s4",
                "title": "Raven Steals the Light",
                "culture": "Indigenous (Pacific Northwest)",
                "categories": ["Creation", "Myth"],
                "summary": "Raven brings light to the world in this creation tale.",
                "text": "When the world was dark, Raven set out to bring light. Through cleverness and daring he changed the world forever..."
            }
        ]
        with open(STORIES_FILE, "w", encoding="utf-8") as f:
            for s in sample_stories:
                f.write(json.dumps(s, ensure_ascii=False) + "\n")


def load_users():
    users = []
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                users.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return users


def save_user(user_obj):
    # Append new user as JSON line
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(user_obj, ensure_ascii=False) + "\n")


def find_user(username):
    for u in load_users():
        if u.get("username") == username:
            return u
    return None


def load_stories():
    stories = []
    if not os.path.exists(STORIES_FILE):
        return stories
    with open(STORIES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                stories.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return stories


def get_story_by_id(story_id):
    for s in load_stories():
        if s.get("id") == story_id:
            return s
    return None


def get_bookmarks_path(username):
    safe_name = "".join(c for c in username if c.isalnum() or c in ("_", "-")).lower()
    return os.path.join(BOOKMARKS_DIR, f"bookmarks_{safe_name}.txt")


def load_bookmarked_ids(username):
    path = get_bookmarks_path(username)
    if not os.path.exists(path):
        return []
    ids = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                ids.append(line)
    return ids


def save_bookmarked_ids(username, ids):
    path = get_bookmarks_path(username)
    with open(path, "w", encoding="utf-8") as f:
        for sid in ids:
            f.write(sid + "\n")


# Application routes

# @app.before_first_request
def init_app():
    ensure_data_files()


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template("register.html")
        if find_user(username):
            flash("Username already exists. Please choose another.", "error")
            return render_template("register.html")
        hashed = generate_password_hash(password)
        user_obj = {"username": username, "password": hashed}
        save_user(user_obj)
        # create empty bookmarks file
        save_bookmarked_ids(username, [])
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = find_user(username)
        if not user or not check_password_hash(user.get("password", ""), password):
            flash("Invalid username or password.", "error")
            return render_template("login.html")
        session["username"] = username
        flash(f"Welcome, {username}!", "success")
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    stories = load_stories()
    query = request.args.get("q", "").strip().lower()
    culture = request.args.get("culture", "").strip().lower()
    category = request.args.get("category", "").strip().lower()

    filtered = []
    for s in stories:
        match = True
        if query:
            text_blob = " ".join([s.get("title", ""), s.get("summary", ""), s.get("text", ""), s.get("culture", "")]).lower()
            if query not in text_blob:
                match = False
        if culture:
            if culture not in s.get("culture", "").lower():
                match = False
        if category:
            cats = [c.lower() for c in s.get("categories", [])]
            if category not in cats:
                match = False
        if match:
            filtered.append(s)

    # Collect distinct cultures and categories for filters
    cultures = sorted({s.get("culture", "") for s in stories if s.get("culture")})
    categories = sorted({c for s in stories for c in s.get("categories", [])})

    return render_template("dashboard.html", stories=filtered, cultures=cultures, categories=categories, q=request.args.get("q", ""))


@app.route("/story/<story_id>")
def story_detail(story_id):
    if "username" not in session:
        return redirect(url_for("login"))
    story = get_story_by_id(story_id)
    if not story:
        flash("Story not found.", "error")
        return redirect(url_for("dashboard"))
    bookmarked = False
    bookmarks = load_bookmarked_ids(session["username"])
    if story_id in bookmarks:
        bookmarked = True
    return render_template("story.html", story=story, bookmarked=bookmarked)


@app.route("/add_bookmark/<story_id>", methods=["POST", "GET"])
def add_bookmark(story_id):
    if "username" not in session:
        return redirect(url_for("login"))
    story = get_story_by_id(story_id)
    if not story:
        flash("Story not found.", "error")
        return redirect(url_for("dashboard"))
    username = session["username"]
    ids = load_bookmarked_ids(username)
    if story_id not in ids:
        ids.append(story_id)
        save_bookmarked_ids(username, ids)
        flash("Story added to bookmarks.", "success")
    else:
        flash("Story already in bookmarks.", "info")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/remove_bookmark/<story_id>", methods=["POST", "GET"])
def remove_bookmark(story_id):
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    ids = load_bookmarked_ids(username)
    if story_id in ids:
        ids.remove(story_id)
        save_bookmarked_ids(username, ids)
        flash("Removed from bookmarks.", "success")
    else:
        flash("Story not in bookmarks.", "info")
    return redirect(request.referrer or url_for("bookmarks"))


@app.route("/bookmarks")
def bookmarks():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    ids = load_bookmarked_ids(username)
    stories = load_stories()
    bookmarked_stories = [s for s in stories if s.get("id") in ids]
    return render_template("bookmarks.html", stories=bookmarked_stories)


if __name__ == "__main__":
    app.run(debug=True)