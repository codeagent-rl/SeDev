from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # In a real application, use a strong, randomly generated key

# --- Data Storage Functions ---

def load_users():
    """Loads user data from users.txt."""
    users = {}
    try:
        with open('data/users.txt', 'r') as f:
            for line in f:
                username, password = line.strip().split(',')
                users[username] = {'password': password}
    except FileNotFoundError:
        pass
    return users

def save_users(users):
    """Saves user data to users.txt."""
    with open('data/users.txt', 'w') as f:
        for username, data in users.items():
            f.write(f"{username},{data['password']}\n")

def load_stories():
    """Loads story data from stories.txt."""
    stories = []
    try:
        with open('data/stories.txt', 'r') as f:
            for line in f:
                parts = line.strip().split('|||') # Use a distinct separator
                if len(parts) == 5:
                    story_id, title, culture, category, content = parts
                    stories.append({
                        'id': story_id,
                        'title': title,
                        'culture': culture,
                        'category': category,
                        'content': content
                    })
    except FileNotFoundError:
        pass
    return stories

def load_bookmarks(username):
    """Loads bookmarked story IDs for a specific user."""
    bookmarks = []
    try:
        with open(f'data/bookmarks_{username}.txt', 'r') as f:
            for line in f:
                bookmarks.append(line.strip())
    except FileNotFoundError:
        pass
    return bookmarks

def save_bookmark(username, story_id):
    """Saves a bookmark for a specific user."""
    with open(f'data/bookmarks_{username}.txt', 'a') as f:
        f.write(f"{story_id}\n")

def remove_bookmark(username, story_id):
    """Removes a bookmark for a specific user."""
    bookmarks = load_bookmarks(username)
    if story_id in bookmarks:
        bookmarks.remove(story_id)
    with open(f'data/bookmarks_{username}.txt', 'w') as f:
        for bookmark_id in bookmarks:
            f.write(f"{bookmark_id}\n")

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
        users[username] = {'password': password}
        save_users(users)
        return redirect(url_for('login', message='Registration successful! Please log in.'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username]['password'] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password.')
    message = request.args.get('message')
    return render_template('login.html', message=message)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login', message='You have been logged out.'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    stories = load_stories()
    
    # Filtering and searching logic
    search_query = request.args.get('search', '').lower()
    culture_filter = request.args.get('culture', '').lower()
    category_filter = request.args.get('category', '').lower()

    filtered_stories = []
    for story in stories:
        match_search = not search_query or \
                       search_query in story['title'].lower() or \
                       search_query in story['content'].lower()
        match_culture = not culture_filter or \
                        culture_filter == story['culture'].lower()
        match_category = not category_filter or \
                         category_filter == story['category'].lower()
        
        if match_search and match_culture and match_category:
            filtered_stories.append(story)
            
    # Get unique cultures and categories for filter dropdowns
    cultures = sorted(list(set(story['culture'] for story in stories)))
    categories = sorted(list(set(story['category'] for story in stories)))

    return render_template('dashboard.html', 
                           username=session['username'], 
                           stories=filtered_stories,
                           cultures=cultures,
                           categories=categories,
                           selected_culture=culture_filter,
                           selected_category=category_filter,
                           search_query=search_query)

@app.route('/story/<story_id>')
def story_details(story_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    stories = load_stories()
    story = next((s for s in stories if s['id'] == story_id), None)
    
    if not story:
        return "Story not found", 404
    
    username = session['username']
    user_bookmarks = load_bookmarks(username)
    is_bookmarked = story_id in user_bookmarks

    return render_template('story_details.html', story=story, is_bookmarked=is_bookmarked)

@app.route('/bookmark/<story_id>', methods=['POST'])
def add_to_bookmarks(story_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    save_bookmark(username, story_id)
    return redirect(url_for('story_details', story_id=story_id))

@app.route('/unbookmark/<story_id>', methods=['POST'])
def remove_from_bookmarks(story_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    remove_bookmark(username, story_id)
    return redirect(url_for('story_details', story_id=story_id))

@app.route('/bookmarks')
def bookmarks():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    bookmarked_story_ids = load_bookmarks(username)
    all_stories = load_stories()
    
    bookmarked_stories = [story for story in all_stories if story['id'] in bookmarked_story_ids]
    
    return render_template('bookmarks.html', username=username, bookmarked_stories=bookmarked_stories)

if __name__ == '__main__':
    # Ensure data directory exists
    import os
    os.makedirs('data', exist_ok=True)
    app.run(debug=True)