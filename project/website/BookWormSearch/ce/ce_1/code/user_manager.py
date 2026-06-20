import os

class User:
    def __init__(self, username, password):
        self._username = username
        self._password = password

    def get_username(self):
        return self._username

    def check_password(self, password):
        return self._password == password

class UserManager:
    def __init__(self, users_file='users.txt'):
        self._users_file = users_file
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self._users_file):
            with open(self._users_file, 'w') as f:
                pass # Create an empty file

    def _load_users(self):
        users = {}
        with open(self._users_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    username, password = line.split(':', 1)
                    users[username] = User(username, password)
        return users

    def _save_users(self, users):
        with open(self._users_file, 'w') as f:
            for username, user_obj in users.items():
                f.write(f"{user_obj.get_username()}:{user_obj._password}\n")

    def register_user(self, username, password):
        users = self._load_users()
        if username in users:
            return False  # Username already exists
        
        new_user = User(username, password)
        users[username] = new_user
        self._save_users(users)
        return True

    def authenticate_user(self, username, password):
        users = self._load_users()
        user = users.get(username)
        if user and user.check_password(password):
            return user
        return None

    def get_user(self, username):
        users = self._load_users()
        return users.get(username)