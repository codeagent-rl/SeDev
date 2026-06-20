import os
import hashlib
import time
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_FILE = os.path.join(DATA_DIR, "users.txt")
EVENTS_FILE = os.path.join(DATA_DIR, "events.txt")
REMINDERS_FILE = os.path.join(DATA_DIR, "reminders.txt")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for f in [USERS_FILE, EVENTS_FILE, REMINDERS_FILE]:
        if not os.path.exists(f):
            with open(f, "w", encoding="utf-8") as fh:
                if f == EVENTS_FILE:
                    # If events file is created here, populate with sample events
                    fh.write(
                        "1|Chinese New Year|2026-02-17|Festival|China|Marking the beginning of the lunar new year.|Chinese New Year is celebrated with family reunions, fireworks, and lion dances.\n"
                    )
                    fh.write(
                        "2|Diwali|2026-11-04|Festival|India|Festival of Lights.|Diwali celebrates the victory of light over darkness with lamps, sweets, and fireworks.\n"
                    )
                    fh.write(
                        "3|Carnival|2026-02-21|Festival|Brazil|Large festival with parades and samba.|Carnival in Rio features elaborate floats, costumes, and street parties.\n"
                    )
                    fh.write(
                        "4|Oktoberfest|2026-09-19|Festival|Germany|Beer festival in Munich.|Oktoberfest is a world-famous beer festival with traditional music and food.\n"
                    )
                    fh.write(
                        "5|Hanami|2026-04-01|Cultural|Japan|Cherry blossom viewing.|Hanami is the traditional custom of enjoying the transient beauty of flowers, especially cherry blossoms.\n"
                    )
                else:
                    fh.write("")


ensure_data_files()


def hash_password(password: str) -> str:
    # Use sha256 for simple hashing (not ideal for production)
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def read_users():
    users = {}
    if not os.path.exists(USERS_FILE):
        return users
    with open(USERS_FILE, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            if ":" not in line:
                continue
            username, pwd = line.split(":", 1)
            users[username] = pwd
    return users


def add_user(username: str, password: str):
    users = read_users()
    if username in users:
        return False, "Username already exists."
    hashed = hash_password(password)
    with open(USERS_FILE, "a", encoding="utf-8") as fh:
        fh.write(f"{username}:{hashed}\n")
    return True, "User created."


def verify_user(username: str, password: str) -> bool:
    users = read_users()
    if username not in users:
        return False
    return users[username] == hash_password(password)


def read_events():
    events = []
    if not os.path.exists(EVENTS_FILE):
        return events
    with open(EVENTS_FILE, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            # Expecting id|title|date|category|location|summary|details
            if len(parts) < 7:
                continue
            event = {
                "id": parts[0],
                "title": parts[1],
                "date": parts[2],
                "category": parts[3],
                "location": parts[4],
                "summary": parts[5],
                "details": parts[6],
            }
            # Normalize date
            try:
                datetime.strptime(event["date"], "%Y-%m-%d")
            except Exception:
                # invalid date, set far future
                event["date"] = "9999-12-31"
            events.append(event)
    return events


def get_event_by_id(event_id: str):
    events = read_events()
    for e in events:
        if e["id"] == event_id:
            return e
    return None


def search_events(query: str = "", category: str = "", date: str = ""):
    events = read_events()
    results = []
    q = query.lower().strip()
    for e in events:
        matches = True
        if q:
            if not (
                q in e["title"].lower()
                or q in e["summary"].lower()
                or q in e["details"].lower()
                or q in e["location"].lower()
            ):
                matches = False
        if category:
            if e["category"].lower() != category.lower():
                matches = False
        if date:
            # support exact date or YYYY-MM prefix
            if not e["date"].startswith(date):
                matches = False
        if matches:
            results.append(e)
    return results


def read_reminders():
    reminders = []
    if not os.path.exists(REMINDERS_FILE):
        return reminders
    with open(REMINDERS_FILE, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            # username|event_id|timestamp
            if len(parts) < 3:
                continue
            reminders.append({"username": parts[0], "event_id": parts[1], "added_at": parts[2]})
    return reminders


def read_reminders_for_user(username: str):
    allr = read_reminders()
    return [r for r in allr if r["username"] == username]


def add_reminder(username: str, event_id: str):
    # Prevent duplicate reminders for same user + event
    existing = read_reminders_for_user(username)
    if any(r["event_id"] == event_id for r in existing):
        return False, "You already have a reminder for this event."
    ts = str(int(time.time()))
    with open(REMINDERS_FILE, "a", encoding="utf-8") as fh:
        fh.write(f"{username}|{event_id}|{ts}\n")
    return True, "Reminder added."


def remove_reminder(username: str, event_id: str):
    modified = False
    reminders = read_reminders()
    new = []
    for r in reminders:
        if r["username"] == username and r["event_id"] == event_id:
            modified = True
            continue
        new.append(r)
    if modified:
        with open(REMINDERS_FILE, "w", encoding="utf-8") as fh:
            for r in new:
                fh.write(f"{r['username']}|{r['event_id']}|{r['added_at']}\n")
    return modified