from flask import Flask, render_template, request, redirect, url_for, session
import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key' # In a real app, use a strong, random key

# --- Data Storage Functions ---

def load_users():
    """Loads user data from users.txt."""
    users = {}
    try:
        with open('users.txt', 'r') as f:
            for line in f:
                username, password = line.strip().split(',')
                users[username] = password
    except FileNotFoundError:
        pass # File will be created on first registration
    return users

def save_user(username, password):
    """Saves a new user to users.txt."""
    with open('users.txt', 'a') as f:
        f.write(f"{username},{password}\n")

def load_charities():
    """Loads charity data from charities.txt."""
    charities = []
    try:
        with open('charities.txt', 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                name = parts[0]
                mission = parts[1]
                projects = [p.strip() for p in parts[2:]] # Projects can be multiple, separated by comma in file
                charities.append({
                    'name': name,
                    'mission': mission,
                    'projects': projects
                })
    except FileNotFoundError:
        pass
    return charities

def load_donations():
    """Loads donation data from donations.txt."""
    donations = []
    try:
        with open('donations.txt', 'r') as f:
            for line in f:
                username, charity_name, amount, date = line.strip().split(',')
                donations.append({
                    'username': username,
                    'charity_name': charity_name,
                    'amount': float(amount),
                    'date': date
                })
    except FileNotFoundError:
        pass
    return donations

def save_donation(username, charity_name, amount):
    """Saves a new donation to donations.txt."""
    current_date = datetime.date.today().strftime("%Y-%m-%d")
    with open('donations.txt', 'a') as f:
        f.write(f"{username},{charity_name},{amount},{current_date}\n")

# --- Routes ---

@app.route('/')
def index():
    """Redirects to the login page."""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handles user login."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles new user registration."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users:
            return render_template('register.html', error='Username already exists')
        else:
            save_user(username, password)
            return render_template('register.html', success='Registration successful! Please login.', error=None)
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    """Displays the user's dashboard with charities and donation history."""
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    charities = load_charities()
    all_donations = load_donations()
    user_donations = [d for d in all_donations if d['username'] == username]

    return render_template('dashboard.html', username=username, charities=charities, donations=user_donations)

@app.route('/charity/<int:charity_id>', methods=['GET', 'POST'])
def charity_details(charity_id):
    """Displays details of a specific charity and handles donations."""
    if 'username' not in session:
        return redirect(url_for('login'))

    charities = load_charities()
    if not (0 <= charity_id < len(charities)):
        return redirect(url_for('dashboard')) # Invalid charity ID

    charity = charities[charity_id]
    message = None
    message_type = None

    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            if amount <= 0:
                message = "Donation amount must be positive."
                message_type = "error"
            else:
                save_donation(session['username'], charity['name'], amount)
                message = f"Thank you for your ${amount:.2f} donation to {charity['name']}!"
                message_type = "success"
        except ValueError:
            message = "Invalid amount. Please enter a number."
            message_type = "error"
        
        return render_template('charity_details.html', charity=charity, charity_id=charity_id, message=message, message_type=message_type)

    return render_template('charity_details.html', charity=charity, charity_id=charity_id, message=None, message_type=None)

@app.route('/logout')
def logout():
    """Logs the user out."""
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    # Ensure data files exist, create if not
    for filename in ['users.txt', 'charities.txt', 'donations.txt']:
        try:
            with open(filename, 'x') as f:
                if filename == 'users.txt':
                    f.write("user1,pass1\nuser2,pass2\nadmin,admin\n")
                elif filename == 'charities.txt':
                    f.write("Charity A,To help those in need.,Project Alpha: Providing food. Project Beta: Building shelters.\n")
                    f.write("Charity B,To protect the environment.,Project Green: Planting trees. Project Clean: Beach cleanups.\n")
                    f.write("Charity C,To promote education.,Project Learn: School supplies. Project Teach: Tutoring programs.\n")
        except FileExistsError:
            pass # File already exists

    app.run(debug=True)