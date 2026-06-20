from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json
import hashlib
import time

DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.txt')
STORIES_FILE = os.path.join(DATA_DIR, 'stories.txt')
SECRET_KEY = 'change_this_to_a_random_secret_in_production'

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Ensure data directory and files exist
os.makedirs(DATA_DIR, exist_ok=True)
for path in (USERS_FILE, STORIES_FILE):
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write('')


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def load_users():
    users = []
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                users.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return users


def save_user(user: dict):
    with open(USERS_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(user, ensure_ascii=False) + '\n')


def find_user_by_username(username: str):
    for u in load_users():
        if u.get('username') == username:
            return u
    return None


def load_stories():
    stories = []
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


def save_story_record(story: dict):
    with open(STORIES_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(story, ensure_ascii=False) + '\n')


def overwrite_all_stories(stories):
    with open(STORIES_FILE, 'w', encoding='utf-8') as f:
        for s in stories:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')


def get_next_story_id():
    stories = load_stories()
    if not stories:
        return 1
    return max(s.get('id', 0) for s in stories) + 1


@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('create_story'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('create_story'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            flash('用户名和密码不能为空。')
            return redirect(url_for('login'))

        user = find_user_by_username(username)
        if not user:
            flash('用户不存在。')
            return redirect(url_for('login'))

        if user.get('password') != hash_password(password):
            flash('密码错误。')
            return redirect(url_for('login'))

        session['username'] = username
        flash('登录成功！')
        return redirect(url_for('create_story'))

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('create_story'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()

        if not username or not password or not email:
            flash('所有字段都是必填的。')
            return redirect(url_for('register'))

        if find_user_by_username(username):
            flash('用户名已存在，请选择其他用户名。')
            return redirect(url_for('register'))

        hashed = hash_password(password)
        user = {
            'username': username,
            'password': hashed,
            'email': email,
            'created_at': int(time.time())
        }
        save_user(user)
        flash('注册成功！请登录。')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('已登出。')
    return redirect(url_for('login'))


@app.route('/create', methods=['GET'])
def create_story():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    edit_id = request.args.get('edit_id', type=int)
    edit_story = None
    stories = [s for s in load_stories() if s.get('username') == username]
    # Sort by id descending (most recent first)
    stories.sort(key=lambda s: s.get('id', 0), reverse=True)

    if edit_id:
        for s in stories:
            if s.get('id') == edit_id:
                edit_story = s
                break
        if not edit_story:
            flash('未找到要编辑的故事或没有权限编辑该故事。')

    return render_template('create_story.html', username=username, stories=stories, edit_story=edit_story)


@app.route('/save_story', methods=['POST'])
def save_story():
    if 'username' not in session:
        flash('请先登录。')
        return redirect(url_for('login'))

    username = session['username']
    title = request.form.get('title', '').strip()
    content = request.form.get('content', '').strip()
    story_id = request.form.get('story_id', '')
    if not title:
        flash('故事标题不能为空。')
        return redirect(url_for('create_story'))
    if not content:
        flash('故事内容不能为空。')
        return redirect(url_for('create_story'))

    if story_id:
        # Update existing story
        try:
            sid = int(story_id)
        except ValueError:
            flash('无效的故事ID。')
            return redirect(url_for('create_story'))

        stories = load_stories()
        updated = False
        for s in stories:
            if s.get('id') == sid and s.get('username') == username:
                s['title'] = title
                s['content'] = content
                s['updated_at'] = int(time.time())
                updated = True
                break
        if updated:
            overwrite_all_stories(stories)
            flash('故事已更新。')
        else:
            flash('未找到可更新的故事或没有权限。')
        return redirect(url_for('create_story'))
    else:
        # Create new story
        sid = get_next_story_id()
        story = {
            'id': sid,
            'username': username,
            'title': title,
            'content': content,
            'created_at': int(time.time()),
            'updated_at': int(time.time())
        }
        save_story_record(story)
        flash('故事已保存。')
        return redirect(url_for('create_story'))


@app.template_filter('ctime')
def format_ctime(ts):
    try:
        return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ts))
    except Exception:
        return ''


if __name__ == '__main__':
    app.run(debug=True)