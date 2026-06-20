import os
import json
from typing import Dict, List, Optional


def ensure_data_files(base_dir: str):
    os.makedirs(base_dir, exist_ok=True)
    users_file = os.path.join(base_dir, "users.txt")
    books_file = os.path.join(base_dir, "books.txt")
    lists_file = os.path.join(base_dir, "reading_lists.txt")

    if not os.path.exists(users_file):
        # create a default example user: user/password
        default_user = {"username": "user", "password_hash": "9b74c9897bac770ffc029102a200c5de"}  # md5('test') placeholder (not used)
        # We'll use better hashing in app; but keep placeholder to avoid accidental login via this hash
        with open(users_file, "w", encoding="utf-8") as f:
            f.write(json.dumps(default_user) + "\n")

    if not os.path.exists(books_file):
        sample_books = [
            {
                "id": "1",
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "summary": "A novel about the American dream and disillusionment.",
                "description": "Set in the Jazz Age on Long Island, the novel tells the tragic story of Jay Gatsby."
            },
            {
                "id": "2",
                "title": "To Kill a Mockingbird",
                "author": "Harper Lee",
                "summary": "A story of racial injustice in the Deep South.",
                "description": "The novel is renowned for its warmth and humor, despite dealing with serious issues."
            },
            {
                "id": "3",
                "title": "1984",
                "author": "George Orwell",
                "summary": "Dystopian novel about totalitarian regime and surveillance.",
                "description": "A cautionary tale about government overreach, totalitarianism, and repressive regimentation of persons and behaviours."
            },
        ]
        with open(books_file, "w", encoding="utf-8") as f:
            for b in sample_books:
                f.write(json.dumps(b, ensure_ascii=False) + "\n")

    if not os.path.exists(lists_file):
        # empty file initially
        open(lists_file, "a", encoding="utf-8").close()


def _read_json_lines(path: str) -> List[dict]:
    items = []
    if not os.path.exists(path):
        return items
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return items


def _write_json_lines(path: str, items: List[dict]):
    with open(path, "w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


# Users
def load_users(base_dir: str) -> Dict[str, dict]:
    path = os.path.join(base_dir, "users.txt")
    items = _read_json_lines(path)
    users = {}
    for u in items:
        username = u.get("username")
        if username:
            users[username] = u
    return users


def save_user(base_dir: str, username: str, password_hash: str):
    path = os.path.join(base_dir, "users.txt")
    users = load_users(base_dir)
    users[username] = {"username": username, "password_hash": password_hash}
    _write_json_lines(path, list(users.values()))


# Books
def load_books(base_dir: str) -> List[dict]:
    path = os.path.join(base_dir, "books.txt")
    return _read_json_lines(path)


def get_book_by_id(base_dir: str, book_id: str) -> Optional[dict]:
    books = load_books(base_dir)
    for b in books:
        if str(b.get("id")) == str(book_id):
            return b
    return None


# Reading lists
def _load_all_reading_lists(base_dir: str) -> Dict[str, list]:
    path = os.path.join(base_dir, "reading_lists.txt")
    items = _read_json_lines(path)
    out = {}
    for it in items:
        user = it.get("username")
        if user:
            out[user] = it.get("books", [])
    return out


def load_reading_list(base_dir: str, username: str) -> List[str]:
    all_lists = _load_all_reading_lists(base_dir)
    return all_lists.get(username, [])


def save_reading_list(base_dir: str, username: str, book_ids: List[str]):
    path = os.path.join(base_dir, "reading_lists.txt")
    all_lists = _load_all_reading_lists(base_dir)
    all_lists[username] = book_ids
    items = [{"username": u, "books": all_lists[u]} for u in all_lists]
    _write_json_lines(path, items)


def add_to_reading_list(base_dir: str, username: str, book_id: str):
    lst = load_reading_list(base_dir, username)
    if book_id not in lst:
        lst.append(book_id)
    save_reading_list(base_dir, username, lst)


def remove_from_reading_list(base_dir: str, username: str, book_id: str):
    lst = load_reading_list(base_dir, username)
    if book_id in lst:
        lst = [b for b in lst if b != book_id]
    save_reading_list(base_dir, username, lst)