from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from utils import (
    read_events,
    get_event_by_id,
    search_events,
    add_user,
    verify_user,
    read_reminders_for_user,
    add_reminder,
    remove_reminder,
)

app = Flask(__name__)
app.secret_key = "super-secret-key-change-me"  # In production, set via env var


def login_required(fn):
    from functools import wraps

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)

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
        password = request.form.get("password", "")
        if not username or not password:
            flash("Please provide both username and password.", "danger")
            return render_template("register.html")
        success, msg = add_user(username, password)
        if success:
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
        else:
            flash(msg, "danger")
            return render_template("register.html")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if verify_user(username, password):
            session["username"] = username
            flash(f"Welcome, {username}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "danger")
            return render_template("login.html")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    date = request.args.get("date", "").strip()
    if q or category or date:
        events = search_events(query=q, category=category, date=date)
    else:
        events = read_events()
    # sort by date ascending
    events_sorted = sorted(events, key=lambda e: e["date"])
    categories = sorted(list({e["category"] for e in events}))
    return render_template(
        "dashboard.html", events=events_sorted, categories=categories, q=q, category=category, date=date
    )


@app.route("/event/<event_id>")
@login_required
def event_detail(event_id):
    event = get_event_by_id(event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("dashboard"))
    username = session.get("username")
    user_reminders = read_reminders_for_user(username)
    has_reminder = any(r["event_id"] == event_id for r in user_reminders)
    return render_template("event_detail.html", event=event, has_reminder=has_reminder)


@app.route("/set_reminder/<event_id>", methods=["POST"])
@login_required
def set_reminder(event_id):
    username = session.get("username")
    event = get_event_by_id(event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("dashboard"))
    success, msg = add_reminder(username, event_id)
    if success:
        flash("Reminder set successfully.", "success")
    else:
        flash(msg, "warning")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/reminders")
@login_required
def reminders():
    username = session.get("username")
    user_reminders = read_reminders_for_user(username)
    # enrich with event details
    enriched = []
    for r in user_reminders:
        event = get_event_by_id(r["event_id"])
        if event:
            enriched.append({"event": event, "added_at": r.get("added_at", "")})
    enriched_sorted = sorted(enriched, key=lambda i: i["event"]["date"])
    return render_template("reminders.html", reminders=enriched_sorted)


@app.route("/remove_reminder/<event_id>", methods=["POST"])
@login_required
def remove_reminder_route(event_id):
    username = session.get("username")
    success = remove_reminder(username, event_id)
    if success:
        flash("Reminder removed.", "success")
    else:
        flash("Could not remove reminder.", "danger")
    return redirect(url_for("reminders"))


if __name__ == "__main__":
    # Ensure data directory exists (utils will create files as needed)
    app.run(debug=True)