from flask import Flask, render_template, request, redirect, url_for, session, flash
from storage import Storage
import os

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-random-key"

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
storage = Storage(data_dir=DATA_DIR)

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if not username or not password:
            flash("Please enter username and password.", "error")
            return render_template('login.html')
        if storage.authenticate_user(username, password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password.", "error")
            return render_template('login.html')
    else:
        return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        password2 = request.form.get('password2', '').strip()
        if not username or not password:
            flash("Username and password cannot be empty.", "error")
            return render_template('register.html')
        if password != password2:
            flash("Passwords do not match.", "error")
            return render_template('register.html')
        created = storage.add_user(username, password)
        if not created:
            flash("Username already exists. Choose a different username.", "error")
            return render_template('register.html')
        flash("Registration successful. Please log in.", "info")
        return redirect(url_for('login'))
    else:
        return render_template('register.html')

def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrapped(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapped

@app.route('/dashboard')
@login_required
def dashboard():
    username = session['username']
    charities = storage.load_charities()
    donations = storage.get_user_donations(username)
    total = sum(d['amount'] for d in donations)
    return render_template('dashboard.html', username=username, charities=charities, donations=donations, total=total)

@app.route('/charity/<int:charity_id>', methods=['GET', 'POST'])
@login_required
def charity_detail(charity_id):
    charity = storage.get_charity(charity_id)
    if charity is None:
        flash("Charity not found.", "error")
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        amount_str = request.form.get('amount', '').strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError()
        except:
            flash("Please enter a valid donation amount.", "error")
            return redirect(url_for('charity_detail', charity_id=charity_id))
        storage.record_donation(session['username'], charity_id, amount)
        flash("Thank you for your donation!", "info")
        return redirect(url_for('charity_detail', charity_id=charity_id))
    else:
        total_received = storage.get_total_donations_for_charity(charity_id)
        return render_template('charity.html', charity=charity, total_received=total_received)

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

if __name__ == '__main__':
    # Ensure data files exist before running
    storage.ensure_files_exist()
    app.run(host='0.0.0.0', port=5000, debug=True)