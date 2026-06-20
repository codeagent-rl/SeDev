import os

class Book:
    def __init__(self, title: str, author: str, summary: str, description: str):
        self.__title = title
        self.__author = author
        self.__summary = summary
        self.__description = description

    def get_title(self) -> str:
        return self.__title

    def get_author(self) -> str:
        return self.__author

    def get_summary(self) -> str:
        return self.__summary

    def get_description(self) -> str:
        return self.__description

class BookManager:
    def __init__(self, books_file: str):
        self.__books_file = books_file
        self.__ensure_file_exists()
        self.__books = self.load_books()

    def __ensure_file_exists(self):
        if not os.path.exists(self.__books_file):
            with open(self.__books_file, 'w') as f:
                pass # Create an empty file if it doesn't exist

    def load_books(self) -> list[Book]:
        books = []
        with open(self.__books_file, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 4:
                    books.append(Book(parts[0], parts[1], parts[2], parts[3]))
        return books

    def search_books(self, query: str) -> list[Book]:
        query = query.lower()
        results = []
        for book in self.__books:
            if query in book.get_title().lower() or \
               query in book.get_author().lower() or \
               query in book.get_summary().lower() or \
               query in book.get_description().lower():
                results.append(book)
        return results

    def get_book_by_title(self, title: str) -> Book:
        for book in self.__books:
            if book.get_title() == title:
                return book
        return None