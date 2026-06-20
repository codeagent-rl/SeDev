from flask import Flask, render_template, request, redirect, url_for, session, flash
from auth import AuthManager, User
from book_manager import BookManager, Book
from reading_list_manager import ReadingListManager
import os

class Main:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = os.urandom(24) # Secret key for session management

        self.users_file = "users.txt"
        self.books_file = "books.txt"
        self.reading_list_file = "reading_lists.txt"

        self.auth_manager = AuthManager(self.users_file)
        self.book_manager = BookManager(self.books_file)
        self.reading_list_manager = ReadingListManager(self.reading_list_file)

        self.setup_routes()

    def setup_routes(self):
        @self.app.route('/')
        def index():
            if 'username' in session:
                return redirect(url_for('dashboard'))
            return redirect(url_for('login'))

        @self.app.route('/register', methods=['GET', 'POST'])
        def register():
            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                if self.auth_manager.register_user(username, password):
                    flash('Registration successful! Please log in.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Username already exists. Please choose a different one.', 'error')
            return render_template('registration.html')

        @self.app.route('/login', methods=['GET', 'POST'])
        def login():
            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                if self.auth_manager.login_user(username, password):
                    session['username'] = username
                    flash('Login successful!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username or password.', 'error')
            return render_template('login.html')

        @self.app.route('/dashboard', methods=['GET', 'POST'])
        def dashboard():
            if 'username' not in session:
                flash('Please log in to access the dashboard.', 'error')
                return redirect(url_for('login'))

            query = request.args.get('query', '')
            books = []
            if query:
                books = self.book_manager.search_books(query)
            else:
                books = self.book_manager.load_books() # Display all books if no query

            return render_template('dashboard.html', books=books, query=query)

        @self.app.route('/book_details/<path:book_title>')
        def book_details(book_title):
            if 'username' not in session:
                flash('Please log in to view book details.', 'error')
                return redirect(url_for('login'))

            book = self.book_manager.get_book_by_title(book_title)
            return render_template('book_details.html', book=book)

        @self.app.route('/add_to_reading_list/<path:book_title>', methods=['POST'])
        def add_to_reading_list(book_title):
            if 'username' not in session:
                flash('Please log in to add books to your reading list.', 'error')
                return redirect(url_for('login'))

            username = session['username']
            if self.reading_list_manager.add_to_reading_list(username, book_title):
                flash(f"'{book_title}' added to your reading list!", 'success')
            else:
                flash(f"'{book_title}' is already in your reading list.", 'info')
            return redirect(url_for('book_details', book_title=book_title))

        @self.app.route('/reading_list')
        def reading_list():
            if 'username' not in session:
                flash('Please log in to view your reading list.', 'error')
                return redirect(url_for('login'))

            username = session['username']
            book_titles = self.reading_list_manager.get_reading_list(username)
            reading_list_books = [self.book_manager.get_book_by_title(title) for title in book_titles if self.book_manager.get_book_by_title(title)]
            return render_template('reading_list.html', reading_list_books=reading_list_books)

        @self.app.route('/remove_from_reading_list/<path:book_title>', methods=['POST'])
        def remove_from_reading_list(book_title):
            if 'username' not in session:
                flash('Please log in to manage your reading list.', 'error')
                return redirect(url_for('login'))

            username = session['username']
            if self.reading_list_manager.remove_from_reading_list(username, book_title):
                flash(f"'{book_title}' removed from your reading list.", 'success')
            else:
                flash(f"Could not remove '{book_title}' from your reading list.", 'error')
            return redirect(url_for('reading_list'))

        @self.app.route('/logout')
        def logout():
            session.pop('username', None)
            flash('You have been logged out.', 'info')
            return redirect(url_for('login'))

    def run(self):
        self.app.run(port=8093, debug=False)

if __name__ == '__main__':
    app_instance = Main()
    app_instance.run()