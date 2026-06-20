from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import hashlib
import uuid
from datetime import datetime

# Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
TIPS_FILE = os.path.join(DATA_DIR, "tips.txt")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.txt")

app = Flask(__name__)
app.secret_key = os.environ.get("DHT_SECRET_KEY", "change_this_secret_for_prod")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for path in (USERS_FILE, TIPS_FILE, FEEDBACK_FILE):
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                # For tips file, populate some sample tips if it's the tips file
                if path == TIPS_FILE:
                    sample = [
                        # id|date|title|content
                        "1|2026-02-15|Stay Hydrated|Drink at least 8 glasses of water a day to keep your body hydrated.",
                        "2|2026-02-16|Move Regularly|Take short walking breaks every hour to reduce sedentary harm.",
                        "3|2026-02-17|Balanced Diet|Include a variety of vegetables and lean proteins in your meals.",
                    ]
                    f.write("\n".join(sample) + "\n")
                else:
                    # create empty file
                    f.write("")


ensure_data_files()


# ---------- User functions ----------
def hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((password + salt).encode("utf-8")).hexdigest()


def read_users():
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # format: username|salt|hash
            parts = line.split("|")
            if len(parts) != 3:
                continue
            username, salt, pwhash = parts
            users[username] = {"salt": salt, "hash": pwhash}
    return users


def add_user(username: str, password: str) -> bool:
    users = read_users()
    if username in users:
        return False
    salt = uuid.uuid4().hex
    pwhash = hash_password(password, salt)
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{salt}|{pwhash}\n")
    return True


def verify_user(username: str, password: str) -> bool:
    users = read_users()
    if username not in users:
        return False
    salt = users[username]["salt"]
    return users[username]["hash"] == hash_password(password, salt)


# ---------- Tips functions ----------
def read_tips():
    """
    Returns list of tips sorted by id (ascending). Each tip is dict with keys:
    id (int), date (YYYY-MM-DD), title, content
    """
    tips = []
    if not os.path.exists(TIPS_FILE):
        return tips
    with open(TIPS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|", 3)
            # ensure we have id|date|title|content
            if len(parts) < 4:
                continue
            tid, date_str, title, content = parts
            try:
                tid_int = int(tid)
            except ValueError:
                continue
            tips.append({"id": tid_int, "date": date_str, "title": title, "content": content})
    tips.sort(key=lambda x: x["id"])
    return tips


def get_tip_by_index(idx: int):
    tips = read_tips()
    if not tips:
        return None, -1, -1
    if idx < 0:
        idx = 0
    if idx >= len(tips):
        idx = len(tips) - 1
    tip = tips[idx]
    prev_idx = idx - 1 if idx - 1 >= 0 else None
    next_idx = idx + 1 if idx + 1 < len(tips) else None
    return tip, prev_idx, next_idx


def get_latest_index():
    tips = read_tips()
    if not tips:
        return 0
    return len(tips) - 1


def search_tips(query: str):
    query = query.lower().strip()
    results = []
    for tip in read_tips():
        if query in tip["title"].lower() or query in tip["content"].lower() or query in tip["date"]:
            results.append(tip)
    return results


# ---------- Feedback functions ----------
def read_feedbacks():
    feedbacks = []
    if not os.path.exists(FEEDBACK_FILE):
        return feedbacks
    with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # format: fb_id|username|date|tip_id|comment
            parts = line.split("|", 4)
            if len(parts) < 5:
                continue
            fbid, username, date_str, tip_id_str, comment = parts
            try:
                fbid_i = int(fbid)
                tip_id_i = int(tip_id_str)
            except ValueError:
                continue
            feedbacks.append({
                "id": fbid_i,
                "username": username,
                "date": date_str,
                "tip_id": tip_id_i,
                "comment": comment
            })
    feedbacks.sort(key=lambda x: x["id"])
    return feedbacks


def add_feedback(username: str, tip_id: int, comment: str):
    feedbacks = read_feedbacks()
    next_id = 1
    if feedbacks:
        next_id = feedbacks[-1]["id"] + 1
    date_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    # sanitize newlines
    comment = comment.replace("\n", " ").strip()
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
        f.write(f"{next_id}|{username}|{date_str}|{tip_id}|{comment}\n")
    return True


def get_feedback_for_tip(tip_id: int):
    return [fb for fb in read_feedbacks() if fb["tip_id"] == tip_id]


# ---------- Routes ----------
@app.route("/")
def index():
    # Start from login page as per requirement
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
            flash("Please enter username and password.", "warning")
            return render_template("login.html")
        if verify_user(username, password):
            session["username"] = username
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "danger")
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
            flash("Username and password are required.", "warning")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.", "warning")
            return render_template("register.html")
        ok = add_user(username, password)
        if not ok:
            flash("Username already exists.", "danger")
            return render_template("register.html")
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    tips = read_tips()
    if not tips:
        return render_template("dashboard.html", tip=None, prev_idx=None, next_idx=None)
    latest_idx = get_latest_index()
    return redirect(url_for("view_tip", idx=latest_idx))


@app.route("/tip/<int:idx>", methods=["GET"])
def view_tip(idx):
    if "username" not in session:
        return redirect(url_for("login"))
    tip, prev_idx, next_idx = get_tip_by_index(idx)
    if tip is None:
        flash("No tips available yet.", "info")
        return render_template("dashboard.html", tip=None, prev_idx=None, next_idx=None)
    feedbacks = get_feedback_for_tip(tip["id"])
    return render_template("dashboard.html", tip=tip, prev_idx=prev_idx, next_idx=next_idx, feedbacks=feedbacks)


@app.route("/archive", methods=["GET"])
def archive():
    if "username" not in session:
        return redirect(url_for("login"))
    q = request.args.get("q", "").strip()
    tips = read_tips()
    results = tips
    if q:
        results = search_tips(q)
    return render_template("archive.html", tips=results, query=q)


@app.route("/feedback/<int:tip_id>", methods=["GET", "POST"])
def feedback(tip_id):
    if "username" not in session:
        return redirect(url_for("login"))
    tips = read_tips()
    tip = next((t for t in tips if t["id"] == tip_id), None)
    if not tip:
        flash("Tip not found.", "warning")
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        comment = request.form.get("comment", "").strip()
        if not comment:
            flash("Please enter feedback message.", "warning")
            return redirect(url_for("feedback", tip_id=tip_id))
        add_feedback(session["username"], tip_id, comment)
        flash("Thank you for your feedback!", "success")
        return redirect(url_for("view_tip", idx=tips.index(tip)))
    feedbacks = get_feedback_for_tip(tip_id)
    return render_template("feedback.html", tip=tip, feedbacks=feedbacks)


# ---------- Utilities for adding tips (admin convenience) ----------
@app.route("/_add_tip", methods=["GET", "POST"])
def _add_tip():
    """
    Lightweight page to add tips locally. This is intentionally not linked from UI.
    Useful for local maintenance.
    """
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        date_str = request.form.get("date", "").strip() or datetime.utcnow().strftime("%Y-%m-%d")
        if not title or not content:
            flash("Title and content required.", "warning")
            return render_template("_add_tip.html")
        tips = read_tips()
        next_id = 1
        if tips:
            next_id = tips[-1]["id"] + 1
        # sanitize newlines
        content_clean = content.replace("\n", " ")
        with open(TIPS_FILE, "a", encoding="utf-8") as f:
            f.write(f"{next_id}|{date_str}|{title}|{content_clean}\n")
        flash("Tip added.", "success")
        return redirect(url_for("_add_tip"))
    return render_template("_add_tip.html")


if __name__ == "__main__":
    app.run(debug=True)