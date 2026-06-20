from flask import Flask, render_template, request, redirect, url_for, session
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key'  # Needed for session management

# --- Data File Paths ---
USERS_FILE = 'data/users.txt'
HEALTH_TIPS_FILE = 'data/health_tips.txt'
FEEDBACK_FILE = 'data/feedback.txt'

# --- Ensure Data Directories and Files Exist ---
def init_data_files():
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f:
            # Pre-populate with test users: username,password,email
            f.write("testuser1,password123,test1@example.com\n")
            f.write("testuser2,abc456,test2@example.com\n")
            f.write("admin,adminpass,admin@example.com\n")
    if not os.path.exists(HEALTH_TIPS_FILE):
        with open(HEALTH_TIPS_FILE, 'w') as f:
            # Pre-populate with test health tips: date,tip_title,tip_content
            f.write("2023-01-01,Start Your Day Right,Drink a glass of water first thing in the morning to kickstart your metabolism and hydration.\n")
            f.write("2023-01-02,Move Your Body,Aim for at least 30 minutes of moderate-intensity exercise most days of the week.\n")
            f.write("2023-01-03,Mindful Eating,Pay attention to what you eat, eat slowly, and savor your food to improve digestion and satisfaction.\n")
            f.write("2023-01-04,Prioritize Sleep,Get 7-9 hours of quality sleep each night to support overall health and well-being.\n")
            f.write("2023-01-05,Stay Hydrated,Carry a water bottle and sip throughout the day to stay well-hydrated.\n")
    if not os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, 'w') as f:
            # Pre-populate with test feedback: username,tip_date,feedback_text,timestamp
            f.write("testuser1,2023-01-01,Great tip, very helpful!,2023-01-01 10:00:00\n")
            f.write("testuser2,2023-01-03,I found this tip insightful.,2023-01-03 15:30:00\n")

init_data_files()

# --- Helper Functions for Data Handling ---
def load_users():
    users = {}
    with open(USERS_FILE, 'r') as f:
        for line in f:
            username, password, email = line.strip().split(',')
            users[username] = {'password': password, 'email': email}
    return users

def save_user(username, password, email):
    with open(USERS_FILE, 'a') as f:
        f.write(f"{username},{password},{email}\n")

def load_health_tips():
    tips = []
    with open(HEALTH_TIPS_FILE, 'r') as f:
        for line in f:
            parts = line.strip().split(',', 2) # Split only at the first two commas
            if len(parts) == 3:
                date_str, title, content = parts
                tips.append({'date': date_str, 'title': title, 'content': content})
    # Sort tips by date in ascending order
    tips.sort(key=lambda x: datetime.strptime(x['date'], '%Y-%m-%d'))
    return tips

def load_feedback():
    feedback_data = []
    with open(FEEDBACK_FILE, 'r') as f:
        for line in f:
            parts = line.strip().split(',', 3) # Split into 4 parts
            if len(parts) == 4:
                username, tip_date, feedback_text, timestamp = parts
                feedback_data.append({
                    'username': username,
                    'tip_date': tip_date,
                    'feedback_text': feedback_text,
                    'timestamp': timestamp
                })
    return feedback_data

def save_feedback(username, tip_date, feedback_text):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(FEEDBACK_FILE, 'a') as f:
        f.write(f"{username},{tip_date},{feedback_text},{timestamp}\n")

# --- Routes ---

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('daily_tip'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username]['password'] == password:
            session['username'] = username
            return redirect(url_for('daily_tip'))
        else:
            return render_template('login.html', error='Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        users = load_users()
        if username in users:
            return render_template('register.html', error='Username already exists.')
        else:
            save_user(username, password, email)
            session['username'] = username
            return redirect(url_for('daily_tip'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/daily_tip')
def daily_tip():
    if 'username' not in session:
        return redirect(url_for('login'))

    tips = load_health_tips()
    if not tips:
        return render_template('daily_tip.html', tip=None, message="No health tips available yet.")

    today_str = datetime.now().strftime('%Y-%m-%d')
    current_tip_index = -1
    for i, tip in enumerate(tips):
        if tip['date'] == today_str:
            current_tip_index = i
            break

    # If today's tip is not found, default to the most recent one or the first one
    if current_tip_index == -1:
        # Find the latest tip whose date is less than or equal to today
        found_latest = False
        for i in range(len(tips) - 1, -1, -1): # Iterate backwards
            tip_date_obj = datetime.strptime(tips[i]['date'], '%Y-%m-%d').date()
            if tip_date_obj <= datetime.now().date():
                current_tip_index = i
                found_latest = True
                break
        if not found_latest and tips: # If no tip is <= today, show the very first one
             current_tip_index = 0
        elif not tips: # No tips at all
            return render_template('daily_tip.html', tip=None, message="No health tips available yet.")


    tip = tips[current_tip_index]
    is_first_tip = current_tip_index == 0
    is_last_tip = current_tip_index == len(tips) - 1

    return render_template('daily_tip.html', tip=tip, current_index=current_tip_index,
                           total_tips=len(tips), is_first_tip=is_first_tip, is_last_tip=is_last_tip)

@app.route('/tip/<int:index>')
def view_specific_tip(index):
    if 'username' not in session:
        return redirect(url_for('login'))

    tips = load_health_tips()
    if not tips or not (0 <= index < len(tips)):
        return redirect(url_for('daily_tip')) # Redirect to daily tip if index is out of bounds

    tip = tips[index]
    is_first_tip = index == 0
    is_last_tip = index == len(tips) - 1

    return render_template('daily_tip.html', tip=tip, current_index=index,
                           total_tips=len(tips), is_first_tip=is_first_tip, is_last_tip=is_last_tip)

@app.route('/tips_archive')
def tips_archive():
    if 'username' not in session:
        return redirect(url_for('login'))

    tips = load_health_tips()
    # Sort tips in descending order for archive view (most recent first)
    tips.sort(key=lambda x: datetime.strptime(x['date'], '%Y-%m-%d'), reverse=True)
    return render_template('tips_archive.html', tips=tips)

@app.route('/search_tips', methods=['GET'])
def search_tips():
    if 'username' not in session:
        return redirect(url_for('login'))

    query = request.args.get('query', '').lower()
    all_tips = load_health_tips()
    filtered_tips = []
    if query:
        for tip in all_tips:
            if query in tip['title'].lower() or query in tip['content'].lower() or query in tip['date'].lower():
                filtered_tips.append(tip)
    else:
        filtered_tips = all_tips # If no query, show all tips

    # Sort results for search view (most recent first)
    filtered_tips.sort(key=lambda x: datetime.strptime(x['date'], '%Y-%m-%d'), reverse=True)
    return render_template('tips_archive.html', tips=filtered_tips, search_query=query)

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        tip_date = request.form['tip_date']
        feedback_text = request.form['feedback_text']
        username = session['username']
        save_feedback(username, tip_date, feedback_text)
        return render_template('feedback.html', message='Feedback submitted successfully!', current_feedback=load_feedback())
    
    # For GET request, display existing feedback
    current_feedback = load_feedback()
    return render_template('feedback.html', current_feedback=current_feedback)

if __name__ == '__main__':
    app.run(debug=True)
