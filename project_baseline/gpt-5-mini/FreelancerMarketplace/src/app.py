from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import json

app = Flask(__name__)
app.secret_key = 'dev_secret_key_change_me'

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, 'data')
USERS_FILE = os.path.join(DATA_DIR, 'users.txt')
FREELANCERS_FILE = os.path.join(DATA_DIR, 'freelancers.txt')
PROJECTS_FILE = os.path.join(DATA_DIR, 'projects.txt')


# Utility functions for data handling
def load_json_list(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
        except Exception:
            return []


def save_json_list(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_users():
    return load_json_list(USERS_FILE)


def save_users(users):
    save_json_list(USERS_FILE, users)


def load_freelancers():
    return load_json_list(FREELANCERS_FILE)


def save_freelancers(freelancers):
    save_json_list(FREELANCERS_FILE, freelancers)


def load_projects():
    return load_json_list(PROJECTS_FILE)


def save_projects(projects):
    save_json_list(PROJECTS_FILE, projects)


# Helpers
def find_user_by_username(username):
    users = load_users()
    for u in users:
        if u.get('username') == username:
            return u
    return None


def get_next_id(items):
    if not items:
        return 1
    ids = [int(i.get('id', 0)) for i in items if str(i.get('id', '')).isdigit()]
    return max(ids, default=0) + 1


# Routes
@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = find_user_by_username(username)
        if user and user.get('password') == password:
            session['username'] = username
            flash('登录成功！', 'success')
            return redirect(url_for('home'))
        else:
            flash('用户名或密码错误。', 'danger')
            return render_template('login.html')
    else:
        return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('已登出。', 'info')
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        email = request.form.get('email', '').strip()
        if not username or not password:
            flash('用户名和密码不能为空。', 'danger')
            return render_template('register.html')
        if find_user_by_username(username):
            flash('用户名已存在，请选择其他用户名。', 'danger')
            return render_template('register.html')
        users = load_users()
        new_user = {
            'id': get_next_id(users),
            'username': username,
            'password': password,
            'email': email
        }
        users.append(new_user)
        save_users(users)
        flash('注册成功，请登录。', 'success')
        return redirect(url_for('login'))
    else:
        return render_template('register.html')


@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'username' not in session:
        return redirect(url_for('login'))

    query = request.args.get('q', '').strip()
    freelancers = load_freelancers()
    results = freelancers
    if query:
        q = query.lower()
        results = [f for f in freelancers if q in f.get('name', '').lower()]
    return render_template('home.html', username=session.get('username'), freelancers=results, query=query)


@app.route('/freelancer/<int:fid>')
def freelancer_detail(fid):
    if 'username' not in session:
        return redirect(url_for('login'))
    freelancers = load_freelancers()
    freelancer = None
    for f in freelancers:
        try:
            if int(f.get('id')) == fid:
                freelancer = f
                break
        except Exception:
            continue
    if not freelancer:
        flash('未找到该自由职业者。', 'danger')
        return redirect(url_for('home'))
    return render_template('freelancer.html', freelancer=freelancer)


@app.route('/projects', methods=['GET', 'POST'])
def projects():
    if 'username' not in session:
        return redirect(url_for('login'))
    projects = load_projects()
    freelancers = load_freelancers()
    # Handle project creation via POST
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        freelancer_id = request.form.get('freelancer_id')
        if not name or not freelancer_id:
            flash('项目名称和指派的自由职业者不能为空。', 'danger')
            return redirect(url_for('projects'))
        try:
            freelancer_id = int(freelancer_id)
        except:
            flash('无效的自由职业者选择。', 'danger')
            return redirect(url_for('projects'))
        new_project = {
            'id': get_next_id(projects),
            'name': name,
            'description': description,
            'freelancer_id': freelancer_id,
            'owner': session.get('username')
        }
        projects.append(new_project)
        save_projects(projects)
        flash('项目创建成功。', 'success')
        return redirect(url_for('projects'))
    # GET -> list
    # Attach freelancer names
    f_map = {int(f.get('id')): f.get('name') for f in freelancers if str(f.get('id')).isdigit()}
    for p in projects:
        try:
            pid = int(p.get('freelancer_id'))
            p['freelancer_name'] = f_map.get(pid, '已删除的自由职业者')
        except Exception:
            p['freelancer_name'] = '未知'
    return render_template('projects.html', projects=projects, freelancers=freelancers)


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session.get('username')
    users = load_users()
    user = find_user_by_username(username)
    if not user:
        flash('未找到用户信息。', 'danger')
        return redirect(url_for('logout'))
    if request.method == 'POST':
        new_username = request.form.get('username', '').strip()
        new_email = request.form.get('email', '').strip()
        if not new_username:
            flash('用户名不能为空。', 'danger')
            return render_template('profile.html', user=user)
        # If changing username, ensure not taken by others
        if new_username != username:
            if find_user_by_username(new_username):
                flash('用户名已存在，无法使用。', 'danger')
                return render_template('profile.html', user=user)
        # Update user record
        for u in users:
            if u.get('username') == username:
                u['username'] = new_username
                u['email'] = new_email
                break
        save_users(users)
        # Update projects owner username if changed
        if new_username != username:
            projects = load_projects()
            changed = False
            for p in projects:
                if p.get('owner') == username:
                    p['owner'] = new_username
                    changed = True
            if changed:
                save_projects(projects)
            session['username'] = new_username
        flash('更新成功！', 'success')
        return render_template('profile.html', user=find_user_by_username(new_username))
    else:
        return render_template('profile.html', user=user)


if __name__ == '__main__':
    # Ensure data directory and files exist
    os.makedirs(DATA_DIR, exist_ok=True)
    # If files missing, create with initial test data
    if not os.path.exists(USERS_FILE):
        initial_users = [
            {"id": 1, "username": "alice", "password": "alice123", "email": "alice@example.com"},
            {"id": 2, "username": "bob", "password": "bob123", "email": "bob@example.com"},
            {"id": 3, "username": "charlie", "password": "charlie123", "email": "charlie@example.com"}
        ]
        save_users(initial_users)
    if not os.path.exists(FREELANCERS_FILE):
        initial_freelancers = [
            {"id": 1, "name": "Liam Johnson", "email": "liam.j@example.com", "skills": "Python, Flask", "bio": "Full-stack developer with 5 years experience."},
            {"id": 2, "name": "Emma Williams", "email": "emma.w@example.com", "skills": "Design, UX", "bio": "UI/UX designer creating beautiful interfaces."},
            {"id": 3, "name": "Noah Brown", "email": "noah.b@example.com", "skills": "Data Analysis, SQL", "bio": "Data analyst focusing on actionable insights."}
        ]
        save_freelancers(initial_freelancers)
    if not os.path.exists(PROJECTS_FILE):
        initial_projects = [
            {"id": 1, "name": "Website Redesign", "description": "Redesign company website for better conversion.", "freelancer_id": 2, "owner": "alice"},
            {"id": 2, "name": "Data Pipeline", "description": "Build ETL pipeline for sales data.", "freelancer_id": 3, "owner": "bob"}
        ]
        save_projects(initial_projects)

    app.run(host='0.0.0.0', port=5000, debug=True)