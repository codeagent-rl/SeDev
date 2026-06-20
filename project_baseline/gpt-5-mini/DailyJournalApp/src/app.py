from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json
import datetime

# Setup app and template folder
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")
DATA_DIR = os.path.join(BASE_DIR, "data")

app = Flask(__name__, template_folder=TEMPLATE_DIR)
app.secret_key = "daily_journal_secret_key"

USERS_FILE = os.path.join(DATA_DIR, "users.txt")

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def ensure_users_file():
    if not os.path.exists(USERS_FILE):
        # If the file doesn't exist, create an empty one
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            f.write("")

def load_users():
    ensure_data_dir()
    ensure_users_file()
    users = {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Format: username|password
            parts = line.split("|")
            if len(parts) >= 2:
                username = parts[0]
                password = parts[1]
                users[username] = password
    return users

def save_user(username, password):
    ensure_data_dir()
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{password}\n")

def get_entries_file(username):
    safe_username = "".join(c for c in username if c.isalnum() or c in ("_", "-"))
    return os.path.join(DATA_DIR, f"entries_{safe_username}.txt")

def load_entries(username):
    entries_file = get_entries_file(username)
    entries = []
    if not os.path.exists(entries_file):
        return entries
    with open(entries_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                entries.append(obj)
            except Exception:
                continue
    # Sort by date descending (most recent first)
    try:
        entries.sort(key=lambda e: e.get("date", ""), reverse=True)
    except Exception:
        pass
    return entries

def save_entry(username, title, content):
    entries_file = get_entries_file(username)
    ensure_data_dir()
    entry = {
        "id": int(datetime.datetime.now().timestamp() * 1000),
        "title": title,
        "content": content,
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    with open(entries_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()
        users = load_users()
        if username in users and users[username] == password:
            session["username"] = username
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")
            return render_template("login.html", username=username)
    else:
        return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = (request.form.get("password") or "").strip()
        if not username or not password:
            flash("Please provide both username and password.", "error")
            return render_template("register.html", username=username)
        users = load_users()
        if username in users:
            flash("Username already exists. Please choose another.", "error")
            return render_template("register.html", username=username)
        save_user(username, password)
        # Create empty entries file
        entries_file = get_entries_file(username)
        open(entries_file, "a", encoding="utf-8").close()
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    else:
        return render_template("register.html")

def login_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper

@app.route("/dashboard")
@login_required
def dashboard():
    username = session.get("username")
    entries = load_entries(username)
    return render_template("dashboard.html", username=username, entries=entries)

@app.route("/new", methods=["GET"])
@login_required
def new_entry():
    return render_template("new_entry.html")

@app.route("/save", methods=["POST"])
@login_required
def save():
    title = (request.form.get("title") or "").strip()
    content = (request.form.get("content") or "").strip()
    if not title:
        flash("Title cannot be empty.", "error")
        return render_template("new_entry.html", title=title, content=content)
    username = session.get("username")
    save_entry(username, title, content)
    flash("Entry saved successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/entry/<int:entry_id>")
@login_required
def view_entry(entry_id):
    username = session.get("username")
    entries = load_entries(username)
    entry = None
    for e in entries:
        if int(e.get("id", 0)) == entry_id:
            entry = e
            break
    if not entry:
        flash("Entry not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("view_entry.html", entry=entry)

@app.route("/logout")
@login_required
def logout():
    session.pop("username", None)
    flash("Logged out.", "success")
    return redirect(url_for("login"))

if __name__ == "__main__":
    ensure_data_dir()
    ensure_users_file()
    app.run(host="0.0.0.0", port=5000, debug=True)