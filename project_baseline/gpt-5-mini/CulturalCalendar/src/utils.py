import os
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.txt")
EVENTS_FILE = os.path.join(DATA_DIR, "events.txt")
REMINDERS_FILE = os.path.join(DATA_DIR, "reminders.txt")

# Delimiter used in text files
DELIM = "||"


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for path in (USERS_FILE, EVENTS_FILE, REMINDERS_FILE):
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write("")


ensure_data_files()


# Users
def get_users():
    users = {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(DELIM)
            if len(parts) >= 2:
                username = parts[0]
                password = parts[1]
                users[username] = password
    return users


def add_user(username, password):
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}{DELIM}{password}\n")


def validate_user(username, password):
    users = get_users()
    return users.get(username) == password


# Events
def get_events():
    events = []
    with open(EVENTS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(DELIM)
            # id||title||date||category||location||summary||details
            if len(parts) >= 7:
                event = {
                    "id": parts[0],
                    "title": parts[1],
                    "date": parts[2],
                    "category": parts[3],
                    "location": parts[4],
                    "summary": parts[5],
                    "details": parts[6],
                }
                events.append(event)
    # sort by date if possible
    try:
        events.sort(key=lambda e: datetime.strptime(e["date"], "%Y-%m-%d"))
    except Exception:
        pass
    return events


def get_event_by_id(event_id):
    events = get_events()
    for e in events:
        if e["id"] == event_id:
            return e
    return None


def search_events(events, q="", category="", date=""):
    res = []
    q_lower = q.lower()
    for e in events:
        match = True
        if q_lower:
            if q_lower not in e["title"].lower() and q_lower not in e["summary"].lower() and q_lower not in e["details"].lower():
                match = False
        if category and category != e["category"]:
            match = False
        if date:
            # match exact date or if event date contains (simple)
            if date != e["date"]:
                match = False
        if match:
            res.append(e)
    return res


# Reminders
def add_reminder(username, event_id):
    # Ensure not duplicate
    reminders = []
    with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            reminders.append(line.split(DELIM))
    for r in reminders:
        if r[0] == username and r[1] == event_id:
            return False
    with open(REMINDERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}{DELIM}{event_id}\n")
    return True


def get_user_reminders(username):
    reminders = []
    with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(DELIM)
            if len(parts) >= 2:
                u = parts[0]
                eid = parts[1]
                if u == username:
                    event = get_event_by_id(eid)
                    if event:
                        reminders.append(event)
    # sort by date
    try:
        reminders.sort(key=lambda e: datetime.strptime(e["date"], "%Y-%m-%d"))
    except Exception:
        pass
    return reminders


def remove_reminder(username, event_id):
    lines = []
    removed = False
    with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(DELIM)
            if len(parts) >= 2:
                u = parts[0]
                eid = parts[1]
                if u == username and eid == event_id:
                    removed = True
                    continue
            lines.append(line)
    with open(REMINDERS_FILE, "w", encoding="utf-8") as f:
        for l in lines:
            f.write(l + "\n")
    return removed