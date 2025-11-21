from flask import Flask, render_template, request, redirect, session
from werkzeug.utils import secure_filename
import sqlite3, os

app = Flask(__name__)
app.secret_key = "secret123"
app.config['UPLOAD_FOLDER'] = "static/uploads"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("lostfound.db")
    cur = conn.cursor()
    # items table
    cur.execute('''CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT,
                    title TEXT,
                    description TEXT,
                    location TEXT,
                    image TEXT,
                    status TEXT DEFAULT 'pending',
                    username TEXT
                )''')
    # receivers table with srn column
    cur.execute('''CREATE TABLE IF NOT EXISTS receivers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER,
                    receiver_name TEXT,
                    receiver_mobile TEXT,
                    receiver_srn TEXT,
                    FOREIGN KEY(item_id) REFERENCES items(id)
                )''')
    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")

# ---------- REPORT LOST ----------
@app.route("/lost", methods=["GET", "POST"])
def lost():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        location = request.form.get("location")
        username = request.form.get("username")

        image = request.files.get("image")
        filename = secure_filename(image.filename) if image else ""
        if image:
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("lostfound.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO items (type, title, description, location, image, username) VALUES (?, ?, ?, ?, ?, ?)",
                    ("lost", title, description, location, filename, username))
        conn.commit()
        conn.close()

        return redirect("/")
    return render_template("lost.html")

# ---------- REPORT FOUND ----------
@app.route("/found", methods=["GET", "POST"])
def found():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        location = request.form.get("location")
        username = request.form.get("username")

        image = request.files.get("image")
        filename = secure_filename(image.filename) if image else ""
        if image:
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("lostfound.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO items (type, title, description, location, image, username) VALUES (?, ?, ?, ?, ?, ?)",
                    ("found", title, description, location, filename, username))
        conn.commit()
        conn.close()

        return redirect("/")
    return render_template("found.html")

# ---------- SEARCH LOST ----------
@app.route("/search_lost")
def search_lost():
    query = request.args.get("q", "")
    conn = sqlite3.connect("lostfound.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT i.id, i.type, i.title, i.description, i.location, i.image, i.status, i.username,
               r.receiver_name, r.receiver_mobile, r.receiver_srn
        FROM items i
        LEFT JOIN receivers r ON i.id = r.item_id
        WHERE i.type='lost' AND (i.title LIKE ? OR i.description LIKE ?)
    """, (f'%{query}%', f'%{query}%'))
    items = cur.fetchall()
    conn.close()
    return render_template("search.html", items=items, query=query, title="Lost Items")

# ---------- SEARCH FOUND ----------
@app.route("/search_found")
def search_found():
    query = request.args.get("q", "")
    conn = sqlite3.connect("lostfound.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT i.id, i.type, i.title, i.description, i.location, i.image, i.status, i.username,
               r.receiver_name, r.receiver_mobile, r.receiver_srn
        FROM items i
        LEFT JOIN receivers r ON i.id = r.item_id
        WHERE i.type='found' AND (i.title LIKE ? OR i.description LIKE ?)
    """, (f'%{query}%', f'%{query}%'))
    items = cur.fetchall()
    conn.close()
    return render_template("search.html", items=items, query=query, title="Found Items")

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "123":
            session["logged_in"] = True
            item_id = session.get("item_id")
            return redirect(f"/receiver_details/{item_id}" if item_id else "/")
        return "Invalid username or password!"
    return render_template("login.html")

# ---------- MARK RECEIVED ----------
@app.post("/received/<int:item_id>")
def received(item_id):
    session["item_id"] = item_id
    return redirect("/login")

# ---------- RECEIVER DETAILS PAGE ----------
@app.route("/receiver_details/<int:item_id>", methods=["GET", "POST"])
def receiver_details(item_id):
    if not session.get("logged_in"):
        return redirect("/login")
    if request.method == "POST":
        receiver_name = request.form.get("name")
        receiver_mobile = request.form.get("mobile")
        receiver_srn = request.form.get("srn")

        # Save to receivers table
        conn = sqlite3.connect("lostfound.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO receivers (item_id, receiver_name, receiver_mobile, receiver_srn) VALUES (?, ?, ?, ?)",
                    (item_id, receiver_name, receiver_mobile, receiver_srn))
        # Update item status
        cur.execute("UPDATE items SET status='received' WHERE id=?", (item_id,))
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("receiver_details.html", item_id=item_id)

if __name__ == "__main__":
    app.run(debug=True)
