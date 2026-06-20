from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
FREELANCERS_FILE = os.path.join(DATA_DIR, "freelancers.txt")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.txt")

app = Flask(__name__)
app.secret_key = "change_this_secret_in_production"


# Utility functions for file-based storage (JSON lines)
def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    for path in [USERS_FILE, FREELANCERS_FILE, PROJECTS_FILE]:
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                pass  # create empty file


def read_records(path):
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    # skip bad lines
                    continue
    return records


def write_records(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def append_record(path, record):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def get_next_id(records):
    if not records:
        return 1
    return max(r.get("id", 0) for r in records) + 1


# Initialize sample data if empty
def initialize_sample_data():
    ensure_data_dir()

    users = read_records(USERS_FILE)
    freelancers = read_records(FREELANCERS_FILE)
    projects = read_records(PROJECTS_FILE)

    if not users:
        sample_users = [
            {"id": 1, "username": "alice", "password": "password123", "email": "alice@example.com"},
            {"id": 2, "username": "bob", "password": "secret", "email": "bob@example.com"},
        ]
        write_records(USERS_FILE, sample_users)

    if not freelancers:
        sample_freelancers = [
            {"id": 1, "name": "John Doe", "bio": "Full-stack developer with 5 years of experience.", "skills": "Python, JavaScript, Flask"},
            {"id": 2, "name": "Jane Smith", "bio": "UI/UX designer specializing in web and mobile.", "skills": "Figma, Sketch, HTML/CSS"},
            {"id": 3, "name": "Mike Johnson", "bio": "Data scientist and machine learning engineer.", "skills": "Python, Pandas, Scikit-learn"},
        ]
        write_records(FREELANCERS_FILE, sample_freelancers)

    if not projects:
        sample_projects = [
            {"id": 1, "name": "Website Redesign", "description": "Redesign company website for better conversion.", "freelancer_id": 2, "owner_id": 1},
            {"id": 2, "name": "Data Pipeline", "description": "Build ETL pipeline for analytics.", "freelancer_id": 3, "owner_id": 2},
        ]
        write_records(PROJECTS_FILE, sample_projects)


# Helper to get current user
def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    users = read_records(USERS_FILE)
    for u in users:
        if u.get("id") == user_id:
            return u
    return None


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        users = read_records(USERS_FILE)
        for u in users:
            if u.get("username") == username and u.get("password") == password:
                session["user_id"] = u.get("id")
                flash("Login successful.", "success")
                return redirect(url_for("home"))
        flash("Invalid username or password.", "danger")
        return render_template("login.html", username=username)
    else:
        return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        email = request.form.get("email", "").strip()
        if not username or not password:
            flash("Username and password are required.", "warning")
            return render_template("register.html", username=username, email=email)
        users = read_records(USERS_FILE)
        if any(u.get("username") == username for u in users):
            flash("Username already exists.", "warning")
            return render_template("register.html", username=username, email=email)
        new_id = get_next_id(users)
        new_user = {"id": new_id, "username": username, "password": password, "email": email}
        append_record(USERS_FILE, new_user)
        session["user_id"] = new_id
        flash("Registration successful. You are now logged in.", "success")
        return redirect(url_for("home"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/home")
def home():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    query = request.args.get("q", "").strip()
    freelancers = read_records(FREELANCERS_FILE)
    results = []
    if query:
        q_lower = query.lower()
        results = [f for f in freelancers if q_lower in f.get("name", "").lower()]
    return render_template("home.html", user=user, query=query, results=results)


@app.route("/freelancers/<int:fid>")
def freelancer_detail(fid):
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    freelancers = read_records(FREELANCERS_FILE)
    freelancer = next((f for f in freelancers if f.get("id") == fid), None)
    if not freelancer:
        flash("Freelancer not found.", "warning")
        return redirect(url_for("home"))
    return render_template("freelancer_detail.html", freelancer=freelancer)


@app.route("/projects")
def projects():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    projects = read_records(PROJECTS_FILE)
    freelancers = read_records(FREELANCERS_FILE)
    users = read_records(USERS_FILE)
    # augment projects with freelancer name and owner username
    for p in projects:
        f = next((fr for fr in freelancers if fr.get("id") == p.get("freelancer_id")), None)
        o = next((u for u in users if u.get("id") == p.get("owner_id")), None)
        p["freelancer_name"] = f.get("name") if f else "Unknown"
        p["owner_username"] = o.get("username") if o else "Unknown"
    return render_template("projects.html", projects=projects)


@app.route("/projects/new", methods=["GET", "POST"])
def create_project():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    freelancers = read_records(FREELANCERS_FILE)
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        freelancer_id = request.form.get("freelancer_id")
        if not name or not freelancer_id:
            flash("Project name and freelancer selection are required.", "warning")
            return render_template("create_project.html", freelancers=freelancers, name=name, description=description)
        try:
            freelancer_id = int(freelancer_id)
        except ValueError:
            flash("Invalid freelancer selected.", "warning")
            return render_template("create_project.html", freelancers=freelancers, name=name, description=description)
        projects = read_records(PROJECTS_FILE)
        new_id = get_next_id(projects)
        new_project = {
            "id": new_id,
            "name": name,
            "description": description,
            "freelancer_id": freelancer_id,
            "owner_id": user.get("id"),
        }
        append_record(PROJECTS_FILE, new_project)
        flash("Project created successfully.", "success")
        return redirect(url_for("projects"))
    return render_template("create_project.html", freelancers=freelancers)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    if request.method == "POST":
        new_username = request.form.get("username", "").strip()
        new_email = request.form.get("email", "").strip()
        if not new_username:
            flash("Username cannot be empty.", "warning")
            return render_template("profile.html", user=user)
        users = read_records(USERS_FILE)
        # Update the user record
        updated = False
        for u in users:
            if u.get("id") == user.get("id"):
                u["username"] = new_username
                u["email"] = new_email
                updated = True
                break
        if updated:
            write_records(USERS_FILE, users)
            # Update session info (re-fetch user)
            session["user_id"] = user.get("id")
            flash("Profile updated successfully.", "success")
        else:
            flash("Failed to update profile.", "danger")
        # re-fetch user
        user = get_current_user()
        return render_template("profile.html", user=user)
    return render_template("profile.html", user=user)


if __name__ == "__main__":
    initialize_sample_data()
    app.run(debug=True)