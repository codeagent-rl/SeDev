import os
import datetime
import uuid
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

class DataManager:
    def read_data(self, filename):
        if not os.path.exists(filename):
            return []
        with open(filename, 'r') as f:
            lines = f.readlines()
        return [line.strip().split('|') for line in lines if line.strip()]

    def write_data(self, filename, data):
        with open(filename, 'w') as f:
            for item in data:
                f.write('|'.join(map(str, item)) + '\n')

    def append_data(self, filename, data):
        with open(filename, 'a') as f:
            f.write('|'.join(map(str, data)) + '\n')

class EcoFriendlyApp:
    def __init__(self):
        self.data_manager = DataManager()

    def login_user(self, username, password):
        users = self.data_manager.read_data('users.txt')
        for user_data in users:
            if user_data[0] == username and user_data[1] == password:
                return True
        return False

    def register_user(self, username, password, email):
        users = self.data_manager.read_data('users.txt')
        for user_data in users:
            if user_data[0] == username:
                return False  # Username already exists
        self.data_manager.append_data('users.txt', [username, password, email, ''])
        return True

    def get_user_profile(self, username):
        users = self.data_manager.read_data('users.txt')
        for user_data in users:
            if user_data[0] == username:
                return {'username': user_data[0], 'email': user_data[2], 'bio': user_data[3]}
        return None

    def update_user_profile(self, username, email, bio):
        users = self.data_manager.read_data('users.txt')
        updated_users = []
        found = False
        for user_data in users:
            if user_data[0] == username:
                updated_users.append([username, user_data[1], email, bio])
                found = True
            else:
                updated_users.append(user_data)
        if found:
            self.data_manager.write_data('users.txt', updated_users)
        return found

    def get_all_tips(self):
        tips_data = self.data_manager.read_data('tips.txt')
        tips = []
        for tip_data in tips_data:
            if len(tip_data) == 5:
                tips.append({
                    'id': tip_data[0],
                    'title': tip_data[1],
                    'content': tip_data[2],
                    'author': tip_data[3],
                    'date': tip_data[4]
                })
        return tips

    def submit_new_tip(self, title, content, author):
        tip_id = str(uuid.uuid4())
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_manager.append_data('tips.txt', [tip_id, title, content, author, date])
        return True

    def get_all_resources(self):
        resources_data = self.data_manager.read_data('resources.txt')
        resources = []
        for resource_data in resources_data:
            if len(resource_data) == 6:
                resources.append({
                    'id': resource_data[0],
                    'title': resource_data[1],
                    'url': resource_data[2],
                    'description': resource_data[3],
                    'author': resource_data[4],
                    'date': resource_data[5]
                })
        return resources

    def add_new_resource(self, title, url, description, author):
        resource_id = str(uuid.uuid4())
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_manager.append_data('resources.txt', [resource_id, title, url, description, author, date])
        return True

    def get_all_forum_posts(self):
        forum_data = self.data_manager.read_data('forum.txt')
        posts = {}
        for item in forum_data:
            if len(item) >= 5: # Post: id|title|content|author|date
                post_id = item[0]
                if post_id not in posts:
                    posts[post_id] = {
                        'id': post_id,
                        'title': item[1],
                        'content': item[2],
                        'author': item[3],
                        'date': item[4],
                        'replies': []
                    }
            if len(item) == 7 and item[0].startswith('reply_'): # Reply: reply_id|parent_post_id|content|author|date
                reply_id = item[0]
                parent_post_id = item[1]
                if parent_post_id in posts:
                    posts[parent_post_id]['replies'].append({
                        'id': reply_id,
                        'content': item[2],
                        'author': item[3],
                        'date': item[4]
                    })
        return list(posts.values())

    def create_forum_post(self, title, content, author):
        post_id = str(uuid.uuid4())
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_manager.append_data('forum.txt', [post_id, title, content, author, date])
        return True

    def add_forum_reply(self, post_id, reply_content, author):
        reply_id = "reply_" + str(uuid.uuid4())
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_manager.append_data('forum.txt', [reply_id, post_id, reply_content, author, date])
        return True

    def submit_contact_form(self, user, subject, message):
        ticket_id = str(uuid.uuid4())
        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data_manager.append_data('support_tickets.txt', [ticket_id, user, subject, message, date])
        return True

eco_app = EcoFriendlyApp()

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
        if eco_app.login_user(username, password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        if eco_app.register_user(username, password, email):
            return redirect(url_for('login', message='Registration successful! Please log in.'))
        else:
            return render_template('register.html', error='Username already exists.')
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'])

@app.route('/tips')
def tips():
    if 'username' not in session:
        return redirect(url_for('login'))
    all_tips = eco_app.get_all_tips()
    return render_template('tips.html', tips=all_tips)

@app.route('/submit_tip', methods=['GET', 'POST'])
def submit_tip():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = session['username']
        if eco_app.submit_new_tip(title, content, author):
            return redirect(url_for('tips', message='Tip submitted successfully!'))
        else:
            return render_template('submit_tip.html', error='Failed to submit tip.')
    return render_template('submit_tip.html')

@app.route('/resources')
def resources():
    if 'username' not in session:
        return redirect(url_for('login'))
    all_resources = eco_app.get_all_resources()
    return render_template('resources.html', resources=all_resources)

@app.route('/add_resource', methods=['GET', 'POST'])
def add_resource():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        url = request.form['url']
        description = request.form['description']
        author = session['username']
        if eco_app.add_new_resource(title, url, description, author):
            return redirect(url_for('resources', message='Resource added successfully!'))
        else:
            return render_template('add_resource.html', error='Failed to add resource.')
    return render_template('add_resource.html')

@app.route('/forum')
def forum():
    if 'username' not in session:
        return redirect(url_for('login'))
    all_posts = eco_app.get_all_forum_posts()
    return render_template('forum.html', posts=all_posts)

@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        author = session['username']
        if eco_app.create_forum_post(title, content, author):
            return redirect(url_for('forum', message='Post created successfully!'))
        else:
            return render_template('create_post.html', error='Failed to create post.')
    return render_template('create_post.html')

@app.route('/reply_post/<post_id>', methods=['POST'])
def reply_post(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    reply_content = request.form['reply_content']
    author = session['username']
    if eco_app.add_forum_reply(post_id, reply_content, author):
        return redirect(url_for('forum', message='Reply added successfully!'))
    else:
        return redirect(url_for('forum', error='Failed to add reply.'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']
    user_profile = eco_app.get_user_profile(username)
    if request.method == 'POST':
        email = request.form['email']
        bio = request.form['bio']
        if eco_app.update_user_profile(username, email, bio):
            return render_template('profile.html', user=eco_app.get_user_profile(username), message='Profile updated successfully!')
        else:
            return render_template('profile.html', user=user_profile, error='Failed to update profile.')
    return render_template('profile.html', user=user_profile)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        subject = request.form['subject']
        message = request.form['message']
        user = session['username']
        if eco_app.submit_contact_form(user, subject, message):
            return render_template('contact.html', message='Your message has been sent to support!')
        else:
            return render_template('contact.html', error='Failed to send message.')
    return render_template('contact.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login', message='You have been logged out.'))

if __name__ == '__main__':
    # Ensure data files exist
    for filename in ["users.txt", "tips.txt", "resources.txt", "forum.txt", "support_tickets.txt"]:
        if not os.path.exists(filename):
            open(filename, 'a').close() # Create empty file
    app.run(port=8088, debug=False)
