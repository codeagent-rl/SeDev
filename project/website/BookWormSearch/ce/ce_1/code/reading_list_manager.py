import os

class ReadingList:
    def __init__(self, username, book_ids=None):
        self._username = username
        self._book_ids = set(book_ids) if book_ids else set()

    def add_book(self, book_id):
        if book_id not in self._book_ids:
            self._book_ids.add(book_id)
            return True
        return False

    def remove_book(self, book_id):
        if book_id in self._book_ids:
            self._book_ids.remove(book_id)
            return True
        return False

    def get_book_ids(self):
        return list(self._book_ids)

class ReadingListManager:
    def __init__(self, reading_lists_file='reading_lists.txt'):
        self._reading_lists_file = reading_lists_file
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self._reading_lists_file):
            with open(self._reading_lists_file, 'w') as f:
                pass # Create an empty file

    def _load_reading_lists(self):
        reading_lists = {}
        with open(self._reading_lists_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        username, book_ids_str = line.split(':', 1)
                        book_ids = book_ids_str.split(',') if book_ids_str else []
                        reading_lists[username] = ReadingList(username, book_ids)
                    except ValueError:
                        print(f"Warning: Malformed reading list entry in {self._reading_lists_file}: {line}")
        return reading_lists

    def _save_reading_lists(self, reading_lists):
        with open(self._reading_lists_file, 'w') as f:
            for username, reading_list_obj in reading_lists.items():
                book_ids_str = ','.join(reading_list_obj.get_book_ids())
                f.write(f"{username}:{book_ids_str}\n")

    def get_reading_list(self, username):
        reading_lists = self._load_reading_lists()
        if username not in reading_lists:
            # If user has no reading list, create an empty one
            reading_lists[username] = ReadingList(username)
            self._save_reading_lists(reading_lists) # Persist the new empty list
        return reading_lists[username]

    def add_book_to_list(self, username, book_id):
        reading_lists = self._load_reading_lists()
        if username not in reading_lists:
            reading_lists[username] = ReadingList(username)
        
        if reading_lists[username].add_book(book_id):
            self._save_reading_lists(reading_lists)
            return True
        return False # Book already in list

    def remove_book_from_list(self, username, book_id):
        reading_lists = self._load_reading_lists()
        if username in reading_lists:
            if reading_lists[username].remove_book(book_id):
                self._save_reading_lists(reading_lists)
                return True
        return False