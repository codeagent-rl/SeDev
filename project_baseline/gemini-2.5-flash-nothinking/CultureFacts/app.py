from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

# --- Data Storage ---
USERS_FILE = 'data/users.txt'
CULTURES_FILE = 'data/cultures.txt'
BOOKMARKS_FILE = 'data/bookmarks.txt'

# --- Helper Functions for Data Storage ---

def load_users():
    users = {}
    try:
        with open(USERS_FILE, 'r') as f:
            for line in f:
                username, password = line.strip().split(',')
                users[username] = password
    except FileNotFoundError:
        pass
    return users

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        for username, password in users.items():
            f.write(f"{username},{password}\n")

def load_cultures():
    cultures = []
    try:
        with open(CULTURES_FILE, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                culture = {
                    'id': parts[0],
                    'name': parts[1],
                    'thumbnail': parts[2],
                    'description': parts[3],
                    'history': parts[4],
                    'traditions': parts[5],
                    'unique_aspects': parts[6],
                    'facts': parts[7].split(';') if parts[7] else []
                }
                cultures.append(culture)
    except FileNotFoundError:
        pass
    return cultures

def load_bookmarks():
    bookmarks = {}
    try:
        with open(BOOKMARKS_FILE, 'r') as f:
            for line in f:
                username, culture_id = line.strip().split(',')
                if username not in bookmarks:
                    bookmarks[username] = []
                bookmarks[username].append(culture_id)
    except FileNotFoundError:
        pass
    return bookmarks

def save_bookmarks(bookmarks):
    with open(BOOKMARKS_FILE, 'w') as f:
        for username, culture_ids in bookmarks.items():
            for culture_id in culture_ids:
                f.write(f"{username},{culture_id}\n")

# --- Routes ---

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users:
            return render_template('register.html', error='Username already exists.')
        users[username] = password
        save_users(users)
        return redirect(url_for('login', message='Registration successful! Please log in.'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        return render_template('login.html', error='Invalid username or password.')
    return render_template('login.html', message=request.args.get('message'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    cultures = load_cultures()
    search_query = request.args.get('search', '').lower()
    if search_query:
        filtered_cultures = [
            c for c in cultures
            if search_query in c['name'].lower() or
               search_query in c['description'].lower() or
               any(search_query in fact.lower() for fact in c['facts'])
        ]
    else:
        filtered_cultures = cultures
    return render_template('dashboard.html', username=session['username'], cultures=filtered_cultures, search_query=search_query)

@app.route('/culture/<culture_id>')
def culture_details(culture_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    cultures = load_cultures()
    culture = next((c for c in cultures if c['id'] == culture_id), None)
    if not culture:
        return "Culture not found", 404
    
    bookmarks = load_bookmarks()
    is_bookmarked = culture_id in bookmarks.get(session['username'], [])
    
    return render_template('culture_details.html', culture=culture, is_bookmarked=is_bookmarked)

@app.route('/bookmark/<culture_id>', methods=['POST'])
def bookmark_culture(culture_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    bookmarks = load_bookmarks()
    
    if username not in bookmarks:
        bookmarks[username] = []
    
    if culture_id not in bookmarks[username]:
        bookmarks[username].append(culture_id)
        save_bookmarks(bookmarks)
        message = 'Culture fact bookmarked!'
    else:
        message = 'Culture fact already bookmarked.'
    
    return redirect(url_for('culture_details', culture_id=culture_id, message=message))

@app.route('/unbookmark/<culture_id>', methods=['POST'])
def unbookmark_culture(culture_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    bookmarks = load_bookmarks()
    
    if username in bookmarks and culture_id in bookmarks[username]:
        bookmarks[username].remove(culture_id)
        save_bookmarks(bookmarks)
        message = 'Culture fact unbookmarked.'
    else:
        message = 'Culture fact not found in bookmarks.'
    
    return redirect(url_for('culture_details', culture_id=culture_id, message=message))


@app.route('/bookmarks')
def bookmarks_page():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    all_cultures = load_cultures()
    user_bookmarks = load_bookmarks().get(username, [])
    
    bookmarked_cultures = [c for c in all_cultures if c['id'] in user_bookmarks]
    
    return render_template('bookmarks.html', username=username, bookmarked_cultures=bookmarked_cultures)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login', message='You have been logged out.'))

if __name__ == '__main__':
    app.run(debug=True)