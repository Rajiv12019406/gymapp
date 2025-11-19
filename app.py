from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DATABASE = "gym.db"

# ---------------- Database Functions ----------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            age INTEGER NOT NULL,
            plan TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)
    db.commit()

@app.route("/initdb")
def init_database():
    init_db()
    return "Gym members table created!"

# ---------------- Home Page ----------------
@app.route("/")
def home():
    return render_template("homepage.html")
   

# ---------------- Signup ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("signup.html")

    # POST request
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    age = request.form.get("age")
    plan = request.form.get("plan")
    password = request.form.get("password")
    
    # Ensure age is integer
    try:
        age = int(age)
    except ValueError:
        return "<h3>Age must be a number!</h3>"

    hashed_password = generate_password_hash(password)
    
    db = get_db()
    try:
        db.execute(
            "INSERT INTO members (name, email, phone, age, plan, password) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, phone, age, plan, hashed_password)
        )
        db.commit()
        return "<h3>Signup Successful!</h3><a href='/login'>Login Here</a>"
    except sqlite3.IntegrityError:
        return "<h3>Email already exists! Try again.</h3>"

# ---------------- Login ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("loginpage.html")

    email = request.form.get("email")
    password = request.form.get("password")
   
    db = get_db()
    user = db.execute("SELECT * FROM members WHERE email = ?", (email,)).fetchone()
    
    if user and check_password_hash(user["password"], password):
        # Pass username via query parameter
        
        return redirect(url_for("dashboard", user_name=user["name"]))
    else:
        print()
        return "<h3>Invalid email or password!</h3>"

# ---------------- Dashboard ----------------
@app.route("/dashboard")
def dashboard():
    user_name = request.args.get("user_name", "User")
    return f'''
    <h1>Welcome, {user_name}!</h1>
    <a href="/">Home</a>
    '''

if __name__ == "__main__":
    app.run(debug=True)
