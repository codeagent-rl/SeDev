import os
import datetime
import uuid
from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import re

# Assuming config.py is in the same directory
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

DATA_DELIMITER = '|'
REPLY_PREFIX = 'REPLY'

# --- Data Models ---
class User:
    def __init__(self, username, password, email, bio=""):
        self.username = username
        self.password = password
        self.email = email
        self.bio = bio

    def to_line(self):
        return f"{self.username}{DATA_DELIMITER}{self.password}{DATA_DELIMITER}{self.email}{DATA_DELIMITER}{self.bio}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 4:
            return User(parts[0], parts[1], parts[2], parts[3])
        elif len(parts) == 3: # For backward compatibility if bio was not always present
            return User(parts[0], parts[1], parts[2], "")
        return None

class Tip:
    def __init__(self, id, title, content, author_username, date):
        self.id = id
        self.title = title
        self.content = content
        self.author_username = author_username
        self.date = date

    def to_line(self):
        return f"{self.id}{DATA_DELIMITER}{self.title}{DATA_DELIMITER}{self.content}{DATA_DELIMITER}{self.author_username}{DATA_DELIMITER}{self.date}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 5:
            return Tip(parts[0], parts[1], parts[2], parts[3], parts[4])
        return None

class Resource:
    def __init__(self, id, title, url, description, author_username, date):
        self.id = id
        self.title = title
        self.url = url
        self.description = description
        self.author_username = author_username
        self.date = date

    def to_line(self):
        return f"{self.id}{DATA_DELIMITER}{self.title}{DATA_DELIMITER}{self.url}{DATA_DELIMITER}{self.description}{DATA_DELIMITER}{self.author_username}{DATA_DELIMITER}{self.date}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 6:
            return Resource(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])
        return None

class ForumPost:
    def __init__(self, id, title, content, author_username, date, replies=None):
        self.id = id
        self.title = title
        self.content = content
        self.author_username = author_username
        self.date = date
        self.replies = replies if replies is not None else []

    def to_line(self):
        return f"{self.id}{DATA_DELIMITER}{self.title}{DATA_DELIMITER}{self.content}{DATA_DELIMITER}{self.author_username}{DATA_DELIMITER}{self.date}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 5:
            return ForumPost(parts[0], parts[1], parts[2], parts[3], parts[4])
        return None

class ForumReply:
    def __init__(self, id, post_id, content, author_username, date):
        self.id = id
        self.post_id = post_id
        self.content = content
        self.author_username = author_username
        self.date = date

    def to_line(self):
        return f"{REPLY_PREFIX}{DATA_DELIMITER}{self.id}{DATA_DELIMITER}{self.post_id}{DATA_DELIMITER}{self.content}{DATA_DELIMITER}{self.author_username}{DATA_DELIMITER}{self.date}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 6 and parts[0] == REPLY_PREFIX:
            return ForumReply(parts[1], parts[2], parts[3], parts[4], parts[5])
        return None

class ContactMessage:
    def __init__(self, id, name, email, subject, message, date):
        self.id = id
        self.name = name
        self.email = email
        self.subject = subject
        self.message = message
        self.date = date

    def to_line(self):
        return f"{self.id}{DATA_DELIMITER}{self.name}{DATA_DELIMITER}{self.email}{DATA_DELIMITER}{self.subject}{DATA_DELIMITER}{self.message}{DATA_DELIMITER}{self.date}"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split(DATA_DELIMITER)
        if len(parts) == 6:
            return ContactMessage(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])
        return None

# --- Data Manager ---
class DataManager:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.ensure_data_directory()

    def ensure_data_directory(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _get_filepath(self, filename):
        return os.path.join(self.data_dir, filename)

    def read_lines(self, filename: str) -> list[str]:
        filepath = self._get_filepath(filename)
        if not os.path.exists(filepath):
            # Log or print a message if the file doesn't exist, but return empty list
            # print(f"Warning: Data file not found: {filepath}. Returning empty list.")
            return []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.readlines()
        except IOError as e:
            print(f"Error reading file {filepath}: {e}")
            return []

    def write_lines(self, filename: str, lines: list[str]):
        filepath = self._get_filepath(filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.writelines(lines)
        except IOError as e:
            print(f"Error writing file {filepath}: {e}")

    def append_line(self, filename: str, line: str):
        filepath = self._get_filepath(filename)
        try:
            with open(filepath, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
        except IOError as e:
            print(f"Error appending to file {filepath}: {e}")

    def load_all_users(self) -> list[User]:
        lines = self.read_lines('users.txt')
        return [User.from_line(line) for line in lines if User.from_line(line)]

    def save_user(self, user: User):
        users = self.load_all_users()
        updated = False
        lines_to_write = []
        for u in users:
            if u.username == user.username:
                lines_to_write.append(user.to_line() + '\n')
                updated = True
            else:
                lines_to_write.append(u.to_line() + '\n')
        if not updated:
            self.append_line('users.txt', user.to_line())
        else:
            self.write_lines('users.txt', lines_to_write)


    def load_all_tips(self) -> list[Tip]:
        lines = self.read_lines('tips.txt')
        return [Tip.from_line(line) for line in lines if Tip.from_line(line)]

    def save_tip(self, tip: Tip):
        self.append_line('tips.txt', tip.to_line())

    def load_all_resources(self) -> list[Resource]:
        lines = self.read_lines('resources.txt')
        return [Resource.from_line(line) for line in lines if Resource.from_line(line)]

    def save_resource(self, resource: Resource):
        self.append_line('resources.txt', resource.to_line())

    def load_all_forum_posts(self) -> list[ForumPost]:
        lines = self.read_lines('forum_posts.txt')
        posts = []
        for line in lines:
            if not line.startswith(REPLY_PREFIX + DATA_DELIMITER):
                post = ForumPost.from_line(line)
                if post:
                    posts.append(post)
        return posts

    def save_forum_post(self, post: ForumPost):
        self.append_line('forum_posts.txt', post.to_line())

    def load_all_forum_replies(self) -> list[ForumReply]:
        lines = self.read_lines('forum_posts.txt')
        replies = []
        for line in lines:
            if line.startswith(REPLY_PREFIX + DATA_DELIMITER):
                reply = ForumReply.from_line(line)
                if reply:
                    replies.append(reply)
        return replies

    def save_forum_reply(self, reply: ForumReply):
        self.append_line('forum_posts.txt', reply.to_line())

    def save_contact_message(self, message: ContactMessage):
        self.append_line('contact_messages.txt', message.to_line())

# --- App Logic ---
class App:
    def __init__(self, data_manager: DataManager, config: Config):
        self.data_manager = data_manager
        self.config = config

    def run(self):
        # This method is conceptual for the class diagram, Flask handles the actual running.
        pass

    def login_user(self, username, password) -> bool:
        users = self.data_manager.load_all_users()
        for user in users:
            if user.username == username and user.password == password:
                return True
        return False

    def register_new_user(self, username, password, email, bio="") -> bool:
        users = self.data_manager.load_all_users()
        if any(u.username == username for u in users):
            return False  # Username already exists
        new_user = User(username, password, email, bio)
        self.data_manager.save_user(new_user)
        return True

    def get_user_by_username(self, username) -> User | None:
        users = self.data_manager.load_all_users()
        for user in users:
            if user.username == username:
                return user
        return None

    def update_user_profile(self, username, email, bio) -> bool:
        user_to_update = self.get_user_by_username(username)
        if user_to_update:
            user_to_update.email = email
            user_to_update.bio = bio
            self.data_manager.save_user(user_to_update)
            return True
        return False

    def get_all_eco_tips(self) -> list[Tip]:
        return self.data_manager.load_all_tips()

    def add_new_tip(self, title, content, author_username) -> bool:
        new_id = str(uuid.uuid4())
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_tip = Tip(new_id, title, content, author_username, current_date)
        self.data_manager.save_tip(new_tip)
        return True

    def get_all_external_resources(self) -> list[Resource]:
        return self.data_manager.load_all_resources()

    def add_new_resource(self, title, url, description, author_username) -> bool:
        new_id = str(uuid.uuid4())
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_resource = Resource(new_id, title, url, description, author_username, current_date)
        self.data_manager.save_resource(new_resource)
        return True

    def get_all_forum_posts_with_replies(self) -> list[ForumPost]:
        posts = self.data_manager.load_all_forum_posts()
        replies = self.data_manager.load_all_forum_replies()
        
        post_map = {post.id: post for post in posts}
        for reply in replies:
            if reply.post_id in post_map:
                post_map[reply.post_id].replies.append(reply)
        
        # Sort replies within each post by date
        for post in posts:
            post.replies.sort(key=lambda r: r.date)

        # Sort posts by date (most recent first)
        posts.sort(key=lambda p: p.date, reverse=True)
        return posts

    def get_forum_post_by_id(self, post_id) -> ForumPost | None:
        posts = self.get_all_forum_posts_with_replies() # This already loads and links replies
        for post in posts:
            if post.id == post_id:
                return post
        return None

    def add_new_forum_post(self, title, content, author_username) -> bool:
        new_id = str(uuid.uuid4())
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_post = ForumPost(new_id, title, content, author_username, current_date)
        self.data_manager.save_forum_post(new_post)
        return True

    def add_reply_to_post(self, post_id, content, author_username) -> bool:
        # Check if post exists (optional, as the UI should prevent replying to non-existent posts)
        # For robustness, we can reload posts to ensure the post_id is valid
        posts = self.data_manager.load_all_forum_posts()
        if not any(p.id == post_id for p in posts):
            return False # Cannot reply to a non-existent post

        new_id = str(uuid.uuid4())
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_reply = ForumReply(new_id, post_id, content, author_username, current_date)
        self.data_manager.save_forum_reply(new_reply)
        return True

    def submit_support_contact(self, name, email, subject, message) -> bool:
        new_id = str(uuid.uuid4())
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_contact_message = ContactMessage(new_id, name, email, subject, message, current_date)
        self.data_manager.save_contact_message(new_contact_message)
        return True

# Initialize DataManager and App
data_manager = DataManager(app.config['DATA_DIR'])
app_logic = App(data_manager, app.config)

# --- Decorators ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('You need to be logged in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('login.html')

        if app_logic.login_user(username, password):
            session['username'] = username
            flash('Logged in successfully!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        bio = request.form.get('bio', '') # Optional bio

        if not username or not password or not email:
            flash('All fields except Bio are required.', 'error')
            return render_template('register.html')
        
        if len(username) < 3 or len(username) > 20:
            flash('Username must be between 3 and 20 characters.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email format.', 'error')
            return render_template('register.html')

        if app_logic.get_user_by_username(username):
            flash('Username already taken. Please choose a different one.', 'error')
            return render_template('register.html')

        if app_logic.register_new_user(username, password, email, bio):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'error')
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    return render_template('home.html', username=session['username'])

@app.route('/tips')
@login_required
def tips():
    eco_tips = app_logic.get_all_eco_tips()
    return render_template('tips.html', tips=eco_tips)

@app.route('/tips/submit', methods=['GET', 'POST'])
@login_required
def submit_tip():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author_username = session['username']

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('submit_tip.html')
        
        if len(title) > 100:
            flash('Title cannot exceed 100 characters.', 'error')
            return render_template('submit_tip.html')
        
        if len(content) > 1000:
            flash('Content cannot exceed 1000 characters.', 'error')
            return render_template('submit_tip.html')

        if app_logic.add_new_tip(title, content, author_username):
            flash('Eco-tip submitted successfully!', 'success')
            return redirect(url_for('tips'))
        else:
            flash('Failed to submit eco-tip.', 'error')
    return render_template('submit_tip.html')

@app.route('/resources')
@login_required
def resources():
    external_resources = app_logic.get_all_external_resources()
    return render_template('resources.html', resources=external_resources)

@app.route('/resources/add', methods=['GET', 'POST'])
@login_required
def add_resource():
    if request.method == 'POST':
        title = request.form['title']
        url = request.form['url']
        description = request.form['description']
        author_username = session['username']

        if not title or not url or not description:
            flash('All fields are required.', 'error')
            return render_template('add_resource.html')
        
        if not re.match(r"https?://[^\s/$.?#].[^\s]*$", url):
            flash('Invalid URL format. Must start with http:// or https://', 'error')
            return render_template('add_resource.html')

        if len(title) > 100:
            flash('Title cannot exceed 100 characters.', 'error')
            return render_template('add_resource.html')
        
        if len(description) > 500:
            flash('Description cannot exceed 500 characters.', 'error')
            return render_template('add_resource.html')

        if app_logic.add_new_resource(title, url, description, author_username):
            flash('Resource added successfully!', 'success')
            return redirect(url_for('resources'))
        else:
            flash('Failed to add resource.', 'error')
    return render_template('add_resource.html')

@app.route('/forum')
@login_required
def forum():
    posts = app_logic.get_all_forum_posts_with_replies()
    return render_template('forum.html', posts=posts)

@app.route('/forum/new_post', methods=['GET', 'POST'])
@login_required
def new_post():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author_username = session['username']

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('new_post.html')
        
        if len(title) > 100:
            flash('Title cannot exceed 100 characters.', 'error')
            return render_template('new_post.html')
        
        if len(content) > 1000:
            flash('Content cannot exceed 1000 characters.', 'error')
            return render_template('new_post.html')

        if app_logic.add_new_forum_post(title, content, author_username):
            flash('Forum post created successfully!', 'success')
            return redirect(url_for('forum'))
        else:
            flash('Failed to create forum post.', 'error')
    return render_template('new_post.html')

@app.route('/forum/post/<post_id>', methods=['GET', 'POST'])
@login_required
def view_post(post_id):
    post = app_logic.get_forum_post_by_id(post_id)
    if not post:
        flash('Post not found.', 'error')
        return redirect(url_for('forum'))

    if request.method == 'POST':
        content = request.form['content']
        author_username = session['username']

        if not content:
            flash('Reply content cannot be empty.', 'error')
            return render_template('view_post.html', post=post)
        
        if len(content) > 500:
            flash('Reply content cannot exceed 500 characters.', 'error')
            return render_template('view_post.html', post=post)

        if app_logic.add_reply_to_post(post_id, content, author_username):
            flash('Reply added successfully!', 'success')
            return redirect(url_for('view_post', post_id=post_id))
        else:
            flash('Failed to add reply.', 'error')
    return render_template('view_post.html', post=post)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    username = session['username']
    user = app_logic.get_user_by_username(username)

    if not user:
        flash('User profile not found.', 'error')
        session.pop('username', None) # Clear session if user not found
        return redirect(url_for('login'))

    editing = request.args.get('edit', 'false').lower() == 'true'

    if request.method == 'POST':
        email = request.form['email']
        bio = request.form['bio']

        if not email:
            flash('Email is required.', 'error')
            return render_template('profile.html', user=user, editing=True)
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email format.', 'error')
            return render_template('profile.html', user=user, editing=True)
        
        if len(bio) > 500:
            flash('Bio cannot exceed 500 characters.', 'error')
            return render_template('profile.html', user=user, editing=True)

        if app_logic.update_user_profile(username, email, bio):
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Failed to update profile.', 'error')
            return render_template('profile.html', user=user, editing=True)
            
    return render_template('profile.html', user=user, editing=editing)

@app.route('/contact', methods=['GET', 'POST'])
def contact(): # Removed @login_required to make it publicly accessible
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']

        if not name or not email or not subject or not message:
            flash('All fields are required.', 'error')
            return render_template('contact.html')
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash('Invalid email format.', 'error')
            return render_template('contact.html')
        
        if len(subject) > 100:
            flash('Subject cannot exceed 100 characters.', 'error')
            return render_template('contact.html')
        
        if len(message) > 1000:
            flash('Message cannot exceed 1000 characters.', 'error')
            return render_template('contact.html')

        if app_logic.submit_support_contact(name, email, subject, message):
            flash('Your message has been sent!', 'success')
            return redirect(url_for('contact'))
        else:
            flash('Failed to send message.', 'error')
    return render_template('contact.html')

if __name__ == '__main__':
    # Ensure the data directory exists before running the app
    data_manager.ensure_data_directory() 
    app.run(port=8090, debug=False)
