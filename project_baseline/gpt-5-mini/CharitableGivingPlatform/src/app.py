from flask import Flask, render_template, request, redirect, url_for, session, flash
from storage import Storage
import os

app = Flask(__name__)
app.secret_key = "super-secret-key-change-me"

# Ensure data directory and initial files exist
storage = Storage(data_dir=os.path.join(os.path.dirname(__file__), "..", "data"))
storage.ensure_data_files()

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if storage.verify_user(username, password):
            session["username"] = username
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password", "error")
            return render_template("login.html")
    else:
        return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()

        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template("register.html")

        if storage.user_exists(username):
            flash("Username already exists. Choose another one.", "error")
            return render_template("register.html")

        storage.add_user({
            "username": username,
            "password": password,
            "full_name": full_name,
            "email": email
        })
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))
    else:
        return render_template("register.html")

def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapped

@app.route("/dashboard")
@login_required
def dashboard():
    username = session.get("username")
    charities = storage.load_charities()
    donations = storage.load_donations_for_user(username)
    # Attach charity name to each donation for display
    charity_map = {c["id"]: c["name"] for c in charities}
    for d in donations:
        d["charity_name"] = charity_map.get(d["charity_id"], "Unknown")
    return render_template("dashboard.html", username=username, charities=charities, donations=donations)

@app.route("/charity/<charity_id>", methods=["GET", "POST"])
@login_required
def charity_detail(charity_id):
    charity = storage.get_charity_by_id(charity_id)
    if not charity:
        flash("Charity not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        amount_str = request.form.get("amount", "").strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError()
        except ValueError:
            flash("Please enter a valid donation amount greater than 0.", "error")
            return render_template("charity_details.html", charity=charity)

        donation = {
            "username": session.get("username"),
            "charity_id": charity_id,
            "amount": amount
        }
        storage.add_donation(donation)
        flash(f"Thank you for donating ${amount:.2f} to {charity['name']}!", "success")
        return redirect(url_for("charity_detail", charity_id=charity_id))
    else:
        return render_template("charity_details.html", charity=charity)

@app.route("/logout")
@login_required
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)