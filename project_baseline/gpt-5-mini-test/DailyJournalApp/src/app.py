from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import hashlib
import json
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'replace_this_with_a_random_secret_key'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
ENTRIES_FILE = os.path.join(DATA_DIR, "entries.txt")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    # create files if not exist
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            pass
    if not os.path.exists(ENTRIES_FILE):
        with open(ENTRIES_FILE, "w", encoding="utf-8") as f:
            pass


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users():
    users = {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # format: username:hash
            parts = line.split(":", 1)
            if len(parts) == 2:
                username, pw_hash = parts
                users[username] = pw_hash
    return users


def save_user(username: str, password_hash: str):
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}:{password_hash}\n")


def load_entries():
    entries = []
    with open(ENTRIES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                entries.append(entry)
            except json.JSONDecodeError:
                # skip invalid lines
                continue
    return entries


def save_entry(entry: dict):
    with open(ENTRIES_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# @app.before_first_request
def setup():
    ensure_data_files()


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
        if not username or not password:
            flash("Please enter username and password.", "error")
            return render_template("login.html")
        users = load_users()
        pw_hash = hash_password(password)
        if username in users and users[username] == pw_hash:
            session["username"] = username
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")
            return render_template("login.html")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        if not username or not password:
            flash("Please enter username and password.", "error")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("register.html")
        users = load_users()
        if username in users:
            flash("Username already exists. Choose another.", "error")
            return render_template("register.html")
        pw_hash = hash_password(password)
        save_user(username, pw_hash)
        flash("Registration successful. You can now log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    entries = load_entries()
    user_entries = [e for e in entries if e.get("username") == username]
    # sort by date desc
    try:
        user_entries.sort(key=lambda x: x.get("date", ""), reverse=True)
    except Exception:
        pass
    return render_template("dashboard.html", entries=user_entries, username=username)


@app.route("/new", methods=["GET", "POST"])
def new_entry():
    if "username" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title:
            flash("Title is required.", "error")
            return render_template("new_entry.html")
        entry = {
            "id": uuid.uuid4().hex,
            "username": session["username"],
            "title": title,
            "content": content,
            "date": datetime.utcnow().isoformat() + "Z"
        }
        save_entry(entry)
        flash("Entry saved.", "success")
        return redirect(url_for("dashboard"))
    return render_template("new_entry.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)