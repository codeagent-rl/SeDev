from flask import Flask, render_template, request, redirect, url_for, session
import datetime
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # In a real app, use a strong, randomly generated key

USERS_FILE = 'users.txt'
ENTRIES_FILE = 'entries.txt'

def load_users():
    users = {}
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            for line in f:
                username, password = line.strip().split(',')
                users[username] = password
    return users

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        for username, password in users.items():
            f.write(f"{username},{password}\n")

def load_entries(username):
    user_entries = []
    if os.path.exists(ENTRIES_FILE):
        with open(ENTRIES_FILE, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 4 and parts[0] == username:
                    user_entries.append({
                        'username': parts[0],
                        'timestamp': parts[1],
                        'title': parts[2],
                        'content': parts[3]
                    })
    # Sort entries by timestamp in descending order
    user_entries.sort(key=lambda x: x['timestamp'], reverse=True)
    return user_entries

def save_entry(username, title, content):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(ENTRIES_FILE, 'a') as f:
        f.write(f"{username}|{timestamp}|{title}|{content}\n")

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', message='Invalid username or password')
    return render_template('login.html', message='')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users:
            return render_template('register.html', message='Username already exists')
        else:
            users[username] = password
            save_users(users)
            session['username'] = username
            return redirect(url_for('dashboard'))
    return render_template('register.html', message='')

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    entries = load_entries(username)
    return render_template('dashboard.html', username=username, entries=entries)

@app.route('/new_entry', methods=['GET', 'POST'])
def new_entry():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        if title and content:
            save_entry(session['username'], title, content)
            return redirect(url_for('dashboard'))
        else:
            return render_template('new_entry.html', message='Title and content cannot be empty.')
    return render_template('new_entry.html', message='')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    # Ensure data files exist when the app starts
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f:
            pass # Create an empty file
    if not os.path.exists(ENTRIES_FILE):
        with open(ENTRIES_FILE, 'w') as f:
            pass # Create an empty file
    app.run(debug=True)
