from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey_ecofriendlylivingtips'

# Data file paths
DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.txt')
TIPS_FILE = os.path.join(DATA_DIR, 'tips.txt')
RESOURCES_FILE = os.path.join(DATA_DIR, 'resources.txt')
FORUM_FILE = os.path.join(DATA_DIR, 'forum.txt')
CONTACTS_FILE = os.path.join(DATA_DIR, 'contacts.txt')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Helper functions for users
def read_users():
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # username|password|email|full_name
            parts = line.split('|')
            if len(parts) >= 4:
                username, password, email, full_name = parts[:4]
                users[username] = {
                    'username': username,
                    'password': password,
                    'email': email,
                    'full_name': full_name
                }
    return users

def write_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        for u in users.values():
            line = f"{u['username']}|{u['password']}|{u['email']}|{u['full_name']}\n"
            f.write(line)

def create_user(username, password, email, full_name):
    users = read_users()
    if username in users:
        return False
    users[username] = {
        'username': username,
        'password': password,
        'email': email,
        'full_name': full_name
    }
    write_users(users)
    return True

# Generic helpers for other text files (simple pipe-separated entries)
def read_entries(file_path, expected_fields):
    entries = []
    if not os.path.exists(file_path):
        return entries
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split('|')
            # pad parts if missing
            while len(parts) < expected_fields:
                parts.append('')
            entries.append(parts)
    return entries

def append_entry(file_path, parts):
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write('|'.join(parts) + '\n')

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        users = read_users()
        user = users.get(username)
        if user and user['password'] == password:
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password', 'danger')
            return render_template('login.html')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return render_template('register.html')
        success = create_user(username, password, email, full_name)
        if success:
            flash('Account created. Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username already exists.', 'danger')
            return render_template('register.html')
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    users = read_users()
    user = users.get(session['username'])
    return render_template('index.html', user=user)

# Tips
@app.route('/tips', methods=['GET', 'POST'])
@login_required
def tips():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        if title and content:
            ts = datetime.utcnow().isoformat()
            # id|author|title|content|timestamp
            entries = read_entries(TIPS_FILE, 5)
            next_id = str(len(entries) + 1)
            append_entry(TIPS_FILE, [next_id, session['username'], title, content, ts])
            flash('Tip submitted!', 'success')
            return redirect(url_for('tips'))
        else:
            flash('Title and content are required.', 'danger')
    entries = read_entries(TIPS_FILE, 5)
    # convert to dict list
    tips_list = []
    for parts in entries:
        tips_list.append({
            'id': parts[0],
            'author': parts[1],
            'title': parts[2],
            'content': parts[3],
            'timestamp': parts[4]
        })
    return render_template('tips.html', tips=tips_list)

# Resources
@app.route('/resources', methods=['GET', 'POST'])
@login_required
def resources():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        url_field = request.form.get('url', '').strip()
        description = request.form.get('description', '').strip()
        if title and url_field:
            ts = datetime.utcnow().isoformat()
            entries = read_entries(RESOURCES_FILE, 6)
            next_id = str(len(entries) + 1)
            # id|submitter|title|url|description|timestamp
            append_entry(RESOURCES_FILE, [next_id, session['username'], title, url_field, description, ts])
            flash('Resource added!', 'success')
            return redirect(url_for('resources'))
        else:
            flash('Title and URL are required.', 'danger')
    entries = read_entries(RESOURCES_FILE, 6)
    resources_list = []
    for parts in entries:
        resources_list.append({
            'id': parts[0],
            'submitter': parts[1],
            'title': parts[2],
            'url': parts[3],
            'description': parts[4],
            'timestamp': parts[5]
        })
    return render_template('resources.html', resources=resources_list)

# Forum
@app.route('/forum', methods=['GET', 'POST'])
@login_required
def forum():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        if title and content:
            ts = datetime.utcnow().isoformat()
            entries = read_entries(FORUM_FILE, 5)
            next_id = str(len(entries) + 1)
            # id|author|title|content|timestamp
            append_entry(FORUM_FILE, [next_id, session['username'], title, content, ts])
            flash('Post created!', 'success')
            return redirect(url_for('forum'))
        else:
            flash('Title and content required.', 'danger')
    entries = read_entries(FORUM_FILE, 5)
    posts = []
    for parts in entries:
        posts.append({
            'id': parts[0],
            'author': parts[1],
            'title': parts[2],
            'content': parts[3],
            'timestamp': parts[4]
        })
    return render_template('forum.html', posts=posts)

# Profile
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    users = read_users()
    user = users.get(session['username'])
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        password = request.form.get('password', '')
        # update fields
        if email:
            user['email'] = email
        if full_name:
            user['full_name'] = full_name
        if password:
            user['password'] = password
        users[session['username']] = user
        write_users(users)
        flash('Profile updated.', 'success')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user)

# Contact
@app.route('/contact', methods=['GET', 'POST'])
@login_required
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        if name and email and message:
            ts = datetime.utcnow().isoformat()
            entries = read_entries(CONTACTS_FILE, 5)
            next_id = str(len(entries) + 1)
            # id|name|email|message|timestamp
            append_entry(CONTACTS_FILE, [next_id, name, email, message, ts])
            flash('Message sent. Support will contact you soon.', 'success')
            return redirect(url_for('contact'))
        else:
            flash('All fields required.', 'danger')
    return render_template('contact.html')

# Run the app
if __name__ == '__main__':
    # Ensure data files exist (create if missing)
    for fp in [USERS_FILE, TIPS_FILE, RESOURCES_FILE, FORUM_FILE, CONTACTS_FILE]:
        if not os.path.exists(fp):
            open(fp, 'a', encoding='utf-8').close()
    app.run(debug=True)