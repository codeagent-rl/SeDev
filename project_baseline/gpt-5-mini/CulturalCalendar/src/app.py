from flask import Flask, render_template, request, redirect, url_for, session, flash
from utils import (
    get_users,
    add_user,
    validate_user,
    get_events,
    get_event_by_id,
    search_events,
    add_reminder,
    get_user_reminders,
    remove_reminder,
)
import os

app = Flask(__name__)
app.secret_key = "super-secret-key"  # For demo purposes only

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def login_required(f):
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            flash("Please log in to access this page.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if validate_user(username, password):
            session["username"] = username
            flash("Logged in successfully.")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.")
            return render_template("login.html", username=username)
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            flash("Please provide both username and password.")
            return render_template("register.html", username=username)
        users = get_users()
        if username in users:
            flash("Username already exists.")
            return render_template("register.html", username=username)
        add_user(username, password)
        flash("Registration successful. Please log in.")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    date = request.args.get("date", "").strip()
    events = get_events()
    if q or category or date:
        events = search_events(events, q, category, date)
    categories = sorted(list({e["category"] for e in get_events()}))
    return render_template(
        "dashboard.html", events=events, query=q, categories=categories, selected_category=category, date=date
    )


@app.route("/event/<event_id>")
def event_detail(event_id):
    event = get_event_by_id(event_id)
    if not event:
        flash("Event not found.")
        return redirect(url_for("dashboard"))
    user = session.get("username")
    user_has_reminder = False
    if user:
        reminders = get_user_reminders(user)
        user_has_reminder = any(r["id"] == event_id for r in reminders)
    return render_template("event.html", event=event, user=session.get("username"), user_has_reminder=user_has_reminder)


@app.route("/set_reminder/<event_id>", methods=["POST"])
@login_required
def set_reminder(event_id):
    username = session.get("username")
    event = get_event_by_id(event_id)
    if not event:
        flash("Event not found.")
        return redirect(url_for("dashboard"))
    success = add_reminder(username, event_id)
    if success:
        flash("Reminder set.")
    else:
        flash("Reminder already exists.")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/reminders", methods=["GET", "POST"])
@login_required
def reminders():
    username = session.get("username")
    if request.method == "POST":
        # handle removal
        remove_id = request.form.get("remove_id")
        if remove_id:
            remove_reminder(username, remove_id)
            flash("Reminder removed.")
            return redirect(url_for("reminders"))
    reminders_list = get_user_reminders(username)
    return render_template("reminders.html", reminders=reminders_list)


if __name__ == "__main__":
    app.run(debug=True)