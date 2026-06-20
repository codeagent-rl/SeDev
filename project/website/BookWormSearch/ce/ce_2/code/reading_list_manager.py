import os

class ReadingListManager:
    def __init__(self, reading_list_file: str):
        self.__reading_list_file = reading_list_file
        self.__ensure_file_exists()

    def __ensure_file_exists(self):
        if not os.path.exists(self.__reading_list_file):
            with open(self.__reading_list_file, 'w') as f:
                pass # Create an empty file if it doesn't exist

    def add_to_reading_list(self, username: str, book_title: str) -> bool:
        current_list = self.get_reading_list(username)
        if book_title in current_list:
            return False # Book already in reading list

        with open(self.__reading_list_file, 'a') as f:
            f.write(f"{username}|{book_title}\n")
        return True

    def get_reading_list(self, username: str) -> list[str]:
        reading_list = []
        with open(self.__reading_list_file, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 2 and parts[0] == username:
                    reading_list.append(parts[1])
        return reading_list

    def remove_from_reading_list(self, username: str, book_title: str) -> bool:
        lines = []
        found = False
        with open(self.__reading_list_file, 'r') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 2 and parts[0] == username and parts[1] == book_title:
                    found = True
                else:
                    lines.append(line)
        
        if found:
            with open(self.__reading_list_file, 'w') as f:
                f.writelines(lines)
            return True
        return False