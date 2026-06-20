from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import uuid
from datetime import datetime

# Helper function to ensure data directory exists
def ensure_data_directory():
    if not os.path.exists('data'):
        os.makedirs('data')

# Base path for data files
DATA_DIR = 'data'

# --- Data Model Classes ---

class User:
    def __init__(self, username, password, email, bio=""):
        self.username = username
        self.password = password
        self.email = email
        self.bio = bio

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'users.txt'), 'a') as f:
            f.write(f"{self.username}|{self.password}|{self.email}|{self.bio}\n")

    @staticmethod
    def load_from_file(username):
        ensure_data_directory()
        try:
            with open(os.path.join(DATA_DIR, 'users.txt'), 'r') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) == 4 and parts[0] == username:
                        return User(parts[0], parts[1], parts[2], parts[3])
        except FileNotFoundError:
            pass
        return None

    @staticmethod
    def get_all_users():
        ensure_data_directory()
        users = []
        try:
            with open(os.path.join(DATA_DIR, 'users.txt'), 'r') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) == 4:
                        users.append(User(parts[0], parts[1], parts[2], parts[3]))
        except FileNotFoundError:
            pass
        return users

    @staticmethod
    def update_user_profile(username, new_email, new_bio):
        ensure_data_directory()
        users = User.get_all_users()
        updated = False
        with open(os.path.join(DATA_DIR, 'users.txt'), 'w') as f:
            for user in users:
                if user.username == username:
                    user.email = new_email
                    user.bio = new_bio
                    updated = True
                f.write(f"{user.username}|{user.password}|{user.email}|{user.bio}\n")
        return updated


class Tip:
    def __init__(self, id, title, content, author, date):
        self.id = id
        self.title = title
        self.content = content
        self.author = author
        self.date = date

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'tips.txt'), 'a') as f:
            f.write(f"{self.id}|{self.title}|{self.content}|{self.author}|{self.date}\n")

    @staticmethod
    def load_all_from_file():
        ensure_data_directory()
        tips = []
        try:
            with open(os.path.join(DATA_DIR, 'tips.txt'), 'r') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) == 5:
                        tips.append(Tip(parts[0], parts[1], parts[2], parts[3], parts[4]))
        except FileNotFoundError:
            pass
        return tips


class Resource:
    def __init__(self, id, title, url, description, author, date):
        self.id = id
        self.title = title
        self.url = url
        self.description = description
        self.author = author
        self.date = date

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'resources.txt'), 'a') as f:
            f.write(f"{self.id}|{self.title}|{self.url}|{self.description}|{self.author}|{self.date}\n")

    @staticmethod
    def load_all_from_file():
        ensure_data_directory()
        resources = []
        try:
            with open(os.path.join(DATA_DIR, 'resources.txt'), 'r') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) == 6:
                        resources.append(Resource(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5]))
        except FileNotFoundError:
            pass
        return resources


class ForumPost:
    def __init__(self, id, title, content, author, date):
        self.id = id
        self.title = title
        self.content = content
        self.author = author
        self.date = date

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'forum.txt'), 'a') as f:
            f.write(f"POST|{self.id}|{self.title}|{self.content}|{self.author}|{self.date}\n")

    @staticmethod
    def load_all_from_file():
        ensure_data_directory()
        posts = []
        try:
            with open(os.path.join(DATA_DIR, 'forum.txt'), 'r') as f:
                for line in f:
                    if line.startswith("POST|"):
                        parts = line.strip().split('|')
                        if len(parts) == 6:
                            posts.append(ForumPost(parts[1], parts[2], parts[3], parts[4], parts[5]))
        except FileNotFoundError:
            pass
        return posts

    def get_replies(self):
        return ForumReply.load_all_for_post(self.id)


class ForumReply:
    def __init__(self, id, post_id, content, author, date):
        self.id = id
        self.post_id = post_id
        self.content = content
        self.author = author
        self.date = date

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'forum.txt'), 'a') as f:
            f.write(f"REPLY|{self.id}|{self.post_id}|{self.content}|{self.author}|{self.date}\n")

    @staticmethod
    def load_all_for_post(post_id):
        ensure_data_directory()
        replies = []
        try:
            with open(os.path.join(DATA_DIR, 'forum.txt'), 'r') as f:
                for line in f:
                    if line.startswith("REPLY|"):
                        parts = line.strip().split('|')
                        if len(parts) == 6 and parts[2] == post_id:
                            replies.append(ForumReply(parts[1], parts[2], parts[3], parts[4], parts[5]))
        except FileNotFoundError:
            pass
        return replies


class ContactMessage:
    def __init__(self, name, email, subject, message, date):
        self.name = name
        self.email = email
        self.subject = subject
        self.message = message
        self.date = date

    def save_to_file(self):
        ensure_data_directory()
        with open(os.path.join(DATA_DIR, 'contact_messages.txt'), 'a') as f:
            f.write(f"{self.name}|{self.email}|{self.subject}|{self.message}|{self.date}\n")

# --- Flask Application ---

class Main:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = 'supersecretkey'  # Needed for session management
        self._configure_routes()

    def _configure_routes(self):
        @self.app.before_request
        def create_data_dir():
            ensure_data_directory()

        @self.app.route('/', methods=['GET', 'POST'])
        def login():
            if 'username' in session:
                return redirect(url_for('dashboard'))

            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                user = User.load_from_file(username)
                if user and user.password == password:
                    session['username'] = user.username
                    flash('Logged in successfully!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username or password.', 'danger')
            return render_template('login.html')

        @self.app.route('/register', methods=['GET', 'POST'])
        def register():
            if 'username' in session:
                return redirect(url_for('dashboard'))

            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                email = request.form['email']

                if User.load_from_file(username):
                    flash('Username already exists. Please choose a different one.', 'danger')
                else:
                    new_user = User(username, password, email)
                    new_user.save_to_file()
                    flash('Registration successful! Please log in.', 'success')
                    return redirect(url_for('login'))
            return render_template('register.html')

        @self.app.route('/dashboard')
        def dashboard():
            if 'username' not in session:
                return redirect(url_for('login'))
            return render_template('dashboard.html', username=session['username'])

        @self.app.route('/tips')
        def view_tips():
            if 'username' not in session:
                return redirect(url_for('login'))
            tips = Tip.load_all_from_file()
            return render_template('tips.html', tips=tips)

        @self.app.route('/add_tip', methods=['GET', 'POST'])
        def add_tip():
            if 'username' not in session:
                return redirect(url_for('login'))
            if request.method == 'POST':
                title = request.form['title']
                content = request.form['content']
                author = session['username']
                date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                tip_id = str(uuid.uuid4())
                new_tip = Tip(tip_id, title, content, author, date)
                new_tip.save_to_file()
                flash('Eco-tip added successfully!', 'success')
                return redirect(url_for('view_tips'))
            return render_template('add_tip.html')

        @self.app.route('/resources')
        def view_resources():
            if 'username' not in session:
                return redirect(url_for('login'))
            resources = Resource.load_all_from_file()
            return render_template('resources.html', resources=resources)

        @self.app.route('/add_resource', methods=['GET', 'POST'])
        def add_resource():
            if 'username' not in session:
                return redirect(url_for('login'))
            if request.method == 'POST':
                title = request.form['title']
                url = request.form['url']
                description = request.form['description']
                author = session['username']
                date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                resource_id = str(uuid.uuid4())
                new_resource = Resource(resource_id, title, url, description, author, date)
                new_resource.save_to_file()
                flash('Resource added successfully!', 'success')
                return redirect(url_for('view_resources'))
            return render_template('add_resource.html')

        @self.app.route('/forum')
        def view_forum():
            if 'username' not in session:
                return redirect(url_for('login'))
            posts = ForumPost.load_all_from_file()
            return render_template('forum.html', posts=posts)

        @self.app.route('/forum/new_post', methods=['GET', 'POST'])
        def new_forum_post():
            if 'username' not in session:
                return redirect(url_for('login'))
            if request.method == 'POST':
                title = request.form['title']
                content = request.form['content']
                author = session['username']
                date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                post_id = str(uuid.uuid4())
                new_post = ForumPost(post_id, title, content, author, date)
                new_post.save_to_file()
                flash('Forum post created successfully!', 'success')
                return redirect(url_for('view_forum'))
            return render_template('new_forum_post.html')

        @self.app.route('/forum/post/<id>', methods=['GET', 'POST'])
        def view_forum_post(id):
            if 'username' not in session:
                return redirect(url_for('login'))
            
            posts = ForumPost.load_all_from_file()
            post = next((p for p in posts if p.id == id), None)

            if not post:
                flash('Forum post not found.', 'danger')
                return redirect(url_for('view_forum'))

            if request.method == 'POST':
                content = request.form['content']
                author = session['username']
                date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                reply_id = str(uuid.uuid4())
                new_reply = ForumReply(reply_id, id, content, author, date)
                new_reply.save_to_file()
                flash('Reply added successfully!', 'success')
                return redirect(url_for('view_forum_post', id=id))
            
            replies = post.get_replies()
            return render_template('view_forum_post.html', post=post, replies=replies)

        @self.app.route('/profile', methods=['GET', 'POST'])
        def profile():
            if 'username' not in session:
                return redirect(url_for('login'))
            
            username = session['username']
            user = User.load_from_file(username)

            if request.method == 'POST':
                new_email = request.form['email']
                new_bio = request.form['bio']
                if User.update_user_profile(username, new_email, new_bio):
                    flash('Profile updated successfully!', 'success')
                    user = User.load_from_file(username) # Reload updated user data
                else:
                    flash('Failed to update profile.', 'danger')
            
            return render_template('profile.html', user=user)

        @self.app.route('/contact', methods=['GET', 'POST'])
        def contact():
            if 'username' not in session:
                return redirect(url_for('login'))
            if request.method == 'POST':
                name = request.form['name']
                email = request.form['email']
                subject = request.form['subject']
                message = request.form['message']
                date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                contact_message = ContactMessage(name, email, subject, message, date)
                contact_message.save_to_file()
                flash('Your message has been sent!', 'success')
                return redirect(url_for('dashboard'))
            return render_template('contact.html')

        @self.app.route('/logout')
        def logout():
            session.pop('username', None)
            flash('You have been logged out.', 'info')
            return redirect(url_for('login'))

    def run(self):
        self.app.run(port=8089, debug=False)

if __name__ == '__main__':
    main_app = Main()
    main_app.run()