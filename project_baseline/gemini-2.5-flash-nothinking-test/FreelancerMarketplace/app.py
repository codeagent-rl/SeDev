from flask import Flask, render_template, request, redirect, url_for, session
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

# --- Data Storage Paths ---
USERS_FILE = 'data/users.txt'
FREELANCERS_FILE = 'data/freelancers.txt'
PROJECTS_FILE = 'data/projects.txt'

# --- Helper Functions for Data Storage ---
def load_data(filepath):
    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()
            # Each line is a JSON object
            return [json.loads(line.strip()) for line in lines if line.strip()]
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_data(filepath, data):
    with open(filepath, 'w') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')

# --- Pre-populate Test Data (if files don't exist or are empty) ---
def initialize_data():
    # Users
    users = load_data(USERS_FILE)
    if not users:
        test_users = [
            {"username": "user1", "password": "password1", "email": "user1@example.com"},
            {"username": "user2", "password": "password2", "email": "user2@example.com"}
        ]
        save_data(USERS_FILE, test_users)

    # Freelancers
    freelancers = load_data(FREELANCERS_FILE)
    if not freelancers:
        test_freelancers = [
            {"id": 1, "name": "Alice Smith", "skill": "Web Development", "rate": 50, "bio": "Experienced full-stack developer."},
            {"id": 2, "name": "Bob Johnson", "skill": "Graphic Design", "rate": 45, "bio": "Creative graphic designer with a passion for branding."},
            {"id": 3, "name": "Charlie Brown", "skill": "Content Writing", "rate": 30, "bio": "Professional content writer for blogs and websites."}
        ]
        save_data(FREELANCERS_FILE, test_freelancers)

    # Projects
    projects = load_data(PROJECTS_FILE)
    if not projects:
        test_projects = [
            {"id": 101, "name": "E-commerce Website", "description": "Develop a responsive e-commerce platform.", "assigned_freelancer_id": 1, "status": "In Progress"},
            {"id": 102, "name": "Logo Design", "description": "Create a new logo for a startup company.", "assigned_freelancer_id": 2, "status": "Pending"},
            {"id": 103, "name": "Blog Articles", "description": "Write 5 articles on technology trends.", "assigned_freelancer_id": 3, "status": "Completed"}
        ]
        save_data(PROJECTS_FILE, test_projects)

# Initialize data when the app starts
with app.app_context():
    initialize_data()

# --- Routes ---

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_data(USERS_FILE)
        user = next((u for u in users if u['username'] == username and u['password'] == password), None)
        if user:
            session['username'] = user['username']
            session['email'] = user['email']
            return redirect(url_for('home'))
        else:
            return render_template('login.html', message='Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']

        users = load_data(USERS_FILE)
        if any(u['username'] == username for u in users):
            return render_template('register.html', message='Username already exists.')
        
        new_user = {"username": username, "password": password, "email": email}
        users.append(new_user)
        save_data(USERS_FILE, users)
        return render_template('register.html', message='Registration successful! Please log in.')
    return render_template('register.html')

@app.route('/home')
def home():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('home.html', username=session['username'])

@app.route('/search_freelancers', methods=['GET'])
def search_freelancers():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    query = request.args.get('query', '').lower()
    freelancers = load_data(FREELANCERS_FILE)
    
    if query:
        search_results = [f for f in freelancers if query in f['name'].lower()]
    else:
        search_results = freelancers # Show all if no query
        
    return render_template('search_results.html', query=query, freelancers=search_results)

@app.route('/freelancer/<int:freelancer_id>')
def view_freelancer(freelancer_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    freelancers = load_data(FREELANCERS_FILE)
    freelancer = next((f for f in freelancers if f['id'] == freelancer_id), None)
    
    if freelancer:
        return render_template('freelancer_profile.html', freelancer=freelancer)
    else:
        return "Freelancer not found", 404

@app.route('/manage_projects')
def manage_projects():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    projects = load_data(PROJECTS_FILE)
    freelancers = load_data(FREELANCERS_FILE)
    
    # Map freelancer ID to name for display
    freelancer_map = {f['id']: f['name'] for f in freelancers}
    for project in projects:
        project['assigned_freelancer_name'] = freelancer_map.get(project.get('assigned_freelancer_id'))
        
    return render_template('manage_projects.html', projects=projects, freelancers=freelancers)

@app.route('/create_project', methods=['GET', 'POST'])
def create_project():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    freelancers = load_data(FREELANCERS_FILE)
    
    if request.method == 'POST':
        project_name = request.form['project_name']
        description = request.form['description']
        assigned_freelancer_id = int(request.form['assigned_freelancer_id'])
        
        projects = load_data(PROJECTS_FILE)
        new_project_id = max([p['id'] for p in projects]) + 1 if projects else 1
        
        new_project = {
            "id": new_project_id,
            "name": project_name,
            "description": description,
            "assigned_freelancer_id": assigned_freelancer_id,
            "status": "Pending" # Default status
        }
        projects.append(new_project)
        save_data(PROJECTS_FILE, projects)
        return redirect(url_for('manage_projects'))
        
    return render_template('create_project.html', freelancers=freelancers)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    current_username = session['username']
    users = load_data(USERS_FILE)
    user = next((u for u in users if u['username'] == current_username), None)
    
    if request.method == 'POST':
        new_username = request.form['username']
        new_email = request.form['email']
        
        if user:
            # Check if new username already exists and is not the current user's username
            if any(u['username'] == new_username and u['username'] != current_username for u in users):
                return render_template('profile.html', user=user, message='Username already taken by another user.', msg_type='error')

            user['username'] = new_username
            user['email'] = new_email
            save_data(USERS_FILE, users)
            session['username'] = new_username # Update session
            session['email'] = new_email
            return render_template('profile.html', user=user, message='Profile updated successfully!', msg_type='success')
    
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('email', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    import os
    if not os.path.exists('data'):
        os.makedirs('data')
    app.run(debug=True)