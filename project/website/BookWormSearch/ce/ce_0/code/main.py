from flask import Flask, render_template, request, redirect, url_for, session

class Book:
    def __init__(self, id, title, author, summary, description):
        self._id = id
        self._title = title
        self._author = author
        self._summary = summary
        self._description = description

    def get_id(self):
        return self._id

    def get_title(self):
        return self._title

    def get_author(self):
        return self._author

    def get_summary(self):
        return self._summary

    def get_description(self):
        return self._description

class UserManager:
    def __init__(self):
        self.users_file = 'users.txt'

    def load_users(self):
        users = {}
        try:
            with open(self.users_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        username, password = line.split(':', 1)
                        users[username] = password
        except FileNotFoundError:
            pass # File will be created on first save
        return users

    def save_users(self, users):
        with open(self.users_file, 'w') as f:
            for username, password in users.items():
                f.write(f"{username}:{password}\n")

    def register(self, username, password):
        users = self.load_users()
        if username in users:
            return False  # Username already exists
        users[username] = password
        self.save_users(users)
        return True

    def authenticate(self, username, password):
        users = self.load_users()
        return users.get(username) == password

class BookManager:
    def __init__(self):
        self.books_file = 'books.txt'

    def load_books(self):
        books = {}
        try:
            with open(self.books_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split('|', 4)
                        if len(parts) == 5:
                            book_id, title, author, summary, description = parts
                            books[book_id] = Book(book_id, title, author, summary, description)
        except FileNotFoundError:
            pass
        return books

    def search(self, query):
        all_books = self.load_books().values()
        if not query:
            return list(all_books) # Return all books if query is empty
        
        query = query.lower()
        results = []
        for book in all_books:
            if (query in book.get_title().lower() or
                query in book.get_author().lower() or
                query in book.get_summary().lower() or
                query in book.get_description().lower()):
                results.append(book)
        return results

    def get_book_by_id(self, book_id):
        books = self.load_books()
        return books.get(book_id)

class ReadingListManager:
    def __init__(self):
        self.reading_lists_file = 'reading_lists.txt'

    def load_reading_lists(self):
        reading_lists = {}
        try:
            with open(self.reading_lists_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        username, book_ids_str = line.split(':', 1)
                        reading_lists[username] = book_ids_str.split(',') if book_ids_str else []
        except FileNotFoundError:
            pass
        return reading_lists

    def save_reading_lists(self, reading_lists):
        with open(self.reading_lists_file, 'w') as f:
            for username, book_ids in reading_lists.items():
                f.write(f"{username}:{','.join(book_ids)}\n")

    def add_book(self, username, book_id):
        reading_lists = self.load_reading_lists()
        user_list = reading_lists.get(username, [])
        if book_id not in user_list:
            user_list.append(book_id)
            reading_lists[username] = user_list
            self.save_reading_lists(reading_lists)
            return True
        return False # Book already in list

    def get_list(self, username):
        reading_lists = self.load_reading_lists()
        return reading_lists.get(username, [])

class BookWormApp:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = 'super_secret_key' # For session management
        self.user_manager = UserManager()
        self.book_manager = BookManager()
        self.reading_list_manager = ReadingListManager()
        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def index():
            if 'username' in session:
                return redirect(url_for('dashboard'))
            return redirect(url_for('login'))

        @self.app.route('/register', methods=['GET', 'POST'])
        def register():
            message = None
            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                if self.register_user(username, password):
                    message = "Registration successful! Please login."
                    return render_template('login.html', message=message)
                else:
                    message = "Registration failed: Username already exists."
            return render_template('registration.html', message=message)

        @self.app.route('/login', methods=['GET', 'POST'])
        def login():
            message = None
            if request.method == 'POST':
                username = request.form['username']
                password = request.form['password']
                if self.login_user(username, password):
                    session['username'] = username
                    return redirect(url_for('dashboard'))
                else:
                    message = "Login failed: Invalid username or password."
            return render_template('login.html', message=message)

        @self.app.route('/dashboard', methods=['GET', 'POST'])
        def dashboard():
            if 'username' not in session:
                return redirect(url_for('login'))
            
            username = session['username']
            books = []
            query = ""
            if request.method == 'POST':
                query = request.form['query']
                books = self.search_books(query)
            else:
                books = list(self.book_manager.load_books().values()) # Display all books initially
            
            return render_template('dashboard.html', username=username, books=books, query=query)

        @self.app.route('/book/<book_id>', methods=['GET', 'POST'])
        def book_details(book_id):
            if 'username' not in session:
                return redirect(url_for('login'))
            
            book = self.get_book_details(book_id)
            message = None
            if request.method == 'POST':
                if book:
                    username = session['username']
                    if self.add_to_reading_list(username, book_id):
                        message = f"'{book.get_title()}' added to your reading list!"
                    else:
                        message = f"'{book.get_title()}' is already in your reading list."
                else:
                    message = "Book not found."
            
            return render_template('book_details.html', book=book, message=message)

        @self.app.route('/reading_list')
        def reading_list():
            if 'username' not in session:
                return redirect(url_for('login'))
            
            username = session['username']
            book_ids = self.get_reading_list(username)
            reading_list_books = [self.book_manager.get_book_by_id(book_id) for book_id in book_ids if self.book_manager.get_book_by_id(book_id)]
            
            return render_template('reading_list.html', username=username, reading_list=reading_list_books)

        @self.app.route('/logout')
        def logout():
            self.logout_user()
            return redirect(url_for('login'))

    def run(self):
        self.app.run(port=8091, debug=False)

    def register_user(self, username: str, password: str) -> bool:
        return self.user_manager.register(username, password)

    def login_user(self, username: str, password: str) -> bool:
        return self.user_manager.authenticate(username, password)

    def search_books(self, query: str) -> list[Book]:
        return self.book_manager.search(query)

    def get_book_details(self, book_id: str) -> Book:
        return self.book_manager.get_book_by_id(book_id)

    def add_to_reading_list(self, username: str, book_id: str) -> bool:
        return self.reading_list_manager.add_book(username, book_id)

    def get_reading_list(self, username: str) -> list[str]: # Returns list of book_ids
        return self.reading_list_manager.get_list(username)

    def logout_user(self):
        session.pop('username', None)

if __name__ == '__main__':
    app = BookWormApp()
    app.run()