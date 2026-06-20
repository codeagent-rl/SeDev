from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json

app = Flask(__name__)
app.secret_key = 'replace-this-with-a-secret-key'

DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.txt')
CULTURES_FILE = os.path.join(DATA_DIR, 'cultures.txt')
BOOKMARKS_FILE = os.path.join(DATA_DIR, 'bookmarks.txt')


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, indent=2, ensure_ascii=False)
    if not os.path.exists(CULTURES_FILE):
        # create some initial cultures
        initial = [
            {
                "id": 1,
                        "name": "Japan",
                        "short": "Land of the Rising Sun",
                        "description": "Japan is an island country in East Asia known for its mix of traditional and modern culture.",
                        "history": "Japan has a long history from the Jomon period through samurai eras to modern industrialization.",
                        "traditions": "Tea ceremony (chanoyu), kimono wearing, hanami (cherry blossom viewing).",
                        "unique_aspects": "Shinto and Buddhist influences, etiquette and seasonal festivals.",
                        "facts": [
                            "Japanese bowing is an important part of greeting and etiquette.",
                            "Sushi originated as a method of preserving fish with fermented rice.",
                            "Japan has more than 6,800 islands, but the main ones are Honshu, Hokkaido, Kyushu and Shikoku."
                        ]
                    },
                    {
                        "id": 2,
                        "name": "Mexico",
                        "short": "Land of Diversity",
                        "description": "Mexico is a country in the southern portion of North America with rich cultural heritage.",
                        "history": "Home to ancient civilizations like the Maya and Aztec, later influenced by Spanish colonialism.",
                        "traditions": "Dia de los Muertos, vibrant folk dances, and mariachi music.",
                        "unique_aspects": "Fusion cuisine blending Indigenous and Spanish influences.",
                        "facts": [
                            "Mexico introduced chocolate and corn (maize) to the world.",
                            "Day of the Dead is a celebration of ancestors and isn't meant to be morbid.",
                            "Mexican cuisine is recognized by UNESCO as an Intangible Cultural Heritage."
                        ]
                    },
                    {
                        "id": 3,
                        "name": "Ghana",
                        "short": "Gateway to West Africa",
                        "description": "Ghana is a West African nation with diverse ethnic groups and deep cultural traditions.",
                        "history": "Known for ancient kingdoms and later as a vital region in trans-Saharan trade.",
                        "traditions": "Kente cloth weaving, drumming and dance ceremonies.",
                        "unique_aspects": "Strong traditions of storytelling and folklore.",
                        "facts": [
                            "Kente cloth is highly symbolic; colors and patterns convey meaning.",
                            "Ghana has a rich oral history tradition with storytellers known as 'griots'.",
                            "Community festivals often involve elaborate rites, food and music."
                        ]
                    }
        ]
        with open(CULTURES_FILE, 'w', encoding='utf-8') as f:
            json.dump(initial, f, indent=2, ensure_ascii=False)
    if not os.path.exists(BOOKMARKS_FILE):
        with open(BOOKMARKS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, indent=2, ensure_ascii=False)


def load_users():
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_cultures():
    with open(CULTURES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_bookmarks():
    with open(BOOKMARKS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_bookmarks(bm):
    with open(BOOKMARKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(bm, f, indent=2, ensure_ascii=False)


def get_culture_by_id(culture_id):
    cultures = load_cultures()
    for c in cultures:
        if c.get('id') == culture_id:
            return c
    return None


@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return render_template('register.html')
        users = load_users()
        if username in users:
            flash('Username already exists.', 'danger')
            return render_template('register.html')
        users[username] = generate_password_hash(password)
        save_users(users)
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        users = load_users()
        if username not in users or not check_password_hash(users.get(username, ''), password):
            flash('Invalid username or password.', 'danger')
            return render_template('login.html')
        session['username'] = username
        flash(f'Welcome, {username}!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    q = request.args.get('q', '').strip().lower()
    cultures = load_cultures()
    results = []
    if q:
        for c in cultures:
            # search in name, description, facts, history, traditions
            text = ' '.join([
                c.get('name', ''),
                c.get('description', ''),
                c.get('history', ''),
                c.get('traditions', ''),
                ' '.join(c.get('facts', []))
            ]).lower()
            if q in text:
                results.append(c)
    else:
        results = cultures
    return render_template('dashboard.html', cultures=results, query=q)


@app.route('/culture/<int:culture_id>', methods=['GET'])
def culture_detail(culture_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    culture = get_culture_by_id(culture_id)
    if not culture:
        flash('Culture not found.', 'danger')
        return redirect(url_for('dashboard'))
    return render_template('culture_detail.html', culture=culture)


@app.route('/bookmark', methods=['POST'])
def bookmark():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    try:
        culture_id = int(request.form.get('culture_id'))
        fact_index = int(request.form.get('fact_index'))
    except (TypeError, ValueError):
        flash('Invalid bookmark request.', 'danger')
        return redirect(url_for('dashboard'))

    culture = get_culture_by_id(culture_id)
    if not culture:
        flash('Culture not found.', 'danger')
        return redirect(url_for('dashboard'))
    facts = culture.get('facts', [])
    if fact_index < 0 or fact_index >= len(facts):
        flash('Fact not found.', 'danger')
        return redirect(url_for('culture_detail', culture_id=culture_id))

    bookmarks = load_bookmarks()
    user_bm = bookmarks.get(username, [])
    # avoid duplicates
    entry = {'culture_id': culture_id, 'fact_index': fact_index}
    if entry in user_bm:
        flash('Already bookmarked.', 'info')
        return redirect(url_for('culture_detail', culture_id=culture_id))
    user_bm.append(entry)
    bookmarks[username] = user_bm
    save_bookmarks(bookmarks)
    flash('Bookmarked successfully.', 'success')
    return redirect(url_for('culture_detail', culture_id=culture_id))


@app.route('/bookmarks', methods=['GET', 'POST'])
def bookmarks_view():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    bookmarks = load_bookmarks()
    users_bm = bookmarks.get(username, [])
    # Build view items with culture and fact text
    items = []
    for i, entry in enumerate(users_bm):
        culture = get_culture_by_id(entry.get('culture_id'))
        if not culture:
            continue
        fact_index = entry.get('fact_index')
        fact_text = ''
        if isinstance(fact_index, int) and 0 <= fact_index < len(culture.get('facts', [])):
            fact_text = culture['facts'][fact_index]
        items.append({
            'idx': i,
            'culture_id': culture['id'],
            'culture_name': culture['name'],
            'fact_index': fact_index,
            'fact_text': fact_text
        })
    if request.method == 'POST':
        # handle delete bookmark
        try:
            remove_idx = int(request.form.get('remove_idx'))
        except (TypeError, ValueError):
            flash('Invalid request.', 'danger')
            return redirect(url_for('bookmarks_view'))
        if 0 <= remove_idx < len(users_bm):
            users_bm.pop(remove_idx)
            bookmarks[username] = users_bm
            save_bookmarks(bookmarks)
            flash('Bookmark removed.', 'success')
        else:
            flash('Bookmark not found.', 'danger')
        return redirect(url_for('bookmarks_view'))
    return render_template('bookmarks.html', items=items)


if __name__ == '__main__':
    ensure_data_files()
    app.run(debug=True)