from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # Replace with a strong secret key

# File paths for data storage
USERS_FILE = 'users.txt'
TIPS_FILE = 'tips.txt'
RESOURCES_FILE = 'resources.txt'
FORUM_TOPICS_FILE = 'forum.txt'
FORUM_POSTS_FILE = 'forum_posts.txt'

# --- Helper functions for data handling ---
def read_data(filename):
    """Reads data from a text file and returns a list of dictionaries."""
    if not os.path.exists(filename):
        return []
    with open(filename, 'r') as f:
        lines = f.readlines()
    if not lines:
        return []
    
    headers = lines[0].strip().split('|')
    data = []
    for line in lines[1:]:
        values = line.strip().split('|')
        if len(values) == len(headers):
            data.append(dict(zip(headers, values)))
    return data

def write_data(filename, data):
    """Writes a list of dictionaries to a text file."""
    if not data:
        with open(filename, 'w') as f:
            pass # Create empty file if no data
        return

    headers = list(data[0].keys())
    with open(filename, 'w') as f:
        f.write('|'.join(headers) + '\n')
        for item in data:
            f.write('|'.join(item[header] for header in headers) + '\n')

def append_data(filename, new_item):
    """Appends a new item (dictionary) to a text file."""
    current_data = read_data(filename)
    if not current_data: # If file is empty, write headers first
        headers = list(new_item.keys())
        with open(filename, 'w') as f:
            f.write('|'.join(headers) + '\n')
            f.write('|'.join(new_item[header] for header in headers) + '\n')
    else:
        with open(filename, 'a') as f:
            f.write('|'.join(new_item[header] for header in current_data[0].keys()) + '\n')

# --- Routes ---
@app.route('/')
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return redirect(url_for('home'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = read_data(USERS_FILE)
        
        user_found = False
        for user in users:
            if user['username'] == username and user['password'] == password:
                session['logged_in'] = True
                session['username'] = username
                session['email'] = user['email']
                flash('Logged in successfully!', 'success')
                user_found = True
                return redirect(url_for('home'))
        
        if not user_found:
            flash('Invalid username or password', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        bio = request.form.get('bio', '')

        users = read_data(USERS_FILE)
        if any(user['username'] == username for user in users):
            flash('Username already exists. Please choose a different one.', 'error')
        else:
            new_user = {'username': username, 'password': password, 'email': email, 'bio': bio}
            append_data(USERS_FILE, new_user)
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    session.pop('email', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/home')
def home():
    if not session.get('logged_in'):
        flash('Please log in to access this page.', 'error')
        return redirect(url_for('login'))
    return render_template('home.html')

@app.route('/tips', methods=['GET', 'POST'])
def tips():
    if not session.get('logged_in'):
        flash('Please log in to view or submit tips.', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = session['username']
        new_tip = {'title': title, 'content': content, 'author': author}
        append_data(TIPS_FILE, new_tip)
        flash('Tip submitted successfully!', 'success')
        return redirect(url_for('tips'))
    
    all_tips = read_data(TIPS_FILE)
    return render_template('tips.html', tips=all_tips)

@app.route('/resources', methods=['GET', 'POST'])
def resources():
    if not session.get('logged_in'):
        flash('Please log in to view or add resources.', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        url = request.form['url']
        description = request.form['description']
        author = session['username']
        new_resource = {'title': title, 'url': url, 'description': description, 'author': author}
        append_data(RESOURCES_FILE, new_resource)
        flash('Resource added successfully!', 'success')
        return redirect(url_for('resources'))
    
    all_resources = read_data(RESOURCES_FILE)
    return render_template('resources.html', resources=all_resources)

@app.route('/forum', methods=['GET', 'POST'])
def forum():
    if not session.get('logged_in'):
        flash('Please log in to view or participate in the forum.', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = session['username']

        topics = read_data(FORUM_TOPICS_FILE)
        next_topic_id = 1
        if topics:
            next_topic_id = max(int(t['topic_id']) for t in topics) + 1
        
        new_topic = {'topic_id': str(next_topic_id), 'title': title, 'author': author, 'content': content}
        append_data(FORUM_TOPICS_FILE, new_topic)

        # Also add the first post to forum_posts
        new_post = {'topic_id': str(next_topic_id), 'post_id': '1', 'author': author, 'content': content}
        append_data(FORUM_POSTS_FILE, new_post)

        flash('New topic started successfully!', 'success')
        return redirect(url_for('view_topic', topic_id=next_topic_id))
    
    all_topics = read_data(FORUM_TOPICS_FILE)
    return render_template('forum.html', topics=all_topics)

@app.route('/forum/topic/<int:topic_id>', methods=['GET', 'POST'])
def view_topic(topic_id):
    if not session.get('logged_in'):
        flash('Please log in to view or participate in the forum.', 'error')
        return redirect(url_for('login'))

    topics = read_data(FORUM_TOPICS_FILE)
    topic = next((t for t in topics if int(t['topic_id']) == topic_id), None)

    if not topic:
        flash('Topic not found.', 'error')
        return redirect(url_for('forum'))

    all_posts = read_data(FORUM_POSTS_FILE)
    topic_posts = [p for p in all_posts if int(p['topic_id']) == topic_id]

    if request.method == 'POST':
        content = request.form['content']
        author = session['username']

        next_post_id = 1
        if topic_posts:
            next_post_id = max(int(p['post_id']) for p in topic_posts) + 1
        
        new_post = {'topic_id': str(topic_id), 'post_id': str(next_post_id), 'author': author, 'content': content}
        append_data(FORUM_POSTS_FILE, new_post)
        flash('Your post has been added!', 'success')
        return redirect(url_for('view_topic', topic_id=topic_id))

    return render_template('view_topic.html', topic=topic, posts=topic_posts)


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if not session.get('logged_in'):
        flash('Please log in to view your profile.', 'error')
        return redirect(url_for('login'))

    users = read_data(USERS_FILE)
    current_user = next((u for u in users if u['username'] == session['username']), None)

    if request.method == 'POST':
        if current_user:
            current_user['email'] = request.form['email']
            current_user['bio'] = request.form.get('bio', '')
            write_data(USERS_FILE, users)
            session['email'] = current_user['email'] # Update session email
            flash('Profile updated successfully!', 'success')
        else:
            flash('Error updating profile.', 'error')
        return redirect(url_for('profile'))

    return render_template('profile.html', user=current_user)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']
        
        # In a real application, you would send this email or save it to a database.
        # For this exercise, we'll just flash a success message.
        print(f"Contact Form Submission:\nName: {name}\nEmail: {email}\nSubject: {subject}\nMessage: {message}\n---")
        flash('Your message has been sent to the support team. We will get back to you shortly.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

if __name__ == '__main__':
    # Ensure data files exist, create with headers if not
    for filename, headers in [
        (USERS_FILE, ['username', 'password', 'email', 'bio']),
        (TIPS_FILE, ['title', 'content', 'author']),
        (RESOURCES_FILE, ['title', 'url', 'description', 'author']),
        (FORUM_TOPICS_FILE, ['topic_id', 'title', 'author', 'content']),
        (FORUM_POSTS_FILE, ['topic_id', 'post_id', 'author', 'content'])
    ]:
        if not os.path.exists(filename) or os.stat(filename).st_size == 0:
            with open(filename, 'w') as f:
                f.write('|'.join(headers) + '\n')
    
    app.run(debug=True)