from flask import Flask, render_template, request, redirect, url_for, session, flash
from user_manager import UserManager
from book_searcher import BookSearcher
from reading_list_manager import ReadingListManager
import os

app = Flask(__name__)
app.secret_key = os.urandom(24) # A strong secret key for session management

user_manager = UserManager()
book_searcher = BookSearcher()
reading_list_manager = ReadingListManager()

def login_required(f):
    """Decorator to check if user is logged in."""
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in to access this page.', 'info')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__ # Preserve original function name
    return decorated_function

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = user_manager.authenticate_user(username, password)
        if user:
            session['username'] = user.get_username()
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if not username or not password:
            flash('Username and password cannot be empty.', 'error')
        elif user_manager.register_user(username, password):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username already exists. Please choose a different one.', 'error')
    return render_template('registration.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    query = request.args.get('query', '')
    books = []
    if query:
        books = book_searcher.search_books(query)
    else:
        # If no query, display all books or a default set
        books = list(book_searcher._load_books().values()) # Access internal method for simplicity in demo
    return render_template('dashboard.html', books=books, query=query)

@app.route('/book/<book_id>')
@login_required
def book_details(book_id):
    book = book_searcher.get_book_by_id(book_id)
    return render_template('book_details.html', book=book)

@app.route('/add_to_reading_list/<book_id>')
@login_required
def add_to_reading_list(book_id):
    username = session['username']
    book = book_searcher.get_book_by_id(book_id)
    if not book:
        flash('Book not found.', 'error')
        return redirect(url_for('dashboard'))

    if reading_list_manager.add_book_to_list(username, book_id):
        flash(f'"{book.get_title()}" added to your reading list!', 'success')
    else:
        flash(f'"{book.get_title()}" is already in your reading list.', 'info')
    return redirect(url_for('book_details', book_id=book_id))

@app.route('/reading_list')
@login_required
def reading_list():
    username = session['username']
    user_reading_list = reading_list_manager.get_reading_list(username)
    book_ids = user_reading_list.get_book_ids()
    
    reading_list_books = []
    for book_id in book_ids:
        book = book_searcher.get_book_by_id(book_id)
        if book:
            reading_list_books.append(book)
    
    return render_template('reading_list.html', reading_list_books=reading_list_books)

if __name__ == '__main__':
    app.run(port=8092, debug=False)
