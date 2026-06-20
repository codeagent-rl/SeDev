from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json
import hashlib
from datetime import datetime
from functools import wraps

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.txt")
PROFILES_FILE = os.path.join(DATA_DIR, "profiles.txt")
TIPS_FILE = os.path.join(DATA_DIR, "tips.txt")
RESOURCES_FILE = os.path.join(DATA_DIR, "resources.txt")
FORUM_FILE = os.path.join(DATA_DIR, "forum.txt")
CONTACTS_FILE = os.path.join(DATA_DIR, "contacts.txt")

app = Flask(__name__, static_folder='../static', template_folder='../templates')
app.secret_key = "replace-this-with-a-random-secret-key"


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for path in [USERS_FILE, PROFILES_FILE, TIPS_FILE, RESOURCES_FILE, FORUM_FILE, CONTACTS_FILE]:
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_user(username):
    users = load_json(USERS_FILE)
    for u in users:
        if u.get("username") == username:
            return u
    return None


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.context_processor
def inject_user():
    username = session.get("username")
    profile = None
    if username:
        profiles = load_json(PROFILES_FILE)
        for p in profiles:
            if p.get("username") == username:
                profile = p
                break
    return dict(current_user=username, current_profile=profile)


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
        user = get_user(username)
        if user and user.get("password_hash") == hash_password(password):
            session["username"] = username
            flash("登录成功", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("用户名或密码错误", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        email = request.form.get("email", "").strip()
        if not username or not password:
            flash("用户名和密码不能为空", "danger")
            return render_template("register.html")
        if password != confirm:
            flash("两次输入的密码不一致", "danger")
            return render_template("register.html")
        if get_user(username):
            flash("用户名已存在", "danger")
            return render_template("register.html")
        users = load_json(USERS_FILE)
        users.append({
            "username": username,
            "password_hash": hash_password(password),
            "email": email,
            "created_at": datetime.utcnow().isoformat()
        })
        save_json(USERS_FILE, users)
        profiles = load_json(PROFILES_FILE)
        profiles.append({
            "username": username,
            "full_name": "",
            "bio": "",
            "location": ""
        })
        save_json(PROFILES_FILE, profiles)
        flash("注册成功，请登录", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("已登出", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/intro")
@login_required
def intro():
    return render_template("intro.html")


@app.route("/tips", methods=["GET", "POST"])
@login_required
def tips():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        author = session.get("username")
        if not title or not content:
            flash("标题和内容不能为空", "danger")
        else:
            tips = load_json(TIPS_FILE)
            tip_id = (tips[-1]["id"] + 1) if tips else 1
            tips.append({
                "id": tip_id,
                "title": title,
                "content": content,
                "author": author,
                "created_at": datetime.utcnow().isoformat()
            })
            save_json(TIPS_FILE, tips)
            flash("小贴士已提交", "success")
            return redirect(url_for("tips"))
    tips_list = reversed(load_json(TIPS_FILE))
    return render_template("tips.html", tips=tips_list)


@app.route("/resources", methods=["GET", "POST"])
@login_required
def resources():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        link = request.form.get("link", "").strip()
        description = request.form.get("description", "").strip()
        author = session.get("username")
        if not title or not link:
            flash("标题和链接不能为空", "danger")
        else:
            resources = load_json(RESOURCES_FILE)
            res_id = (resources[-1]["id"] + 1) if resources else 1
            resources.append({
                "id": res_id,
                "title": title,
                "link": link,
                "description": description,
                "author": author,
                "created_at": datetime.utcnow().isoformat()
            })
            save_json(RESOURCES_FILE, resources)
            flash("资源已添加", "success")
            return redirect(url_for("resources"))
    resources_list = reversed(load_json(RESOURCES_FILE))
    return render_template("resources.html", resources=resources_list)


@app.route("/forum", methods=["GET", "POST"])
@login_required
def forum():
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        author = session.get("username")
        if not subject or not message:
            flash("主题和内容不能为空", "danger")
        else:
            posts = load_json(FORUM_FILE)
            post_id = (posts[-1]["id"] + 1) if posts else 1
            posts.append({
                "id": post_id,
                "subject": subject,
                "message": message,
                "author": author,
                "created_at": datetime.utcnow().isoformat(),
                "replies": []
            })
            save_json(FORUM_FILE, posts)
            flash("帖子已发布", "success")
            return redirect(url_for("forum"))
    posts = reversed(load_json(FORUM_FILE))
    return render_template("forum.html", posts=posts)


@app.route("/forum/reply/<int:post_id>", methods=["POST"])
@login_required
def forum_reply(post_id):
    reply = request.form.get("reply", "").strip()
    author = session.get("username")
    if not reply:
        flash("回复不能为空", "danger")
        return redirect(url_for("forum"))
    posts = load_json(FORUM_FILE)
    for p in posts:
        if p.get("id") == post_id:
            replies = p.get("replies", [])
            replies.append({
                "author": author,
                "message": reply,
                "created_at": datetime.utcnow().isoformat()
            })
            p["replies"] = replies
            save_json(FORUM_FILE, posts)
            flash("回复已发布", "success")
            return redirect(url_for("forum"))
    flash("未找到帖子", "danger")
    return redirect(url_for("forum"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    username = session.get("username")
    profiles = load_json(PROFILES_FILE)
    profile = next((p for p in profiles if p.get("username") == username), None)
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        bio = request.form.get("bio", "").strip()
        location = request.form.get("location", "").strip()
        email = request.form.get("email", "").strip()
        # update profile
        if profile:
            profile["full_name"] = full_name
            profile["bio"] = bio
            profile["location"] = location
            # update profiles file
            for i, p in enumerate(profiles):
                if p.get("username") == username:
                    profiles[i] = profile
                    break
        else:
            profile = {"username": username, "full_name": full_name, "bio": bio, "location": location}
            profiles.append(profile)
        save_json(PROFILES_FILE, profiles)
        # update email in users file if provided
        if email:
            users = load_json(USERS_FILE)
            for i, u in enumerate(users):
                if u.get("username") == username:
                    users[i]["email"] = email
                    break
            save_json(USERS_FILE, users)
        flash("个人信息已更新", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html", profile=profile)


@app.route("/contact", methods=["GET", "POST"])
@login_required
def contact():
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        author = session.get("username")
        if not subject or not message:
            flash("主题和内容不能为空", "danger")
        else:
            contacts = load_json(CONTACTS_FILE)
            contact_id = (contacts[-1]["id"] + 1) if contacts else 1
            contacts.append({
                "id": contact_id,
                "subject": subject,
                "message": message,
                "author": author,
                "created_at": datetime.utcnow().isoformat()
            })
            save_json(CONTACTS_FILE, contacts)
            flash("已发送给支持团队，我们会尽快联系您。", "success")
            return redirect(url_for("contact"))
    return render_template("contact.html")


if __name__ == "__main__":
    ensure_data_files()
    app.run(debug=True, host="0.0.0.0", port=5000)