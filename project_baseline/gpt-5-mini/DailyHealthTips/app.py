from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "daily_health_tips_secret_key"

DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
TIPS_FILE = os.path.join(DATA_DIR, "tips.txt")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.txt")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        # Pre-populated test users (username|password|fullname)
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            f.write("alice|password1|Alice Smith\n")
            f.write("bob|secret|Bob Lee\n")
            f.write("charlie|1234|Charlie Chan\n")
    if not os.path.exists(TIPS_FILE):
        # Pre-populated tips (id|date|title|content)
        with open(TIPS_FILE, "w", encoding="utf-8") as f:
            f.write("1|2026-02-15|Stay Hydrated|Drinking enough water is essential for overall health. Try to drink at least 8 glasses of water a day.\n")
            f.write("2|2026-02-16|Morning Stretch|A short stretching routine in the morning can increase flexibility and reduce tension.\n")
            f.write("3|2026-02-17|Balanced Diet|Include a variety of fruits, vegetables, whole grains, and lean proteins in your diet.\n")
            f.write("4|2026-02-18|Sleep Well|Aim for 7-9 hours of sleep each night to support recovery and mental clarity.\n")
            f.write("5|2026-02-19|Take Breaks|Take short breaks during work to rest your eyes and move your body to maintain productivity.\n")
    if not os.path.exists(FEEDBACK_FILE):
        # Some sample feedback entries (username|tip_id|message|timestamp)
        with open(FEEDBACK_FILE, "w", encoding="utf-8") as f:
            f.write("alice|3|Great tip, thanks!|2026-02-18 10:00:00\n")
            f.write("bob|1|I try to drink more water.|2026-02-16 09:30:00\n")


def read_users():
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 2:
                username = parts[0]
                password = parts[1]
                fullname = parts[2] if len(parts) >= 3 else ""
                users[username] = {"password": password, "fullname": fullname}
    return users


def add_user(username, password, fullname=""):
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{password}|{fullname}\n")


def read_tips():
    tips = []
    if not os.path.exists(TIPS_FILE):
        return tips
    with open(TIPS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|", 3)
            if len(parts) == 4:
                tid = int(parts[0])
                date = parts[1]
                title = parts[2]
                content = parts[3]
                tips.append({"id": tid, "date": date, "title": title, "content": content})
    tips.sort(key=lambda x: x["id"])
    return tips


def get_tip_by_id(tid):
    tips = read_tips()
    for t in tips:
        if t["id"] == tid:
            return t
    return None


def read_feedbacks():
    feedbacks = []
    if not os.path.exists(FEEDBACK_FILE):
        return feedbacks
    with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|", 3)
            if len(parts) == 4:
                username = parts[0]
                tip_id = int(parts[1])
                message = parts[2]
                ts = parts[3]
                feedbacks.append({"username": username, "tip_id": tip_id, "message": message, "timestamp": ts})
    return feedbacks


def add_feedback(username, tip_id, message):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{tip_id}|{message}|{ts}\n")


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("daily_tip"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        users = read_users()
        user = users.get(username)
        if user and password == user["password"]:
            session["username"] = username
            session["fullname"] = user.get("fullname", "")
            return redirect(url_for("daily_tip"))
        else:
            flash("Invalid username or password", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        fullname = request.form.get("fullname", "").strip()
        if not username or not password:
            flash("Username and password are required.", "warning")
            return redirect(url_for("register"))
        users = read_users()
        if username in users:
            flash("Username already exists.", "warning")
            return redirect(url_for("register"))
        add_user(username, password, fullname)
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/tips")
def daily_tip():
    if "username" not in session:
        return redirect(url_for("login"))
    tips = read_tips()
    if not tips:
        return render_template("tips.html", tip=None, prev_id=None, next_id=None)
    # Determine current tip id from query param or default to last (most recent)
    try:
        current_id = int(request.args.get("id", tips[-1]["id"]))
    except:
        current_id = tips[-1]["id"]
    tip = get_tip_by_id(current_id)
    if not tip:
        tip = tips[-1]
        current_id = tip["id"]
    # find prev and next
    ids = [t["id"] for t in tips]
    idx = ids.index(current_id)
    prev_id = ids[idx - 1] if idx > 0 else None
    next_id = ids[idx + 1] if idx < len(ids) - 1 else None
    feedbacks = [f for f in read_feedbacks() if f["tip_id"] == current_id]
    return render_template("tips.html", tip=tip, prev_id=prev_id, next_id=next_id, feedbacks=feedbacks)


@app.route("/archive")
def archive():
    if "username" not in session:
        return redirect(url_for("login"))
    query = request.args.get("q", "").strip().lower()
    tips = read_tips()
    if query:
        filtered = []
        for t in tips:
            if query in t["title"].lower() or query in t["content"].lower() or query in t["date"].lower():
                filtered.append(t)
        tips = filtered
    return render_template("archive.html", tips=tips, query=query)


@app.route("/tip/<int:tid>", methods=["GET", "POST"])
def tip_detail(tid):
    if "username" not in session:
        return redirect(url_for("login"))
    tip = get_tip_by_id(tid)
    if not tip:
        flash("Tip not found.", "warning")
        return redirect(url_for("daily_tip"))
    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            add_feedback(session["username"], tid, message)
            flash("Feedback submitted. Thank you!", "success")
            return redirect(url_for("tip_detail", tid=tid))
        else:
            flash("Feedback message cannot be empty.", "warning")
    feedbacks = [f for f in read_feedbacks() if f["tip_id"] == tid]
    return render_template("tip_detail.html", tip=tip, feedbacks=feedbacks)


@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    if "username" not in session:
        return redirect(url_for("login"))
    tip_id = request.form.get("tip_id")
    message = request.form.get("message", "").strip()
    try:
        tid = int(tip_id)
    except:
        flash("Invalid tip id.", "warning")
        return redirect(url_for("daily_tip"))
    if message:
        add_feedback(session["username"], tid, message)
        flash("Feedback submitted. Thank you!", "success")
    else:
        flash("Feedback message cannot be empty.", "warning")
    return redirect(url_for("tip_detail", tid=tid))


if __name__ == "__main__":
    ensure_data_files()
    app.run(debug=True)