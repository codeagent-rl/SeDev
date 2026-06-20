[CONTENT]
"Required packages": `os`, `re` (for potential string parsing or validation if needed)

"Required Other language third-party packages": `Flask`

"Logic Analysis":
- **`main.py`**:
    - Initialize Flask application and manager classes (`AuthManager`, `BookSearcher`, `ReadingListManager`).
    - Implement session management for user login state.
    - **`/register` route (GET/POST):**
        - GET: Renders `registration.html`.
        - POST: Handles user registration (FR1). Calls `AuthManager.register_user`. Validates input (username/password length, empty fields). Redirects to login on success, shows error on failure (e.g., username exists).
    - **`/login` route (GET/POST):**
        - GET: Renders `login.html`.
        - POST: Handles user login (FR2). Calls `AuthManager.authenticate_user`. Validates input. Sets user session on success, redirects to `/dashboard`. Shows error on failure.
    - **`/dashboard` route (GET):**
        - Requires user to be logged in.
        - Handles book search (FR3) via GET request parameters (`query`).
        - Calls `BookSearcher.search_books(query)` if a query is present.
        - **If no query is present, it will display all books by default** using `BookSearcher.get_all_books()`.
        - Calls `ReadingListManager.is_book_in_list` for each book to mark if it's in the user's reading list.
        - Renders `dashboard.html` with search results (FR4).
    - **`/book/<book_id>` route (GET):**
        - Requires user to be logged in.
        - Calls `BookSearcher.get_book_by_id` to retrieve book details (FR5).
        - Calls `ReadingListManager.is_book_in_list` to check if the book is already in the user's reading list.
        - Renders `book_details.html` with comprehensive book information.
    - **`/add_to_reading_list/<book_id>` route (POST):**
        - Requires user to be logged in.
        - Handles adding a book to the reading list (FR6).
        - Calls `ReadingListManager.add_book`.
        - Redirects back to the book details page or reading list page with success/failure feedback (e.g., book already in list).
    - **`/reading_list` route (GET):**
        - Requires user to be logged in.
        - Calls `ReadingListManager.get_reading_list` to get book IDs for the current user.
        - Iterates through book IDs and uses `BookSearcher.get_book_by_id` to retrieve full book objects.
        - Renders `reading_list.html` with the user's reading list (FR7).
    - **`/reading_list/remove/<book_id>` route (POST):**
        - Requires user to be logged in.
        - Handles removing a book from the reading list.
        - Calls `ReadingListManager.remove_book`.
        - Redirects back to the reading list page with feedback.
    - **`/logout` route (GET):**
        - Handles user logout (FR8). Clears user session. Redirects to `/login`.

- **`templates/registration.html`**:
    - HTML structure for user registration.
    - Contains a form with input fields for 'Username' and 'Password'.
    - A 'Register' button.
    - A link to the Login Page.
    - Displays error messages from the backend.

- **`templates/login.html`**:
    - HTML structure for user login.
    - Contains a form with input fields for 'Username' and 'Password'.
    - A 'Login' button.
    - A link to the Registration Page.
    - Displays error messages from the backend.

- **`templates/dashboard.html`**:
    - HTML structure for the main application dashboard.
    - A search bar with an input field for queries and a 'Search' button.
    - A display area for search results, showing 'Title', 'Author', 'Summary'.
    - Each book entry will have a 'View Details' link/button.
    - Books already in the reading list will be visually marked (e.g., 'In Reading List' text).
    - A 'Logout' button/link.

- **`templates/book_details.html`**:
    - HTML structure to display detailed information about a single book.
    - Shows 'Title', 'Author', 'Full Description'.
    - An 'Add to Reading List' button (disabled if already in list, or replaced with 'In Reading List').
    - A 'Go to My Reading List' link (appears after adding a book).
    - A 'Back to Dashboard' link.

- **`templates/reading_list.html`**:
    - HTML structure to display the user's personal reading list.
    - Each entry shows 'Title', 'Author', 'Summary'.
    - Each entry includes a 'Remove from Reading List' button/link.
    - A 'Back to Dashboard' link.

- **`users.txt`**:
    - Stores user credentials. Each line: `username:password`.
    - Handled by `AuthManager`.

- **`books.txt`**:
    - Stores information about available books. Each line: `id:title:author:summary:description`.
    - Handled by `BookSearcher`.

- **`reading_lists.txt`**:
    - Stores users' personal reading lists. Each line: `username:book_id`.
    - Handled by `ReadingListManager`.

- **`AuthManager` class**:
    - `__init__(users_file: str)`: Initializes with the users data file path. Calls `_load_users()`.
    - `_load_users()`: Reads `users.txt`, parses each line into `username:password`, and populates the in-memory `users` dictionary with `User` objects. Handles `FileNotFoundError`.
    - `_save_users()`: Writes the current state of the in-memory `users` dictionary back to `users.txt`.
    - `register_user(username: str, password: str)`: Checks if username exists. If not, creates a new `User` object, adds to `users` dictionary, and calls `_save_users()`. Returns `True` on success, `False` otherwise.
    - `authenticate_user(username: str, password: str)`: Checks if username exists and if the provided password matches. Returns `User` object on success, `None` otherwise.
    - `user_exists(username: str)`: Checks if a user with the given username already exists.

- **`BookSearcher` class**:
    - `__init__(books_file: str)`: Initializes with the books data file path. Calls `_load_books()`.
    - `_load_books()`: Reads `books.txt`, parses each line into `id:title:author:summary:description`, and populates the in-memory `books` dictionary with `Book` objects. Handles `FileNotFoundError`.
    - `get_all_books()`: Returns a list of all `Book` objects currently loaded in memory.
    - `search_books(query: str)`: Filters the in-memory `books` list based on the query (matching title, author, or keywords in summary/description). Returns a list of matching `Book` objects.
    - `get_book_by_id(book_id: str)`: Retrieves a specific `Book` object from the in-memory `books` dictionary by its ID. Returns `Book` object or `None`.

- **`ReadingListManager` class**:
    - `__init__(reading_lists_file: str)`: Initializes with the reading lists data file path. Calls `_load_reading_lists()`.
    - `_load_reading_lists()`: Reads `reading_lists.txt`, parses each line into `username:book_id`, and populates the in-memory `reading_lists` dictionary (mapping username to a list of book IDs). Handles `FileNotFoundError`.
    - `_save_reading_lists()`: Writes the current state of the in-memory `reading_lists` dictionary back to `reading_lists.txt`.
    - `add_book(username: str, book_id: str)`: Adds a `book_id` to the specified user's reading list in the in-memory dictionary. Calls `_save_reading_lists()`. Returns `True` on success, `False` if already in list.
    - `remove_book(username: str, book_id: str)`: Removes a `book_id` from the specified user's reading list in the in-memory dictionary. Calls `_save_reading_lists()`. Returns `True` on success, `False` if not found.
    - `get_reading_list(username: str)`: Returns a list of `book_id`s for the given user.
    - `is_book_in_list(username: str, book_id: str)`: Checks if a specific book is in the user's reading list.

- **`User` class**:
    - Basic data structure for user information.
    - `__init__(username: str, password: str)`: Stores username and password.
    - `get_username()`: Returns the username.
    - `check_password(password: str)`: Compares provided password with stored password.

- **`Book` class**:
    - Basic data structure for book information.
    - `__init__(id: str, title: str, author: str, summary: str, description: str)`: Stores all book details.
    - `get_id()`, `get_title()`, `get_author()`, `get_summary()`, `get_description()`: Accessor methods for book attributes.

"Task list": [
    "main.py",
    "templates/registration.html",
    "templates/login.html",
    "templates/dashboard.html",
    "templates/book_details.html",
    "templates/reading_list.html",
    "users.txt",
    "books.txt",
    "reading_lists.txt"
],

"Shared Knowledge":
- **User Session Management:** Flask's `session` object will be used to store the logged-in user's username. This `session` data is stored client-side in a cookie and cryptographically signed by Flask to prevent tampering. A `SECRET_KEY` must be configured for the Flask app.
- **Data Parsing and Serialization:**
    - When reading from `.txt` files, each line will be `strip()`-ed and then `split(':')` by the colon delimiter to extract fields. Basic error handling for malformed lines (e.g., not enough fields) will be implemented.
    - When writing to `.txt` files, data will be joined using `':'.join()` to form the required `field1:field2:...` format, followed by a newline character.
- **In-Memory Data Management:** All manager classes (`AuthManager`, `BookSearcher`, `ReadingListManager`) will load their respective data files into memory (dictionaries or lists of objects) upon initialization. All operations (add, remove, search, authenticate) will be performed on this in-memory data. Changes to data will trigger a call to the respective `_save_` method to persist the updated state back to the local `.txt` file.
- **Password Handling:** As per constraints, passwords will be stored and compared in plain text. No encryption or hashing will be applied.
- **Flask Utilities:** The application will extensively use `render_template` to serve HTML pages, `request` to access form data and query parameters, `redirect` to navigate between routes, `url_for` to dynamically build URLs, and `session` for user authentication state.
- **Input Validation:** Server-side input validation will be implemented for user registration and login forms to check for empty fields, minimum/maximum length constraints for username and password, and potentially disallowed characters.
- **Error Handling:** Basic error handling will be implemented for `FileNotFoundError` when manager classes attempt to load data files. Additionally, specific feedback messages (flash messages) will be used for user-facing errors (e.g., "Username already exists", "Invalid credentials", "Book already in reading list", "Book not found in reading list").
- **Data File Initialization:** Initial sample data will be provided in `users.txt`, `books.txt`, and `reading_lists.txt` for development and testing purposes.
- **Encapsulation:** The `BookSearcher.get_all_books()` method will be used to retrieve all books, maintaining consistency and encapsulation.
[/CONTENT]