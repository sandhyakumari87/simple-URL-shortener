from flask import Flask, request, redirect, render_template
import sqlite3
import random
import string

app = Flask(__name__)

DATABASE = "database.db"


# Create Database
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()


# Generate Random Short Code
def generate_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


@app.route("/", methods=["GET", "POST"])
def home():
    short_url =  None
    if request.method == "POST":
        original_url = request.form["url"]
        code = generate_code()
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO urls(original_url, short_code) VALUES (?,?)",
            (original_url, code)
        )

        conn.commit()
        conn.close()

        short_url = request.host_url + code

    return render_template("index.html", short_url=short_url)


@app.route("/<code>")
def redirect_url(code):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT original_url FROM urls WHERE short_code=?",
        (code,)
    )

    data = cursor.fetchone()
    conn.close()

    if data:
        return redirect(data[0])

    return "URL Not Found"


if __name__ == "__main__":
    app.run(debug=True)