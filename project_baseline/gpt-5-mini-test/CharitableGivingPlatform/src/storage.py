import os
import hashlib
import threading
from datetime import datetime

class Storage:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.users_file = os.path.join(self.data_dir, "users.txt")
        self.charities_file = os.path.join(self.data_dir, "charities.txt")
        self.donations_file = os.path.join(self.data_dir, "donations.txt")
        self._lock = threading.Lock()
        self.ensure_files_exist()

    def ensure_files_exist(self):
        if not os.path.isdir(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)
        for path in (self.users_file, self.charities_file, self.donations_file):
            if not os.path.exists(path):
                # Create with proper headers if needed
                with open(path, "w", encoding="utf-8") as f:
                    f.write("")

    # --- User handling ---
    def hash_password(self, password):
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def load_users(self):
        users = {}
        with open(self.users_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) >= 2:
                    username = parts[0]
                    passwd_hash = parts[1]
                    users[username] = passwd_hash
        return users

    def add_user(self, username, password):
        users = self.load_users()
        if username in users:
            return False
        passwd_hash = self.hash_password(password)
        with self._lock:
            with open(self.users_file, "a", encoding="utf-8") as f:
                f.write(f"{username}|{passwd_hash}\n")
        return True

    def authenticate_user(self, username, password):
        users = self.load_users()
        if username not in users:
            return False
        return users[username] == self.hash_password(password)

    # --- Charities handling ---
    # Charity file format: id|name|mission|projects_summary|goal_amount
    def load_charities(self):
        charities = []
        if not os.path.exists(self.charities_file):
            return charities
        with open(self.charities_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 5:
                    continue
                try:
                    cid = int(parts[0])
                except:
                    continue
                charity = {
                    "id": cid,
                    "name": parts[1],
                    "mission": parts[2],
                    "projects": parts[3],
                    "goal": float(parts[4]) if parts[4] else 0.0
                }
                charities.append(charity)
        return charities

    def get_charity(self, charity_id):
        charities = self.load_charities()
        for c in charities:
            if c['id'] == charity_id:
                return c
        return None

    # --- Donations handling ---
    # donations file format: username|charity_id|amount|timestamp_iso
    def record_donation(self, username, charity_id, amount):
        ts = datetime.utcnow().isoformat()
        with self._lock:
            with open(self.donations_file, "a", encoding="utf-8") as f:
                f.write(f"{username}|{charity_id}|{amount}|{ts}\n")

    def get_user_donations(self, username):
        donations = []
        charities = {c['id']: c for c in self.load_charities()}
        if not os.path.exists(self.donations_file):
            return donations
        with open(self.donations_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 4:
                    continue
                u = parts[0]
                if u != username:
                    continue
                try:
                    cid = int(parts[1])
                    amt = float(parts[2])
                    ts = parts[3]
                except:
                    continue
                donations.append({
                    "charity_id": cid,
                    "charity_name": charities.get(cid, {}).get('name', 'Unknown'),
                    "amount": amt,
                    "timestamp": ts
                })
        # sort by timestamp descending
        donations.sort(key=lambda x: x['timestamp'], reverse=True)
        return donations

    def get_total_donations_for_charity(self, charity_id):
        total = 0.0
        if not os.path.exists(self.donations_file):
            return total
        with open(self.donations_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 4:
                    continue
                try:
                    cid = int(parts[1])
                    amt = float(parts[2])
                except:
                    continue
                if cid == charity_id:
                    total += amt
        return total