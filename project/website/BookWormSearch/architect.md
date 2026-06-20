[CONTENT]
"Implementation approach": "The 'BookWorm Search' web application will be developed using Python with the Flask framework for the backend and HTML for the frontend. The application will follow a modular design, separating concerns into distinct manager classes for user authentication, book search, and reading list management. User interactions on the HTML pages (e.g., form submissions for registration, login, search, adding to reading list) will trigger corresponding Flask routes. These routes will interact with the manager classes to perform operations, retrieve data, and render appropriate HTML templates with dynamic content. Data will be stored in local text files, with manager classes handling file I/O to ensure data persistence and retrieval. To improve efficiency, manager classes will load all relevant data into memory upon initialization and perform operations on this in-memory data, writing back to files only when changes occur.",

"UI design": "
- **Registration Page (registration.html):**
    - Layout: A central form with 'Username' and 'Password' input fields.
    - Components: Two text input fields (for username and password), a 'Register' button, and a link to the Login Page for existing users.
    - Flow: Submitting the form posts data to the backend for user creation.
- **Login Page (login.html):**
    - Layout: A central form with 'Username' and 'Password' input fields.
    - Components: Two text input fields (for username and password), a 'Login' button, and a link to the Registration Page for new users.
    - Flow: Submitting the form posts credentials for authentication. Successful login redirects to the Dashboard Page.
- **Dashboard Page (dashboard.html):**
    - Layout: A prominent search bar at the top, followed by a display area for search results.
    - Components: A text input field for search queries (title, author, keywords), a 'Search' button. A list of book entries, each showing 'Title', 'Author', and 'Summary'. Each book entry will have a 'View Details' link/button. Books already in the reading list will be visually marked (e.g., 'In Reading List' text or disabled 'Add' button). A 'Logout' button/link will be available, typically in a header or footer.
    - Flow: Entering a query and clicking 'Search' updates the results area. Clicking 'View Details' navigates to the Book Details Page.
- **Book Details Page (book_details.html):**
    - Layout: Displays detailed information about a single book.
    - Components: Book 'Title', 'Author', 'Full Description', and potentially other details. An 'Add to Reading List' button. If the book is already in the reading list, this button will be disabled or replaced with 'In Reading List'. A 'Go to My Reading List' link will appear after a book is successfully added. A 'Back to Dashboard' link.
    - Flow: Clicking 'Add to Reading List' adds the book to the user's list and provides feedback.
- **Reading List Page (reading_list.html):**
    - Layout: A list of books added by the user.
    - Components: Each entry will display 'Title', 'Author', and 'Summary' of the book. Each book entry will also include a 'Remove from Reading List' button/link. A 'Back to Dashboard' link.
    - Flow: Clicking 'Remove from Reading List' removes the book from the user's list and refreshes the page.
",

"Data Storage": "Data will be stored in local files. Different types of data will be stored in separate files.
- **`users.txt`**: Stores user credentials. Each line will represent a user, storing `username:password`.
- **`books.txt`**: Stores information about available books. Each line will represent a book, storing `id:title:author:summary:description`. The `id` will be a unique integer identifier for each book.
- **`reading_lists.txt`**: Stores users' personal reading lists. Each line will represent a book in a user's reading list, storing `username:book_id`.
",

"File list": [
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

"Data structures and interfaces": "
classDiagram
    class User {
        -username: str
        -password: str
        +get_username(): str
        +check_password(password: str): bool
    }

    class Book {
        -id: str
        -title: str
        -author: str
        -summary: str
        -description: str
        +get_id(): str
        +get_title(): str
        +get_author(): str
        +get_summary(): str
        +get_description(): str
    }

    class AuthManager {
        -users_file: str
        -users: dict<str, User>
        +__init__(users_file: str)
        -load_users(): void
        -save_users(): void
        +register_user(username: str, password: str): bool
        +authenticate_user(username: str, password: str): User | None
        +user_exists(username: str): bool
    }

    class BookSearcher {
        -books_file: str
        -books: dict<str, Book>
        +__init__(books_file: str)
        -load_books(): void
        +get_all_books(): list<Book>
        +search_books(query: str): list<Book>
        +get_book_by_id(book_id: str): Book | None
    }

    class ReadingListManager {
        -reading_lists_file: str
        -reading_lists: dict<str, list<str>>
        +__init__(reading_lists_file: str)
        -load_reading_lists(): void
        -save_reading_lists(): void
        +add_book(username: str, book_id: str): bool
        +remove_book(username: str, book_id: str): bool
        +get_reading_list(username: str): list<str>
        +is_book_in_list(username: str, book_id: str): bool
    }

    class Main {
        -auth_manager: AuthManager
        -book_searcher: BookSearcher
        -reading_list_manager: ReadingListManager
        +__init__()
        +run(): void
    }

    AuthManager --o User : manages
    BookSearcher --o Book : manages
    ReadingListManager --o Book : manages (by ID)
    Main --> AuthManager
    Main --> BookSearcher
    Main --> ReadingListManager
"
[/CONTENT]