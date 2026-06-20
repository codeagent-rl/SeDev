import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps

# Data structures
class User:
    def __init__(self, username, password):
        self.__username = username
        self.__password = password

    def get_username(self):
        return self.__username

    def check_password(self, password):
        return self.__password == password

class Book:
    def __init__(self, id, title, author, summary, description):
        self.__id = id
        self.__title = title
        self.__author = author
        self.__summary = summary
        self.__description = description

    def get_id(self):
        return self.__id

    def get_title(self):
        return self.__title

    def get_author(self):
        return self.__author

    def get_summary(self):
        return self.__summary

    def get_description(self):
        return self.__description

# Manager classes
class AuthManager:
    def __init__(self, users_file):
        self.__users_file = users_file
        self.__ensure_file_exists()
        self.__users = self._load_users()

    def __ensure_file_exists(self):
        if not os.path.exists(self.__users_file):
            with open(self.__users_file, 'w') as f:
                pass # Create an empty file

    def _load_users(self):
        users_dict = {}
        with open(self.__users_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('|', 1)
                if len(parts) == 2:
                    username, password = parts
                    users_dict[username] = User(username, password)
        return users_dict

    def _save_users(self):
        with open(self.__users_file, 'w') as f:
            for username, user_obj in self.__users.items():
                f.write(f"{user_obj.get_username()}|{user_obj._User__password}\n") # Accessing private attribute for saving

    def register_user(self, username, password):
        if not username or not password:
            return False # Username and password cannot be empty.

        self.__users = self._load_users() # Reload to ensure latest state
        if username in self.__users:
            return False # Username already exists
        
        self.__users[username] = User(username, password)
        self._save_users()
        return True

    def authenticate_user(self, username, password):
        self.__users = self._load_users() # Reload to ensure latest state
        user = self.__users.get(username)
        if user and user.check_password(password):
            return user
        return None

    def user_exists(self, username):
        self.__users = self._load_users() # Reload to ensure latest state
        return username in self.__users

class BookSearcher:
    def __init__(self, books_file):
        self.__books_file = books_file
        self.__books = {}
        self._load_books()

    def _load_books(self):
        self.__books = {}
        if not os.path.exists(self.__books_file):
            return

        with open(self.__books_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('|', 4)
                if len(parts) == 5:
                    book_id, title, author, summary, description = parts
                    self.__books[book_id] = Book(book_id, title, author, summary, description)

    def get_all_books(self):
        return list(self.__books.values())

    def search_books(self, query):
        query = query.lower()
        results = []
        for book in self.__books.values():
            if (query in book.get_title().lower() or
                query in book.get_author().lower() or
                query in book.get_summary().lower() or
                query in book.get_description().lower()):
                results.append(book)
        return results

    def get_book_by_id(self, book_id):
        return self.__books.get(book_id)
    
    def get_book_by_title(self, title):
        for book in self.__books.values():
            if book.get_title() == title:
                return book
        return None

class ReadingListManager:
    def __init__(self, reading_lists_file):
        self.__reading_lists_file = reading_lists_file
        self.__ensure_file_exists()
        self.__reading_lists = self._load_reading_lists() # {username: [book_id, ...]}

    def __ensure_file_exists(self):
        if not os.path.exists(self.__reading_lists_file):
            with open(self.__reading_lists_file, 'w') as f:
                pass # Create an empty file

    def _load_reading_lists(self):
        reading_lists_dict = {}
        with open(self.__reading_lists_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('|', 1)
                if len(parts) == 2:
                    username, book_id = parts
                    if username not in reading_lists_dict:
                        reading_lists_dict[username] = []
                    reading_lists_dict[username].append(book_id)
        return reading_lists_dict

    def _save_reading_lists(self):
        with open(self.__reading_lists_file, 'w') as f:
            for username, book_ids in self.__reading_lists.items():
                for book_id in book_ids:
                    f.write(f"{username}|{book_id}\n")

    def add_book(self, username, book_id):
        self.__reading_lists = self._load_reading_lists() # Reload to ensure latest state
        if not self.is_book_in_list(username, book_id):
            if username not in self.__reading_lists:
                self.__reading_lists[username] = []
            self.__reading_lists[username].append(book_id)
            self._save_reading_lists()
            return True
        return False

    def remove_book(self, username, book_id):
        self.__reading_lists = self._load_reading_lists() # Reload to ensure latest state
        if self.is_book_in_list(username, book_id):
            self.__reading_lists[username].remove(book_id)
            self._save_reading_lists()
            return True
        return False

    def get_reading_list(self, username):
        self.__reading_lists = self._load_reading_lists() # Reload to ensure latest state
        return self.__reading_lists.get(username, [])

    def is_book_in_list(self, username, book_id):
        self.__reading_lists = self._load_reading_lists() # Reload to ensure latest state
        return book_id in self.__reading_lists.get(username, [])
    
    def remove_from_reading_list(self, username, book_title):
        self.__reading_lists = self._load_reading_lists()
        book_id_to_remove = None
        # Find the book_id corresponding to the book_title
        for book in book_searcher.get_all_books():
            if book.get_title() == book_title:
                book_id_to_remove = book.get_id()
                break

        if book_id_to_remove and self.is_book_in_list(username, book_id_to_remove):
            self.__reading_lists[username].remove(book_id_to_remove)
            self._save_reading_lists()
            return True
        return False


# Flask Application Setup
app = Flask(__name__)
app.secret_key = 'super_secret_key_for_session_management' # Replace with a strong secret key in production

# Initialize manager classes
auth_manager = AuthManager('users.txt')
book_searcher = BookSearcher('books.txt')
reading_list_manager = ReadingListManager('reading_lists.txt')

# Decorator to check if user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = auth_manager.authenticate_user(username, password)
        if user:
            session['username'] = user.get_username()
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if auth_manager.register_user(username, password):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            if not username or not password:
                flash('Username and password cannot be empty.', 'danger')
            else:
                flash('Username already exists. Please choose a different one.', 'danger')
    return render_template('registration.html', username=request.form.get('username', ''))

@app.route('/dashboard')
@login_required
def dashboard():
    query = request.args.get('query', '').strip()
    username = session['username']
    
    if query:
        books = book_searcher.search_books(query)
    else:
        books = book_searcher.get_all_books()
    
    books_with_status = []
    for book in books:
        is_in_reading_list = reading_list_manager.is_book_in_list(username, book.get_id())
        books_with_status.append({
            'book': book,
            'is_in_reading_list': is_in_reading_list
        })

    return render_template('dashboard.html', books=books_with_status, query=query)

@app.route('/book/<book_id>')
@login_required
def book_details(book_id):
    book = book_searcher.get_book_by_id(book_id)
    if not book:
        flash('Book not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    username = session['username']
    is_in_reading_list = reading_list_manager.is_book_in_list(username, book_id)
    
    return render_template('book_details.html', book=book, is_in_reading_list=is_in_reading_list)

@app.route('/book_details/<path:book_title>')
@login_required
def book_details_by_title(book_title):
    book = book_searcher.get_book_by_title(book_title)
    if not book:
        flash('Book not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    username = session['username']
    is_in_reading_list = reading_list_manager.is_book_in_list(username, book.get_id())
    
    return render_template('book_details.html', book=book, is_in_reading_list=is_in_reading_list)


@app.route('/add_to_reading_list/<book_id>', methods=['POST'])
@login_required
def add_to_reading_list(book_id):
    username = session['username']
    book = book_searcher.get_book_by_id(book_id)
    if not book:
        flash('Book not found.', 'danger')
        return redirect(url_for('dashboard'))

    if reading_list_manager.add_book(username, book_id):
        flash(f'"{book.get_title()}" added to your reading list!', 'success')
    else:
        flash('Book is already in your reading list.', 'info')
    return redirect(url_for('book_details', book_id=book_id))

@app.route('/reading_list')
@login_required
def reading_list():
    username = session['username']
    book_ids_in_list = reading_list_manager.get_reading_list(username)
    
    reading_list_books = []
    for book_id in book_ids_in_list:
        book = book_searcher.get_book_by_id(book_id)
        if book:
            reading_list_books.append(book)
    
    return render_template('reading_list.html', reading_list_books=reading_list_books)

@app.route('/reading_list/remove/<book_id>', methods=['POST'])
@login_required
def remove_from_reading_list(book_id):
    username = session['username']
    book = book_searcher.get_book_by_id(book_id)
    if not book:
        flash('Book not found.', 'danger')
        return redirect(url_for('reading_list'))

    if reading_list_manager.remove_book(username, book_id):
        flash(f'"{book.get_title()}" removed from your reading list.', 'success')
    else:
        flash('Book was not found in your reading list.', 'danger')
    return redirect(url_for('reading_list'))

@app.route('/remove_from_reading_list/<path:book_title>', methods=['POST'])
@login_required
def remove_from_reading_list_by_title(book_title):
    username = session['username']
    if reading_list_manager.remove_from_reading_list(username, book_title):
        flash(f"'{book_title}' removed from your reading list.", 'success')
    else:
        flash(f"Could not remove '{book_title}' from your reading list.", 'danger')
    return redirect(url_for('reading_list'))


@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(port=8094, debug=False)
