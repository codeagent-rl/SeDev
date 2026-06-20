import os


def ensure_data_files(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    users = os.path.join(data_dir, "users.txt")
    cultures = os.path.join(data_dir, "cultures.txt")
    facts = os.path.join(data_dir, "facts.txt")
    bookmarks = os.path.join(data_dir, "bookmarks.txt")

    # Create files if missing and populate sample data
    if not os.path.exists(users):
        with open(users, "w", encoding="utf-8") as f:
            # pre-generated test users (passwords stored in plain text per requirements)
            f.write("test1|pass1\n")
            f.write("alice|alice123\n")
            f.write("bob|bobpass\n")

    if not os.path.exists(cultures):
        with open(cultures, "w", encoding="utf-8") as f:
            # id|name|summary
            f.write("1|Japan|An island nation known for its traditions, technology, and cuisine.\n")
            f.write("2|India|A diverse country with rich history, languages, and cultural traditions.\n")
            f.write("3|Brazil|A vibrant country famous for its music, dance, and festivals.\n")

    if not os.path.exists(facts):
        with open(facts, "w", encoding="utf-8") as f:
            # id|culture_id|title|content
            f.write("1|1|Tea Ceremony|The Japanese tea ceremony (chanoyu) is a ritualized preparation of matcha tea emphasizing harmony and respect.\n")
            f.write("2|1|Cherry Blossoms|Hanami is the tradition of enjoying the transient beauty of cherry blossoms each spring.\n")
            f.write("3|2|Festival of Lights|Diwali, the festival of lights, symbolizes the victory of light over darkness.\n")
            f.write("4|2|Yoga Origins|Yoga originated in ancient India and is both a physical discipline and a spiritual practice.\n")
            f.write("5|3|Carnival|Brazil's Carnival is a massive festival held before Lent, featuring parades, music, and dance.\n")
            f.write("6|3|Capoeira|Capoeira is an Afro-Brazilian martial art blending dance, acrobatics, and music.\n")

    if not os.path.exists(bookmarks):
        with open(bookmarks, "w", encoding="utf-8") as f:
            # username|fact_id
            f.write("alice|1\n")
            f.write("alice|5\n")
            f.write("bob|4\n")


def read_users(data_dir):
    path = os.path.join(data_dir, "users.txt")
    users = {}
    if not os.path.exists(path):
        return users
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 2:
                username, password = parts[0], parts[1]
                users[username] = password
    return users


def add_user(data_dir, username, password):
    path = os.path.join(data_dir, "users.txt")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{username}|{password}\n")


def verify_user(data_dir, username, password):
    users = read_users(data_dir)
    return users.get(username) == password


def get_all_cultures(data_dir):
    path = os.path.join(data_dir, "cultures.txt")
    cultures = []
    if not os.path.exists(path):
        return cultures
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 3:
                cid, name, summary = parts[0], parts[1], "|".join(parts[2:])
                cultures.append({"id": cid, "name": name, "summary": summary})
    return cultures


def get_culture_by_id(data_dir, cid):
    cultures = get_all_cultures(data_dir)
    for c in cultures:
        if c["id"] == str(cid):
            return c
    return None


def get_facts_by_culture(data_dir, cid):
    path = os.path.join(data_dir, "facts.txt")
    facts = []
    if not os.path.exists(path):
        return facts
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 4:
                fid = parts[0]
                culture_id = parts[1]
                title = parts[2]
                content = "|".join(parts[3:])
                if culture_id == str(cid):
                    facts.append({"id": fid, "culture_id": culture_id, "title": title, "content": content})
    return facts


def get_fact_by_id(data_dir, fid):
    path = os.path.join(data_dir, "facts.txt")
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 4:
                id_ = parts[0]
                culture_id = parts[1]
                title = parts[2]
                content = "|".join(parts[3:])
                if id_ == str(fid):
                    culture = get_culture_by_id(data_dir, culture_id)
                    return {
                        "id": id_,
                        "culture_id": culture_id,
                        "title": title,
                        "content": content,
                        "culture_name": culture["name"] if culture else "",
                    }
    return None


def search_cultures_and_facts(data_dir, query):
    q = query.lower()
    cultures = get_all_cultures(data_dir)
    matched = []
    for c in cultures:
        if q in c["name"].lower() or q in c["summary"].lower():
            matched.append(c)
            continue
        # search facts
        facts = get_facts_by_culture(data_dir, c["id"])
        found = False
        for f in facts:
            if q in f["title"].lower() or q in f["content"].lower():
                matched.append(c)
                found = True
                break
        if found:
            continue
    return matched


def get_user_bookmarks(data_dir, username):
    path = os.path.join(data_dir, "bookmarks.txt")
    bookmarks = []
    if not os.path.exists(path):
        return bookmarks
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 2:
                user, fid = parts[0], parts[1]
                if user == username:
                    bookmarks.append(fid)
    return bookmarks


def add_bookmark(data_dir, username, fact_id):
    # avoid duplicate
    current = get_user_bookmarks(data_dir, username)
    if str(fact_id) in current:
        return
    path = os.path.join(data_dir, "bookmarks.txt")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{username}|{fact_id}\n")


def remove_bookmark(data_dir, username, fact_id):
    path = os.path.join(data_dir, "bookmarks.txt")
    if not os.path.exists(path):
        return
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 2:
                user, fid = parts[0], parts[1]
                if user == username and fid == str(fact_id):
                    continue
                lines.append(f"{user}|{fid}")
    with open(path, "w", encoding="utf-8") as f:
        for l in lines:
            f.write(l + "\n")