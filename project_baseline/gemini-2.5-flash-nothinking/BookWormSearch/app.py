from flask import Flask, render_template, request, redirect, url_for, session
import os
import urllib.parse

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # Replace with a strong secret key

USERS_FILE = 'data/users.txt'
BOOKS_FILE = 'data/books.txt'
READING_LISTS_DIR = 'data/reading_lists'

# Ensure data directories and files exist
if not os.path.exists('data'):
    os.makedirs('data')
if not os.path.exists(READING_LISTS_DIR):
    os.makedirs(READING_LISTS_DIR)
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, 'w') as f:
        pass # Create an empty file
if not os.path.exists(BOOKS_FILE):
    with open(BOOKS_FILE, 'w') as f:
        pass # Create an empty file


class User:
    def __init__(self, username, password):
        self.username = username
        self.password = password

    @staticmethod
    def get_all():
        users = []
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                for line in f:
                    if line.strip():
                        username, password = line.strip().split(',')
                        users.append(User(username, password))
        return users

    @staticmethod
    def find_by_username(username):
        for user in User.get_all():
            if user.username == username:
                return user
        return None

    def save(self):
        with open(USERS_FILE, 'a') as f:
            f.write(f"{self.username},{self.password}\n")


class Book:
    def __init__(self, title, author, summary):
        self.title = title
        self.author = author
        self.summary = summary

    @staticmethod
    def get_all():
        books = []
        if os.path.exists(BOOKS_FILE):
            with open(BOOKS_FILE, 'r') as f:
                for line in f:
                    if line.strip():
                        try:
                            title, author, summary = line.strip().split(',', 2)
                            books.append(Book(title, author, summary))
                        except ValueError:
                            print(f"Skipping malformed book entry: {line.strip()}")
        return books

    @staticmethod
    def find_by_title(title):
        for book in Book.get_all():
            if book.title == title:
                return book
        return None

    def save(self):
        # This app's functionality only loads books, not saves new ones via the UI.
        # This method is included for completeness if that functionality were added.
        with open(BOOKS_FILE, 'a') as f:
            f.write(f"{self.title},{self.author},{self.summary}\n")


class ReadingList:
    def __init__(self, username):
        self.username = username
        self.file_path = os.path.join(READING_LISTS_DIR, f"{username}_reading_list.txt")
        self.books = self._load_reading_list()

    def _load_reading_list(self):
        reading_list_books = []
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                for line in f:
                    if line.strip():
                        reading_list_books.append(line.strip())
        return reading_list_books

    def add_book(self, book_title):
        if book_title not in self.books:
            self.books.append(book_title)
            self._save_reading_list()

    def remove_book(self, book_title):
        if book_title in self.books:
            self.books.remove(book_title)
            self._save_reading_list()

    def _save_reading_list(self):
        with open(self.file_path, 'w') as f:
            for book_title in self.books:
                f.write(f"{book_title}\n")


# Helper to check if user is logged in
def login_required(f):
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__ # Important for Flask to recognize endpoints
    return wrapper


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            return render_template('register.html', message='Username and password cannot be empty.')

        if User.find_by_username(username):
            return render_template('register.html', message='Username already exists.')
        
        # Simple validation for username
        if ',' in username or ' ' in username:
            return render_template('register.html', message='Username cannot contain commas or spaces.')

        new_user = User(username, password)
        new_user.save()
        return redirect(url_for('login', message='Registration successful! Please log in.'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.find_by_username(username)

        if user and user.password == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', message='Invalid username or password.')
    
    # Message from redirect (e.g., successful registration)
    message = request.args.get('message')
    return render_template('login.html', message=message)


@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    return redirect(url_for('login', message='You have been logged out.'))


@app.route('/dashboard')
@login_required
def dashboard():
    username = session['username']
    query = request.args.get('query', '').lower()
    
    all_books = Book.get_all()
    
    if query:
        filtered_books = [
            book for book in all_books 
            if query in book.title.lower() or 
               query in book.author.lower() or 
               query in book.summary.lower()
        ]
        books_to_display = filtered_books
    else:
        books_to_display = all_books

    return render_template('dashboard.html', username=username, books=books_to_display, query=query)


@app.route('/book_details/<path:book_title>')
@login_required
def book_details(book_title):
    decoded_title = urllib.parse.unquote(book_title)
    book = Book.find_by_title(decoded_title)
    if not book:
        return "Book not found", 404
    return render_template('book_details.html', book=book)


@app.route('/add_to_reading_list', methods=['POST'])
@login_required
def add_to_reading_list():
    username = session['username']
    book_title = request.form['book_title']
    
    reading_list = ReadingList(username)
    reading_list.add_book(book_title)
    
    return redirect(url_for('reading_list'))


@app.route('/reading_list')
@login_required
def reading_list():
    username = session['username']
    reading_list_obj = ReadingList(username)
    return render_template('reading_list.html', reading_list=reading_list_obj.books)


@app.route('/remove_from_reading_list', methods=['POST'])
@login_required
def remove_from_reading_list():
    username = session['username']
    book_title = request.form['book_title']

    reading_list = ReadingList(username)
    reading_list.remove_book(book_title)

    return redirect(url_for('reading_list'))


if __name__ == '__main__':
    app.run(debug=True)