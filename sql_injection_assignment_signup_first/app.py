from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-for-a-local-classroom-demo"
DB_PATH = Path(__file__).with_name("students.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            age INTEGER,
            phone TEXT
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if count == 0:
        conn.executemany("""
            INSERT INTO students
            (first_name, last_name, username, password, age, phone)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            ("John", "Beringer", "JohnB", "jb1234+", 27, "673318829"),
            ("Mary", "Tanyi", "MaryT", "mary123", 23, "677112233"),
            ("Peter", "Neba", "PeterN", "peter456", 25, "650445566"),
        ])
    conn.commit()
    conn.close()


@app.route("/")
def home():
    # Start at signup, as requested.
    return redirect(url_for("signup"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        age = request.form.get("age", "").strip()
        phone = request.form.get("phone", "").strip()

        if not all([first_name, last_name, username, password, age, phone]):
            flash("Please complete every field.")
            return render_template("signup.html")

        try:
            age_value = int(age)
            if age_value < 1 or age_value > 120:
                raise ValueError
        except ValueError:
            flash("Please enter a valid age.")
            return render_template("signup.html")

        conn = get_db()
        try:
            # Parameterized INSERT: safer handling of signup input.
            conn.execute("""
                INSERT INTO students
                (first_name, last_name, username, password, age, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (first_name, last_name, username, password, age_value, phone))
            conn.commit()
        except sqlite3.IntegrityError:
            flash("That username is already registered. Please choose another.")
            return render_template("signup.html")
        finally:
            conn.close()

        flash("Registration successful. Please log in.")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # INTENTIONALLY VULNERABLE for a controlled, local SQL-injection lesson.
        # Do not use string concatenation for SQL in real applications.
        query = (
            "SELECT * FROM students "
            f"WHERE username = '{username}' AND password = '{password}'"
        )

        conn = get_db()
        try:
            student = conn.execute(query).fetchone()
        except sqlite3.Error:
            student = None
            flash("The database rejected the query.")
        finally:
            conn.close()

        if student:
            session["logged_in"] = True
            return redirect(url_for("records"))
        flash("Invalid username or password.")
    return render_template("login.html")


@app.route("/records", methods=["GET", "POST"])
def records():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    students = []
    searched = False
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        searched = True

        # INTENTIONALLY VULNERABLE for the local classroom demonstration.
        query = (
            "SELECT first_name, last_name, username, password, age, phone "
            f"FROM students WHERE username = '{username}' "
            f"AND password = '{password}'"
        )

        conn = get_db()
        try:
            students = conn.execute(query).fetchall()
        except sqlite3.Error:
            flash("The database rejected the search query.")
        finally:
            conn.close()

    return render_template("records.html", students=students, searched=searched)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    # Local machine only: do not expose this intentionally vulnerable lab publicly.
    app.run(host="127.0.0.1", port=5000, debug=True)
