import os

class User:
    def __init__(self, username: str, password: str):
        self.__username = username
        self.__password = password

    def get_username(self) -> str:
        return self.__username

    def check_password(self, password: str) -> bool:
        return self.__password == password

class AuthManager:
    def __init__(self, users_file: str):
        self.__users_file = users_file
        self.__ensure_file_exists()

    def __ensure_file_exists(self):
        if not os.path.exists(self.__users_file):
            with open(self.__users_file, 'w') as f:
                pass # Create an empty file if it doesn't exist

    def register_user(self, username: str, password: str) -> bool:
        with open(self.__users_file, 'r') as f:
            for line in f:
                if line.strip().startswith(f"{username}|"):
                    return False  # Username already exists

        with open(self.__users_file, 'a') as f:
            f.write(f"{username}|{password}\n")
        return True

    def login_user(self, username: str, password: str) -> bool:
        with open(self.__users_file, 'r') as f:
            for line in f:
                stored_username, stored_password = line.strip().split('|')
                if stored_username == username and stored_password == password:
                    return True
        return False

    def get_user(self, username: str) -> User:
        with open(self.__users_file, 'r') as f:
            for line in f:
                stored_username, stored_password = line.strip().split('|')
                if stored_username == username:
                    return User(stored_username, stored_password)
        return None