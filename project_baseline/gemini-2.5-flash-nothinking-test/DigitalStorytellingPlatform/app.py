from flask import Flask, render_template, request, redirect, url_for, flash
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Needed for flash messages

USERS_FILE = 'data/users.txt'
STORIES_FILE = 'data/stories.txt'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

# Pre-populate some test user data if files are empty
def initialize_data():
    if not os.path.exists(USERS_FILE) or os.stat(USERS_FILE).st_size == 0:
        with open(USERS_FILE, 'w') as f:
            f.write("testuser1:password1:test1@example.com\n")
            f.write("testuser2:password2:test2@example.com\n")
            f.write("admin:admin:admin@example.com\n")
    if not os.path.exists(STORIES_FILE) or os.stat(STORIES_FILE).st_size == 0:
        with open(STORIES_FILE, 'w') as f:
            f.write("testuser1::My First Story::This is the content of my very first story. It's quite exciting to write!\n")
            f.write("testuser1::A Tale of Two Cities::It was the best of times, it was the worst of times...\n")
            f.write("testuser2::The Lonely Mountain::Deep in the earth, where gold gleamed, lived a fearsome dragon.\n")

initialize_data()

def load_users():
    users = {}
    with open(USERS_FILE, 'r') as f:
        for line in f:
            try:
                username, password, email = line.strip().split(':')
                users[username] = {'password': password, 'email': email}
            except ValueError:
                # Handle malformed lines gracefully
                print(f"Warning: Malformed user data line: {line.strip()}")
                continue
    return users

def save_user(username, password, email):
    with open(USERS_FILE, 'a') as f:
        f.write(f"{username}:{password}:{email}\n")

def load_stories():
    stories = []
    with open(STORIES_FILE, 'r') as f:
        for line in f:
            try:
                parts = line.strip().split('::', 3) # Split by '::' into at most 4 parts
                if len(parts) == 4:
                    story_id, username, title, content = parts
                    stories.append({'id': int(story_id), 'username': username, 'title': title, 'content': content})
                elif len(parts) == 3: # For backward compatibility with initial data without ID
                    username, title, content = parts
                    stories.append({'id': len(stories) + 1, 'username': username, 'title': title, 'content': content})
                else:
                    print(f"Warning: Malformed story data line: {line.strip()}")
            except ValueError:
                print(f"Warning: Malformed story data line (ID conversion error): {line.strip()}")
                continue
    return stories

def save_stories(stories_list):
    with open(STORIES_FILE, 'w') as f:
        for story in stories_list:
            f.write(f"{story['id']}::{story['username']}::{story['title']}::{story['content']}\n")

def get_next_story_id():
    stories = load_stories()
    if not stories:
        return 1
    return max(story['id'] for story in stories) + 1

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username]['password'] == password:
            flash('Login successful!', 'success')
            return redirect(url_for('story_creation', username=username))
        else:
            flash('Invalid username or password', 'danger')
            return render_template('login.html', username=username) # Pass username back to form
    return render_template('login.html', username='') # Empty username initially

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']

        users = load_users()
        if username in users:
            flash('Username already exists. Please choose a different one.', 'danger')
        else:
            save_user(username, password, email)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/story_creation/<username>', methods=['GET', 'POST'])
def story_creation(username):
    user_stories = [story for story in load_stories() if story['username'] == username]
    
    if request.method == 'POST':
        story_id = request.form.get('story_id')
        title = request.form['title']
        content = request.form['content']

        all_stories = load_stories()

        if story_id and int(story_id) > 0:  # Editing existing story
            story_id = int(story_id)
            found = False
            for i, story in enumerate(all_stories):
                if story['id'] == story_id and story['username'] == username:
                    all_stories[i]['title'] = title
                    all_stories[i]['content'] = content
                    found = True
                    break
            if found:
                flash('Story updated successfully!', 'success')
            else:
                flash('Error: Story not found or you do not have permission to edit.', 'danger')
        else:  # Creating new story
            new_story_id = get_next_story_id()
            all_stories.append({'id': new_story_id, 'username': username, 'title': title, 'content': content})
            flash('New story saved successfully!', 'success')
        
        save_stories(all_stories)
        return redirect(url_for('story_creation', username=username)) # Redirect to refresh story list

    return render_template('story_creation.html', username=username, user_stories=user_stories)

if __name__ == '__main__':
    app.run(debug=True)