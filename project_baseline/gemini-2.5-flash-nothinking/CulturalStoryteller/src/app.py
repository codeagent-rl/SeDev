from flask import Flask, render_template, request, redirect, url_for, session, flash
from src.models import DataManager, User, Story

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = 'supersecretkey' # Replace with a strong, random key in production
data_manager = DataManager()

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            flash('You need to be logged in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__ # Important for Flask endpoint routing
    return wrapper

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
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash('Username and password cannot be empty.', 'error')
            return render_template('register.html')

        if data_manager.find_user_by_username(username):
            flash('Username already exists. Please choose a different one.', 'error')
        else:
            new_user = User(username, password)
            data_manager.add_user(new_user)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = data_manager.find_user_by_username(username)

        if user and user.password == password:
            session['username'] = user.username
            flash(f'Welcome, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    query = request.args.get('query', '').strip().lower()
    all_stories = data_manager.get_stories()
    
    if query:
        filtered_stories = []
        for story in all_stories:
            if (query in story.title.lower() or
                query in story.culture.lower() or
                query in story.category.lower() or
                query in story.excerpt.lower()):
                filtered_stories.append(story)
        stories_to_display = filtered_stories
    else:
        stories_to_display = all_stories

    return render_template('dashboard.html', stories=stories_to_display)

@app.route('/story/<int:story_id>')
@login_required
def story_details(story_id):
    story = data_manager.get_story_by_id(story_id)
    if not story:
        flash('Story not found.', 'error')
        return redirect(url_for('dashboard'))
    return render_template('story_details.html', story=story)

@app.route('/bookmarks')
@login_required
def bookmarks():
    username = session['username']
    bookmarked_stories = data_manager.get_bookmarks(username)
    return render_template('bookmarks.html', bookmarks=bookmarked_stories)

@app.route('/bookmark/add/<int:story_id>', methods=['POST'])
@login_required
def add_bookmark(story_id):
    username = session['username']
    story = data_manager.get_story_by_id(story_id)
    if not story:
        flash('Story not found.', 'error')
    else:
        if data_manager.add_bookmark(username, story_id):
            flash(f'"{story.title}" added to your bookmarks.', 'success')
        else:
            flash(f'"{story.title}" is already in your bookmarks.', 'info')
    return redirect(url_for('story_details', story_id=story_id))

@app.route('/bookmark/remove/<int:story_id>', methods=['POST'])
@login_required
def remove_bookmark(story_id):
    username = session['username']
    story = data_manager.get_story_by_id(story_id)
    if not story:
        flash('Story not found.', 'error')
    else:
        if data_manager.remove_bookmark(username, story_id):
            flash(f'"{story.title}" removed from your bookmarks.', 'success')
        else:
            flash(f'"{story.title}" was not found in your bookmarks.', 'info')
    return redirect(url_for('bookmarks'))

if __name__ == '__main__':
    app.run(debug=True)