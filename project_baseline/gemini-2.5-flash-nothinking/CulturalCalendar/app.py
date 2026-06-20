from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

# --- Data File Paths ---
USERS_FILE = 'data/users.txt'
EVENTS_FILE = 'data/events.txt'
REMINDERS_FILE = 'data/reminders.txt'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

# --- Helper Functions for Data Management ---

def load_data(filepath):
    """Loads data from a text file, parsing each line as a dictionary."""
    data = []
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            for line in f:
                try:
                    record = eval(line.strip())  # Safely evaluate dictionary string
                    data.append(record)
                except (SyntaxError, ValueError) as e:
                    print(f"Error parsing line in {filepath}: {line.strip()} - {e}")
    return data

def save_data(filepath, data):
    """Saves a list of dictionaries to a text file, one dictionary per line."""
    with open(filepath, 'w') as f:
        for record in data:
            f.write(str(record) + '\n')

def get_next_id(filepath):
    """Generates the next ID for a record type."""
    data = load_data(filepath)
    if not data:
        return 1
    return max(record.get('id', 0) for record in data) + 1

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

        users = load_data(USERS_FILE)
        if any(user['username'] == username for user in users):
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('register.html')

        new_user = {'id': get_next_id(USERS_FILE), 'username': username, 'password': password}
        users.append(new_user)
        save_data(USERS_FILE, users)
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        users = load_data(USERS_FILE)
        user = next((u for u in users if u['username'] == username and u['password'] == password), None)

        if user:
            session['username'] = user['username']
            session['user_id'] = user['id']
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('user_id', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    events = load_data(EVENTS_FILE)
    
    # Simple search implementation
    search_query = request.args.get('search', '').lower()
    category_filter = request.args.get('category', '').lower()
    date_filter = request.args.get('date', '')

    filtered_events = []
    for event in events:
        match_search = search_query in event.get('name', '').lower() or \
                       search_query in event.get('description', '').lower() or \
                       search_query in event.get('location', '').lower()
        match_category = not category_filter or category_filter in event.get('category', '').lower()
        match_date = not date_filter or date_filter == event.get('date', '') # Assuming date format is consistent

        if match_search and match_category and match_date:
            filtered_events.append(event)
    
    # Get unique categories for filter dropdown
    all_categories = sorted(list(set(e.get('category') for e in events if e.get('category'))))

    return render_template('dashboard.html', events=filtered_events, 
                           all_categories=all_categories,
                           current_search=request.args.get('search', ''),
                           current_category=request.args.get('category', ''),
                           current_date=request.args.get('date', ''))


@app.route('/event/<int:event_id>')
def event_details(event_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    events = load_data(EVENTS_FILE)
    event = next((e for e in events if e['id'] == event_id), None)

    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    user_reminders = load_data(REMINDERS_FILE)
    is_reminded = any(r['user_id'] == session['user_id'] and r['event_id'] == event_id for r in user_reminders)

    return render_template('event_details.html', event=event, is_reminded=is_reminded)

@app.route('/set_reminder/<int:event_id>', methods=['POST'])
def set_reminder(event_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    reminders = load_data(REMINDERS_FILE)

    # Check if reminder already exists
    if any(r['user_id'] == user_id and r['event_id'] == event_id for r in reminders):
        flash('Reminder already set for this event.', 'warning')
        return redirect(url_for('event_details', event_id=event_id))

    new_reminder = {'id': get_next_id(REMINDERS_FILE), 'user_id': user_id, 'event_id': event_id}
    reminders.append(new_reminder)
    save_data(REMINDERS_FILE, reminders)
    flash('Reminder set successfully!', 'success')
    return redirect(url_for('event_details', event_id=event_id))

@app.route('/remove_reminder/<int:event_id>', methods=['POST'])
def remove_reminder(event_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    reminders = load_data(REMINDERS_FILE)
    
    initial_len = len(reminders)
    reminders = [r for r in reminders if not (r['user_id'] == user_id and r['event_id'] == event_id)]
    
    if len(reminders) < initial_len:
        save_data(REMINDERS_FILE, reminders)
        flash('Reminder removed successfully.', 'info')
    else:
        flash('Reminder not found.', 'warning')
    
    return redirect(url_for('event_details', event_id=event_id))

@app.route('/reminders')
def reminders_page():
    if 'username' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    reminders = load_data(REMINDERS_FILE)
    events = load_data(EVENTS_FILE)

    user_reminders = [r for r in reminders if r['user_id'] == user_id]
    
    reminded_events = []
    for r in user_reminders:
        event = next((e for e in events if e['id'] == r['event_id']), None)
        if event:
            reminded_events.append(event)
    
    return render_template('reminders.html', reminded_events=reminded_events)

# --- Initial Data Population (for testing) ---
def initialize_data():
    if not os.path.exists(EVENTS_FILE) or not load_data(EVENTS_FILE):
        sample_events = [
            {'id': 1, 'name': 'Harbin Ice and Snow Festival', 'date': '2024-01-05', 'location': 'Harbin, China', 'category': 'Festival',
             'description': 'A spectacular festival featuring massive ice sculptures and snow carvings. Visitors can explore a magical world of illuminated ice castles, intricate sculptures, and various winter activities.',
             'significance': 'Celebrates winter and ice art, attracting artists and tourists globally.',
             'history': 'Originated in 1963, suspended during the Cultural Revolution, and relaunched in 1985.'},
            {'id': 2, 'name': 'Mardi Gras', 'date': '2025-03-04', 'location': 'New Orleans, USA', 'category': 'Celebration',
             'description': 'A vibrant carnival celebration famous for its parades, elaborate costumes, music, and bead throwing. It marks the last day of feasting before the Lenten season.',
             'significance': 'A pre-Lenten carnival rooted in French Catholic traditions.',
             'history': 'First celebrated in Louisiana in the late 17th century by French explorers.'},
            {'id': 3, 'name': 'Holi Festival', 'date': '2025-03-14', 'location': 'India', 'category': 'Festival',
             'description': 'The "Festival of Colors" is an ancient Hindu festival celebrating the arrival of spring, the triumph of good over evil, and the spreading of joy. Participants throw colored powders and water at each other.',
             'significance': 'Symbolizes the victory of good over evil and the arrival of spring.',
             'history': 'An ancient Hindu festival with origins dating back thousands of years.'},
            {'id': 4, 'name': 'Oktoberfest', 'date': '2024-09-21', 'location': 'Munich, Germany', 'category': 'Festival',
             'description': 'The world\'s largest beer festival and a traveling funfair. It features large beer tents, traditional Bavarian food, music, and amusement rides.',
             'significance': 'A celebration of Bavarian culture, food, and beer.',
             'history': 'First held in 1810 to celebrate the marriage of Crown Prince Ludwig to Princess Therese.'},
            {'id': 5, 'name': 'Day of the Dead (Día de Muertos)', 'date': '2024-11-01', 'location': 'Mexico', 'category': 'Celebration',
             'description': 'A vibrant holiday where families welcome back the souls of their deceased relatives for a brief reunion. It involves altars (ofrendas), marigolds, sugar skulls, and favorite foods of the departed.',
             'significance': 'A celebration of life and death, honoring deceased loved ones.',
             'history': 'Traces its origins to ancient Mesoamerican traditions, particularly Aztec rituals.'},
        ]
        save_data(EVENTS_FILE, sample_events)
        print("Sample events initialized.")

    if not os.path.exists(USERS_FILE) or not load_data(USERS_FILE):
        print("No users found. Please register an account.")

if __name__ == '__main__':
    initialize_data()
    app.run(debug=True)