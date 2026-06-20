import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash

# --- Shared Utilities ---
def generate_unique_id():
    """Generates a unique ID using UUID4."""
    return str(uuid.uuid4())

def get_current_timestamp():
    """Generates the current timestamp in a readable format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def read_data_from_file(filename, delimiter='|'):
    """Reads data from a delimited text file."""
    data = []
    if not os.path.exists(filename):
        return data
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(line.split(delimiter))
    return data

def write_data_to_file(filename, data, delimiter='|'):
    """Writes data to a delimited text file, overwriting existing content."""
    with open(filename, 'w', encoding='utf-8') as f:
        for record in data:
            f.write(delimiter.join(record) + '\n')

def append_data_to_file(filename, record, delimiter='|'):
    """Appends a single record to a delimited text file."""
    with open(filename, 'a', encoding='utf-8') as f:
        f.write(delimiter.join(record) + '\n')

# --- Data Model Classes ---
class User:
    def __init__(self, username, password, email, bio=""):
        self.username = username
        self.password = password
        self.email = email
        self.bio = bio

    def to_list(self):
        return [self.username, self.password, self.email, self.bio]

    @staticmethod
    def from_list(data_list):
        if len(data_list) == 4:
            return User(data_list[0], data_list[1], data_list[2], data_list[3])
        return None

class Tip:
    def __init__(self, id, user_id, title, content):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.content = content

    def to_list(self):
        return [self.id, self.user_id, self.title, self.content]

    @staticmethod
    def from_list(data_list):
        if len(data_list) == 4:
            return Tip(data_list[0], data_list[1], data_list[2], data_list[3])
        return None

class Resource:
    def __init__(self, id, user_id, title, url):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.url = url

    def to_list(self):
        return [self.id, self.user_id, self.title, self.url]

    @staticmethod
    def from_list(data_list):
        if len(data_list) == 4:
            return Resource(data_list[0], data_list[1], data_list[2], data_list[3])
        return None

class ForumPost:
    def __init__(self, id, user_id, title, content, timestamp):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.content = content
        self.timestamp = timestamp
        self.replies = [] # Not stored in file directly, but populated when loaded

    def to_list(self):
        return [self.id, self.user_id, self.title, self.content, self.timestamp]

    @staticmethod
    def from_list(data_list):
        if len(data_list) == 5:
            return ForumPost(data_list[0], data_list[1], data_list[2], data_list[3], data_list[4])
        return None

class ForumReply:
    def __init__(self, id, post_id, user_id, content, timestamp):
        self.id = id
        self.post_id = post_id
        self.user_id = user_id
        self.content = content
        self.timestamp = timestamp

    def to_list(self):
        return [self.id, self.post_id, self.user_id, self.content, self.timestamp]

    @staticmethod
    def from_list(data_list):
        if len(data_list) == 5:
            return ForumReply(data_list[0], data_list[1], data_list[2], data_list[3], data_list[4])
        return None

# --- Database Helper Classes ---
class UserDB:
    def __init__(self, filename='users.txt'):
        self.filename = filename
        self.users = self._load_users()

    def _load_users(self):
        users_data = read_data_from_file(self.filename)
        users = {}
        for data in users_data:
            user = User.from_list(data)
            if user:
                users[user.username] = user
        return users

    def _save_users(self):
        data_to_write = [user.to_list() for user in self.users.values()]
        write_data_to_file(self.filename, data_to_write)

    def add_user(self, user: User) -> bool:
        if user.username in self.users:
            return False  # User already exists
        self.users[user.username] = user
        append_data_to_file(self.filename, user.to_list())
        return True

    def get_user(self, username: str) -> User:
        return self.users.get(username)

    def get_user_by_id(self, user_id: str) -> User:
        for user in self.users.values():
            if user.username == user_id: # Assuming user_id is username for simplicity
                return user
        return None

    def update_user(self, user: User) -> bool:
        if user.username not in self.users:
            return False
        self.users[user.username] = user
        self._save_users()
        return True

    def authenticate(self, username: str, password: str) -> User:
        user = self.get_user(username)
        if user and user.password == password:
            return user
        return None

class TipDB:
    def __init__(self, filename='tips.txt'):
        self.filename = filename
        self.tips = self._load_tips()

    def _load_tips(self):
        tips_data = read_data_from_file(self.filename)
        tips = []
        for data in tips_data:
            tip = Tip.from_list(data)
            if tip:
                tips.append(tip)
        return tips

    def _save_tips(self):
        data_to_write = [tip.to_list() for tip in self.tips]
        write_data_to_file(self.filename, data_to_write)

    def add_tip(self, tip: Tip) -> bool:
        self.tips.append(tip)
        append_data_to_file(self.filename, tip.to_list())
        return True

    def get_all_tips(self) -> list[Tip]:
        return self.tips

class ResourceDB:
    def __init__(self, filename='resources.txt'):
        self.filename = filename
        self.resources = self._load_resources()

    def _load_resources(self):
        resources_data = read_data_from_file(self.filename)
        resources = []
        for data in resources_data:
            resource = Resource.from_list(data)
            if resource:
                resources.append(resource)
        return resources

    def _save_resources(self):
        data_to_write = [resource.to_list() for resource in self.resources]
        write_data_to_file(self.filename, data_to_write)

    def add_resource(self, resource: Resource) -> bool:
        self.resources.append(resource)
        append_data_to_file(self.filename, resource.to_list())
        return True

    def get_all_resources(self) -> list[Resource]:
        return self.resources

class ForumDB:
    def __init__(self, posts_filename='forum_posts.txt', replies_filename='forum_replies.txt'):
        self.posts_filename = posts_filename
        self.replies_filename = replies_filename
        self.posts = self._load_posts()
        self.replies = self._load_replies()
        self._link_replies_to_posts()

    def _load_posts(self):
        posts_data = read_data_from_file(self.posts_filename)
        posts = []
        for data in posts_data:
            post = ForumPost.from_list(data)
            if post:
                posts.append(post)
        return posts

    def _save_posts(self):
        data_to_write = [post.to_list() for post in self.posts]
        write_data_to_file(self.posts_filename, data_to_write)

    def _load_replies(self):
        replies_data = read_data_from_file(self.replies_filename)
        replies = []
        for data in replies_data:
            reply = ForumReply.from_list(data)
            if reply:
                replies.append(reply)
        return replies

    def _save_replies(self):
        data_to_write = [reply.to_list() for reply in self.replies]
        write_data_to_file(self.replies_filename, data_to_write)

    def _link_replies_to_posts(self):
        # Clear existing replies to prevent duplicates on reload
        for post in self.posts:
            post.replies = []
        
        for reply in self.replies:
            for post in self.posts:
                if post.id == reply.post_id:
                    post.replies.append(reply)
                    break
        # Sort replies by timestamp
        for post in self.posts:
            post.replies.sort(key=lambda r: r.timestamp)

    def add_post(self, post: ForumPost) -> bool:
        self.posts.append(post)
        append_data_to_file(self.posts_filename, post.to_list())
        self._link_replies_to_posts() # Re-link after adding new post
        return True

    def get_all_posts(self) -> list[ForumPost]:
        # Ensure replies are always linked and sorted when posts are retrieved
        self._link_replies_to_posts()
        return sorted(self.posts, key=lambda p: p.timestamp, reverse=True) # Newest posts first

    def add_reply(self, reply: ForumReply) -> bool:
        self.replies.append(reply)
        append_data_to_file(self.replies_filename, reply.to_list())
        self._link_replies_to_posts() # Re-link after adding new reply
        return True

    def get_replies_for_post(self, post_id: str) -> list[ForumReply]:
        # This method is less critical if _link_replies_to_posts is called before get_all_posts
        # but kept for adherence to design.
        return [reply for reply in self.replies if reply.post_id == post_id]

class App:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = 'supersecretkey' # Should be a strong, random key in production

        self.users_db = UserDB()
        self.tips_db = TipDB()
        self.resources_db = ResourceDB()
        self.forum_db = ForumDB()

        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def index():
            if 'username' in session:
                return redirect(url_for('dashboard'))
            return redirect(url_for('login'))

        @self.app.route('/login', methods=['GET', 'POST'])
        def login():
            if 'username' in session:
                return redirect(url_for('dashboard'))

            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                user = self.users_db.authenticate(username, password)
                if user:
                    session['username'] = user.username
                    flash('Login successful!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username or password.', 'error')
            return render_template('login.html')

        @self.app.route('/register', methods=['GET', 'POST'])
        def register():
            if 'username' in session:
                return redirect(url_for('dashboard'))

            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                email = request.form['email']
                bio = request.form.get('bio', '')

                if not username or not password or not email:
                    flash('All fields except Bio are required.', 'error')
                    return render_template('register.html')

                new_user = User(username, password, email, bio)
                if self.users_db.add_user(new_user):
                    flash('Registration successful! Please log in.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Username already exists. Please choose a different one.', 'error')
            return render_template('register.html')

        @self.app.route('/logout')
        def logout():
            session.pop('username', None)
            flash('You have been logged out.', 'info')
            return redirect(url_for('login'))

        @self.app.route('/dashboard')
        def dashboard():
            if 'username' not in session:
                flash('Please log in to access the dashboard.', 'warning')
                return redirect(url_for('login'))
            return render_template('dashboard.html', session=session)

        @self.app.route('/tips')
        def tips():
            if 'username' not in session:
                flash('Please log in to view tips.', 'warning')
                return redirect(url_for('login'))
            
            all_tips = self.tips_db.get_all_tips()
            # Enrich tips with author username
            for tip in all_tips:
                author = self.users_db.get_user_by_id(tip.user_id)
                tip.author_username = author.username if author else 'Unknown'
            
            return render_template('tips.html', tips=all_tips)

        @self.app.route('/tips/submit', methods=['GET', 'POST'])
        def submit_tip():
            if 'username' not in session:
                flash('Please log in to submit a tip.', 'warning')
                return redirect(url_for('login'))

            if request.method == 'POST':
                title = request.form['title']
                content = request.form['content']
                if not title or not content:
                    flash('Title and content are required.', 'error')
                    return render_template('submit_tip.html')
                
                user_id = session['username'] # Using username as user_id
                new_tip = Tip(generate_unique_id(), user_id, title, content)
                self.tips_db.add_tip(new_tip)
                flash('Tip submitted successfully!', 'success')
                return redirect(url_for('tips'))
            return render_template('submit_tip.html')

        @self.app.route('/resources')
        def resources():
            if 'username' not in session:
                flash('Please log in to view resources.', 'warning')
                return redirect(url_for('login'))
            
            all_resources = self.resources_db.get_all_resources()
            # Enrich resources with author username
            for resource in all_resources:
                author = self.users_db.get_user_by_id(resource.user_id)
                resource.author_username = author.username if author else 'Unknown'

            return render_template('resources.html', resources=all_resources)

        @self.app.route('/resources/add', methods=['GET', 'POST'])
        def add_resource():
            if 'username' not in session:
                flash('Please log in to add a resource.', 'warning')
                return redirect(url_for('login'))

            if request.method == 'POST':
                title = request.form['title']
                url = request.form['url']
                if not title or not url:
                    flash('Title and URL are required.', 'error')
                    return render_template('add_resource.html')

                user_id = session['username'] # Using username as user_id
                new_resource = Resource(generate_unique_id(), user_id, title, url)
                self.resources_db.add_resource(new_resource)
                flash('Resource added successfully!', 'success')
                return redirect(url_for('resources'))
            return render_template('add_resource.html')

        @self.app.route('/forum', methods=['GET'])
        def forum():
            if 'username' not in session:
                flash('Please log in to view the forum.', 'warning')
                return redirect(url_for('login'))
            
            all_posts = self.forum_db.get_all_posts()
            
            # Enrich posts and replies with author usernames
            for post in all_posts:
                author = self.users_db.get_user_by_id(post.user_id)
                post.author_username = author.username if author else 'Unknown'
                for reply in post.replies:
                    reply_author = self.users_db.get_user_by_id(reply.user_id)
                    reply.author_username = reply_author.username if reply_author else 'Unknown'

            return render_template('forum.html', posts=all_posts)

        @self.app.route('/forum/post', methods=['POST'])
        def create_post():
            if 'username' not in session:
                flash('Please log in to create a post.', 'warning')
                return redirect(url_for('login'))
            
            title = request.form['title']
            content = request.form['content']
            if not title or not content:
                flash('Title and content are required for a new post.', 'error')
                return redirect(url_for('forum'))

            user_id = session['username']
            new_post = ForumPost(generate_unique_id(), user_id, title, content, get_current_timestamp())
            self.forum_db.add_post(new_post)
            flash('Post created successfully!', 'success')
            return redirect(url_for('forum'))

        @self.app.route('/forum/reply/<post_id>', methods=['POST'])
        def reply_to_post(post_id):
            if 'username' not in session:
                flash('Please log in to reply.', 'warning')
                return redirect(url_for('login'))
            
            content = request.form['content']
            if not content:
                flash('Reply content cannot be empty.', 'error')
                return redirect(url_for('forum'))

            user_id = session['username']
            new_reply = ForumReply(generate_unique_id(), post_id, user_id, content, get_current_timestamp())
            self.forum_db.add_reply(new_reply)
            flash('Reply added successfully!', 'success')
            return redirect(url_for('forum'))

        @self.app.route('/profile', methods=['GET', 'POST'])
        def profile():
            if 'username' not in session:
                flash('Please log in to view your profile.', 'warning')
                return redirect(url_for('login'))
            
            current_user = self.users_db.get_user(session['username'])
            if not current_user:
                session.pop('username', None) # User might have been deleted
                flash('Your user profile could not be found. Please log in again.', 'error')
                return redirect(url_for('login'))

            editing = request.args.get('edit', 'false').lower() == 'true'

            if request.method == 'POST':
                # Only allow updating email and bio
                current_user.email = request.form['email']
                current_user.bio = request.form.get('bio', '')
                
                if self.users_db.update_user(current_user):
                    flash('Profile updated successfully!', 'success')
                    return redirect(url_for('profile'))
                else:
                    flash('Failed to update profile.', 'error')
            
            return render_template('profile.html', user=current_user, editing=editing)

        @self.app.route('/contact', methods=['GET', 'POST'])
        def contact():
            if request.method == 'POST':
                name = request.form['name']
                email = request.form['email']
                message = request.form['message']
                
                # For this simple implementation, we'll just print to console
                print(f"--- New Contact Message ---")
                print(f"From: {name} ({email})")
                print(f"Message: {message}")
                print(f"Timestamp: {get_current_timestamp()}")
                print(f"---------------------------\n")

                flash('Your message has been sent!', 'success')
                return redirect(url_for('contact'))
            return render_template('contact.html')

    def run(self):
        self.app.run(port=8087, debug=False)

if __name__ == '__main__':
    # Ensure templates directory exists
    if not os.path.exists('templates'):
        os.makedirs('templates')

    # Create empty data files if they don't exist
    for filename in ["users.txt", "tips.txt", "resources.txt", "forum_posts.txt", "forum_replies.txt"]:
        if not os.path.exists(filename):
            open(filename, 'a').close() # Create empty file

    app_instance = App()
    app_instance.run()