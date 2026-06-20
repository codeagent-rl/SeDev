from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json

app = Flask(__name__)
app.secret_key = "cultural_storyteller_secret_key"

DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.txt")
STORIES_FILE = os.path.join(DATA_DIR, "stories.txt")
BOOKMARKS_FILE = os.path.join(DATA_DIR, "bookmarks.txt")

# Utility functions for data handling

def ensure_data_dir():
    if not os.path.isdir(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_users():
    ensure_data_dir()
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def save_users(users):
    ensure_data_dir()
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def load_stories():
    ensure_data_dir()
    if not os.path.exists(STORIES_FILE):
        return []
    with open(STORIES_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def save_stories(stories):
    ensure_data_dir()
    with open(STORIES_FILE, "w", encoding="utf-8") as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)

def load_bookmarks():
    ensure_data_dir()
    if not os.path.exists(BOOKMARKS_FILE):
        return {}
    with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return {}

def save_bookmarks(bookmarks):
    ensure_data_dir()
    with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
        json.dump(bookmarks, f, ensure_ascii=False, indent=2)

# Initialization to ensure sample data exists
def initialize_sample_data():
    ensure_data_dir()
    if not os.path.exists(USERS_FILE):
        users = [
            {"username": "alice", "password": "alicepass"},
            {"username": "bob", "password": "bobpass"},
            {"username": "carol", "password": "carolpass"}
        ]
        save_users(users)

    if not os.path.exists(STORIES_FILE):
        stories = [
            {
                "id": 1,
                "title": "The Clever Hare",
                "culture": "African",
                "categories": ["Fable", "Animal"],
                "keywords": ["trickster", "hare", "wisdom"],
                "summary": "A story about a clever hare who outsmarts stronger animals.",
                "content": "Once upon a time in the savannah, a clever hare used his wit to survive and teach lessons to others...",
                "background": "An African folktale passed down orally to teach the value of wit and intelligence."
            },
            {
                "id": 2,
                "title": "The Crane and the Crab",
                "culture": "Japanese",
                "categories": ["Fable", "Moral"],
                "keywords": ["crane", "crab", "reward", "kindness"],
                "summary": "A tale reminding people that kindness is rewarded.",
                "content": "In a small coastal village, a crane and a crab formed an unlikely friendship that changed lives...",
                "background": "A traditional Japanese folktale emphasizing kindness and reciprocity."
            },
            {
                "id": 3,
                "title": "The Moon Rabbit",
                "culture": "Mesoamerican",
                "categories": ["Myth", "Origin"],
                "keywords": ["moon", "rabbit", "sacrifice"],
                "summary": "Explains why there appears to be a rabbit shape on the moon.",
                "content": "Long ago, three animals were faced with a challenge from the gods, and the rabbit's sacrifice created a mark on the moon...",
                "background": "A myth found in many cultures of the Americas explaining lunar patterns."
            },
            {
                "id": 4,
                "title": "The Story of Anansi",
                "culture": "West African",
                "categories": ["Myth", "Trickster"],
                "keywords": ["anansi", "spider", "trickster"],
                "summary": "Anansi the spider uses cunning to influence the world of humans and gods.",
                "content": "Anansi wanted all the stories in the world and set out on a journey to gather them from the sky god...",
                "background": "Anansi tales are central to West African storytelling traditions."
            },
            {
                "id": 5,
                "title": "The Wise Woman of the Mountain",
                "culture": "Native American",
                "categories": ["Legend", "Wisdom"],
                "keywords": ["wise", "mountain", "healing"],
                "summary": "A story about a healer who teaches respect for nature.",
                "content": "High up on a sacred mountain lived a wise woman whose knowledge of plants healed many. She also guarded the balance of the land...",
                "background": "A legend that highlights the relationship between people and the natural world."
            }
        ]
        save_stories(stories)

    if not os.path.exists(BOOKMARKS_FILE):
        bookmarks = {
            "alice": [1, 3],
            "bob": [2],
            "carol": []
        }
        save_bookmarks(bookmarks)

initialize_sample_data()

# Helpers
def find_user(username):
    users = load_users()
    for u in users:
        if u["username"] == username:
            return u
    return None

def add_user(username, password):
    users = load_users()
    users.append({"username": username, "password": password})
    save_users(users)

def get_story_by_id(story_id):
    stories = load_stories()
    for s in stories:
        if s["id"] == story_id:
            return s
    return None

def search_stories(query=None, culture=None, category=None):
    stories = load_stories()
    results = []
    q = (query or "").strip().lower()
    for s in stories:
        match = True
        if q:
            in_title = q in s["title"].lower()
            in_summary = q in s["summary"].lower()
            in_keywords = any(q in kw.lower() for kw in s.get("keywords", []))
            in_content = q in s["content"].lower()
            if not (in_title or in_summary or in_keywords or in_content):
                match = False
        if culture:
            if s.get("culture", "").lower() != culture.lower():
                match = False
        if category:
            cats = [c.lower() for c in s.get("categories", [])]
            if category.lower() not in cats:
                match = False
        if match:
            results.append(s)
    return results

def get_user_bookmarks(username):
    bookmarks = load_bookmarks()
    ids = bookmarks.get(username, [])
    stories = []
    for sid in ids:
        st = get_story_by_id(sid)
        if st:
            stories.append(st)
    return stories

def add_bookmark(username, story_id):
    bookmarks = load_bookmarks()
    ids = set(bookmarks.get(username, []))
    ids.add(story_id)
    bookmarks[username] = sorted(list(ids))
    save_bookmarks(bookmarks)

def remove_bookmark(username, story_id):
    bookmarks = load_bookmarks()
    ids = set(bookmarks.get(username, []))
    if story_id in ids:
        ids.remove(story_id)
    bookmarks[username] = sorted(list(ids))
    save_bookmarks(bookmarks)

# Routes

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
            flash("用户名和密码不能为空。")
            return redirect(url_for("register"))
        if find_user(username):
            flash("用户名已存在，请选择其他用户名。")
            return redirect(url_for("register"))
        add_user(username, password)
        flash("注册成功，请登录。")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        user = find_user(username)
        if user and user["password"] == password:
            session["username"] = username
            flash("登录成功。")
            return redirect(url_for("dashboard"))
        flash("用户名或密码错误。")
        return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("已登出。")
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    q = request.args.get("q", "").strip()
    culture = request.args.get("culture", "").strip()
    category = request.args.get("category", "").strip()
    stories = search_stories(query=q or None, culture=culture or None, category=category or None)
    # For filters dropdown, collect available cultures and categories
    all_stories = load_stories()
    cultures = sorted({s.get("culture", "") for s in all_stories if s.get("culture", "")})
    categories = sorted({cat for s in all_stories for cat in s.get("categories", [])})
    return render_template("dashboard.html", stories=stories, q=q, culture=culture, category=category, cultures=cultures, categories=categories)

@app.route("/story/<int:story_id>", methods=["GET", "POST"])
def story_detail(story_id):
    if "username" not in session:
        return redirect(url_for("login"))
    story = get_story_by_id(story_id)
    if not story:
        flash("故事未找到。")
        return redirect(url_for("dashboard"))
    username = session["username"]
    user_bookmark_ids = load_bookmarks().get(username, [])
    is_bookmarked = story_id in user_bookmark_ids
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            add_bookmark(username, story_id)
            flash("已加入书签。")
        elif action == "remove":
            remove_bookmark(username, story_id)
            flash("已从书签中移除。")
        return redirect(url_for("story_detail", story_id=story_id))
    return render_template("story.html", story=story, is_bookmarked=is_bookmarked)

@app.route("/bookmarks", methods=["GET", "POST"])
def bookmarks_page():
    if "username" not in session:
        return redirect(url_for("login"))
    username = session["username"]
    if request.method == "POST":
        # remove bookmark
        story_id = int(request.form.get("story_id", 0))
        remove_bookmark(username, story_id)
        flash("已从书签中移除。")
        return redirect(url_for("bookmarks_page"))
    stories = get_user_bookmarks(username)
    return render_template("bookmarks.html", stories=stories)

if __name__ == "__main__":
    app.run(debug=True)