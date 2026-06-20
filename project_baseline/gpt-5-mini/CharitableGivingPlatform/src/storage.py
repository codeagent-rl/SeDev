import os
import json
from datetime import datetime
import threading

class Storage:
    def __init__(self, data_dir="data"):
        self.data_dir = os.path.abspath(data_dir)
        self.users_file = os.path.join(self.data_dir, "users.txt")
        self.charities_file = os.path.join(self.data_dir, "charities.txt")
        self.donations_file = os.path.join(self.data_dir, "donations.txt")
        self._lock = threading.Lock()

    def ensure_data_files(self):
        os.makedirs(self.data_dir, exist_ok=True)
        if not os.path.exists(self.users_file):
            # prepopulate some users
            initial_users = [
                {"username": "alice", "password": "alice123", "full_name": "Alice Johnson", "email": "alice@example.com"},
                {"username": "bob", "password": "bob123", "full_name": "Bob Smith", "email": "bob@example.com"}
            ]
            with open(self.users_file, "w", encoding="utf-8") as f:
                for u in initial_users:
                    f.write(json.dumps(u, ensure_ascii=False) + "\n")

        if not os.path.exists(self.charities_file):
            initial_charities = [
                {
                    "id": "c1",
                    "name": "Feed the Children",
                    "mission": "Provide nutritious meals to children in need.",
                    "projects": [
                        "School Meal Program",
                        "Emergency Food Aid",
                        "Nutrition Workshops"
                    ],
                    "goal": 50000
                },
                {
                    "id": "c2",
                    "name": "Clean Water Initiative",
                    "mission": "Bring clean and safe drinking water to remote communities.",
                    "projects": [
                        "Well Construction",
                        "Water Filtration Distribution",
                        "Sanitation Education"
                    ],
                    "goal": 75000
                },
                {
                    "id": "c3",
                    "name": "Education for All",
                    "mission": "Support education access for underprivileged children.",
                    "projects": [
                        "Scholarship Program",
                        "School Supplies Drive",
                        "Teacher Training"
                    ],
                    "goal": 60000
                }
            ]
            with open(self.charities_file, "w", encoding="utf-8") as f:
                for c in initial_charities:
                    f.write(json.dumps(c, ensure_ascii=False) + "\n")

        if not os.path.exists(self.donations_file):
            initial_donations = [
                {
                    "id": "d1",
                    "username": "alice",
                    "charity_id": "c1",
                    "amount": 50.0,
                    "timestamp": datetime.utcnow().isoformat()
                }
            ]
            with open(self.donations_file, "w", encoding="utf-8") as f:
                for d in initial_donations:
                    f.write(json.dumps(d, ensure_ascii=False) + "\n")

    # Users
    def load_users(self):
        users = []
        if not os.path.exists(self.users_file):
            return users
        with open(self.users_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    users.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return users

    def user_exists(self, username):
        return any(u["username"] == username for u in self.load_users())

    def add_user(self, user):
        # user: dict with username,password,full_name,email
        with self._lock:
            with open(self.users_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(user, ensure_ascii=False) + "\n")

    def verify_user(self, username, password):
        for u in self.load_users():
            if u["username"] == username and u["password"] == password:
                return True
        return False

    # Charities
    def load_charities(self):
        charities = []
        if not os.path.exists(self.charities_file):
            return charities
        with open(self.charities_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    charities.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return charities

    def get_charity_by_id(self, charity_id):
        for c in self.load_charities():
            if c.get("id") == charity_id:
                return c
        return None

    # Donations
    def load_donations(self):
        donations = []
        if not os.path.exists(self.donations_file):
            return donations
        with open(self.donations_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    donations.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        # sort by timestamp descending
        donations.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return donations

    def load_donations_for_user(self, username):
        return [d for d in self.load_donations() if d.get("username") == username]

    def _next_donation_id(self):
        donations = self.load_donations()
        max_num = 0
        for d in donations:
            did = d.get("id", "")
            if did.startswith("d"):
                try:
                    n = int(d[1:])
                    if n > max_num:
                        max_num = n
                except:
                    continue
        return f"d{max_num + 1}"

    def add_donation(self, donation):
        # donation: dict with username, charity_id, amount
        with self._lock:
            donation_record = {
                "id": self._next_donation_id(),
                "username": donation.get("username"),
                "charity_id": donation.get("charity_id"),
                "amount": float(donation.get("amount")),
                "timestamp": datetime.utcnow().isoformat()
            }
            with open(self.donations_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(donation_record, ensure_ascii=False) + "\n")
            return donation_record