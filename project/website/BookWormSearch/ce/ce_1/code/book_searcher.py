import os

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

class BookSearcher:
    def __init__(self, books_file='books.txt'):
        self._books_file = books_file
        self._ensure_file_exists()
        self._books_data = self._load_books()

    def _ensure_file_exists(self):
        if not os.path.exists(self._books_file):
            with open(self._books_file, 'w') as f:
                pass # Create an empty file

    def _load_books(self):
        books = {}
        with open(self._books_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        id, title, author, summary, description = line.split('|', 4)
                        books[id] = Book(id, title, author, summary, description)
                    except ValueError:
                        print(f"Warning: Malformed book entry in {self._books_file}: {line}")
        return books

    def search_books(self, query):
        query = query.lower()
        results = []
        for book_id, book in self._books_data.items():
            if (query in book.get_title().lower() or
                query in book.get_author().lower() or
                query in book.get_summary().lower() or
                query in book.get_description().lower()):
                results.append(book)
        return results

    def get_book_by_id(self, book_id):
        return self._books_data.get(book_id)