from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'dev-secret-key-for-session'  # For demo purposes only

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
USERS_FILE = os.path.join(DATA_DIR, 'users.txt')
STORIES_FILE = os.path.join(DATA_DIR, 'stories.txt')


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_users():
    ensure_data_dir()
    users = []
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                users.append(json.loads(line))
            except json.JSONDecodeError:
                # skip bad lines
                continue
    return users


def save_user(user_obj):
    ensure_data_dir()
    with open(USERS_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(user_obj, ensure_ascii=False) + '\n')


def find_user(username):
    users = load_users()
    for u in users:
        if u.get('username') == username:
            return u
    return None


def load_stories():
    ensure_data_dir()
    stories = []
    if not os.path.exists(STORIES_FILE):
        return stories
    with open(STORIES_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                stories.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return stories


def save_story_obj(story_obj):
    ensure_data_dir()
    # Append new story line
    with open(STORIES_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(story_obj, ensure_ascii=False) + '\n')


def overwrite_all_stories(stories):
    ensure_data_dir()
    with open(STORIES_FILE, 'w', encoding='utf-8') as f:
        for s in stories:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')


def get_story_by_id(story_id):
    stories = load_stories()
    for s in stories:
        if s.get('id') == story_id:
            return s
    return None


@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('create_story'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = find_user(username)
        if user and user.get('password') == password:
            session['username'] = username
            flash('登录成功！', 'success')
            return redirect(url_for('create_story'))
        else:
            flash('用户名或密码错误。', 'danger')
            return render_template('login.html', username=username)
    else:
        return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        email = request.form.get('email', '').strip()
        if not username or not password or not email:
            flash('请填写所有字段。', 'warning')
            return render_template('register.html', username=username, email=email)
        if find_user(username):
            flash('用户名已存在，请选择其他用户名。', 'warning')
            return render_template('register.html', username=username, email=email)
        user_obj = {
            'username': username,
            'password': password,  # per PRD, do not encrypt
            'email': email
        }
        save_user(user_obj)
        flash('注册成功，请登录。', 'success')
        return redirect(url_for('login'))
    else:
        return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('已登出。', 'info')
    return redirect(url_for('login'))


@app.route('/create_story', methods=['GET'])
def create_story():
    if 'username' not in session:
        flash('请先登录。', 'warning')
        return redirect(url_for('login'))
    username = session['username']
    story_id = request.args.get('story_id', '')
    edit_story = None
    if story_id:
        s = get_story_by_id(story_id)
        if s and s.get('username') == username:
            edit_story = s
        else:
            flash('无法找到要编辑的故事，或该故事不属于您。', 'danger')
            return redirect(url_for('create_story'))
    # load user's stories
    all_stories = load_stories()
    user_stories = [s for s in all_stories if s.get('username') == username]
    # sort by timestamp desc
    user_stories.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return render_template('create_story.html', stories=user_stories, edit_story=edit_story)


@app.route('/save_story', methods=['POST'])
def save_story():
    if 'username' not in session:
        flash('请先登录。', 'warning')
        return redirect(url_for('login'))
    username = session['username']
    story_id = request.form.get('story_id', '').strip()
    title = request.form.get('title', '').strip()
    content = request.form.get('content', '').strip()
    if not title:
        flash('故事标题不能为空。', 'warning')
        return redirect(url_for('create_story'))
    if not content:
        flash('故事内容不能为空。', 'warning')
        return redirect(url_for('create_story'))
    now = datetime.utcnow().isoformat()
    if story_id:
        # update existing story
        stories = load_stories()
        updated = False
        for s in stories:
            if s.get('id') == story_id and s.get('username') == username:
                s['title'] = title
                s['content'] = content
                s['timestamp'] = now
                updated = True
                break
        if updated:
            overwrite_all_stories(stories)
            flash('故事已更新。', 'success')
            return redirect(url_for('create_story', story_id=story_id))
        else:
            flash('未找到要更新的故事或无权限。', 'danger')
            return redirect(url_for('create_story'))
    else:
        # create new story
        new_story = {
            'id': str(uuid.uuid4()),
            'username': username,
            'title': title,
            'content': content,
            'timestamp': now
        }
        save_story_obj(new_story)
        flash('新故事已保存。', 'success')
        return redirect(url_for('create_story', story_id=new_story['id']))


if __name__ == '__main__':
    # Ensure data dir exists and has sample data
    ensure_data_dir()
    # If files missing, create with sample data
    if not os.path.exists(USERS_FILE) or os.path.getsize(USERS_FILE) == 0:
        sample_users = [
            {"username": "alice", "password": "alice123", "email": "alice@example.com"},
            {"username": "bob", "password": "bob456", "email": "bob@example.com"}
        ]
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            for u in sample_users:
                f.write(json.dumps(u, ensure_ascii=False) + '\n')
    if not os.path.exists(STORIES_FILE) or os.path.getsize(STORIES_FILE) == 0:
        sample_stories = [
            {
                "id": str(uuid.uuid4()),
                "username": "alice",
                "title": "Alice's First Adventure",
                "content": "Once upon a time, Alice discovered a magical garden...",
                "timestamp": datetime.utcnow().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "username": "bob",
                "title": "Bob's Short Tale",
                "content": "Bob wrote a short tale about a wandering traveler.",
                "timestamp": datetime.utcnow().isoformat()
            }
        ]
        with open(STORIES_FILE, 'w', encoding='utf-8') as f:
            for s in sample_stories:
                f.write(json.dumps(s, ensure_ascii=False) + '\n')

    app.run(debug=True, host='0.0.0.0', port=5000)