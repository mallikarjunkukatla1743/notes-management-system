from flask import Flask, render_template, request, redirect, session, flash, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "myverysecretkey"

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# ---------------- DATABASE ----------------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row   # Allows dictionary-style access
    return conn



# ---------------- HOME ----------------
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('view_notes'))
    return redirect(url_for('login'))


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (first_name,last_name,email,username,password) VALUES (?,?,?,?,?)",
            (
                request.form['first_name'],
                request.form['last_name'],
                request.form['email'],
                request.form['username'],
                generate_password_hash(request.form['password'])
            )
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE username=?",
                    (request.form['username'],))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and check_password_hash(user['password'],
                                        request.form['password']):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            flash("Login successful!", "success")
            return redirect(url_for('view_notes'))
        else:
            flash("Invalid credentials", "danger")

    return render_template('login.html')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------- ADD NOTE ----------------
@app.route('/add', methods=['GET', 'POST'])
def add_note():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        user_id = session['user_id']

        image = request.files.get('image')
        image_name = None

        if image and image.filename != "":
            image_name = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_name))

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO notes (title, content, image, user_id) VALUES (?,?,?,?)",
            (title, content, image_name, user_id)
        )
        conn.commit()
        cur.close()
        conn.close()

        return redirect(url_for('view_notes'))

    return render_template('addnote.html')

# ---------------- VIEW ALL NOTES ----------------
@app.route('/view_notes')
def view_notes():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Get search term from the URL
    search_query = request.args.get('search', '')

    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        # Search using SQL LIKE
        query = "SELECT * FROM notes WHERE user_id=? AND title LIKE ? ORDER BY id DESC"
        cur.execute(query, (session['user_id'], f"%{search_query}%"))
    else:
        # Standard View
        cur.execute("SELECT * FROM notes WHERE user_id=? ORDER BY id DESC", (session['user_id'],))
    
    notes = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('viewnotes.html', notes=notes)


# ---------------- VIEW SINGLE NOTE ----------------
@app.route('/viewnote/<int:note_id>')
def view_note(note_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM notes WHERE id=? AND user_id=?",
        (note_id, session['user_id'])
    )
    note = cur.fetchone()

    cur.close()
    conn.close()

    if not note:
        flash("Note not found.", "danger")
        return redirect(url_for('view_notes'))   # ✅ fixed redirect

    return render_template('singlenote.html', note=note)



# ---------------- UPDATE NOTE ----------------
@app.route('/updatenote/<int:note_id>', methods=['GET', 'POST'])
def update_note(note_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cur = conn.cursor()

    # Fetch existing note
    cur.execute(
        "SELECT * FROM notes WHERE id=? AND user_id=?",
        (note_id, session['user_id'])
    )
    note = cur.fetchone()

    if not note:
        flash("Note not found.", "danger")
        return redirect(url_for('view_notes'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        # Get uploaded files
        image = request.files.get('image')
        file = request.files.get('file')
        pdf = request.files.get('pdf')

        image_filename = note['image']
        file_filename = note['file']
        pdf_filename = note['pdf']

        upload_folder = os.path.join('static', 'uploads')

        # Update Image
        if image and image.filename != "":
            image_filename = image.filename
            image.save(os.path.join(upload_folder, image_filename))

        # Update File
        if file and file.filename != "":
            file_filename = file.filename
            file.save(os.path.join(upload_folder, file_filename))

        # Update PDF
        if pdf and pdf.filename != "":
            pdf_filename = pdf.filename
            pdf.save(os.path.join(upload_folder, pdf_filename))

        # Update database
        cur.execute("""
            UPDATE notes
            SET title=?,
                content=?,
                image=?,
                file=?,
                pdf=?
            WHERE id=? AND user_id=?
        """, (
            title,
            content,
            image_filename,
            file_filename,
            pdf_filename,
            note_id,
            session['user_id']
        ))

        conn.commit()
        cur.close()
        conn.close()

        flash("Note updated successfully!", "success")
        return redirect(url_for('view_notes'))

    cur.close()
    conn.close()
    return render_template('updatenote.html', note=note)

# ---------------- DELETE NOTE ----------------
@app.route('/delete_note/<int:note_id>', methods=['POST'])
def delete_note(note_id):

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # 1️⃣ Delete the note
        cur.execute("DELETE FROM notes WHERE id=?", (note_id,))
        conn.commit()


    except Exception as e:
        print(e)
        conn.rollback()

    cur.close()
    conn.close()

    flash("Note deleted successfully!", "success")
    return redirect(url_for('view_notes'))


# ---------------- ABOUT NOTE ----------------
@app.route('/about')
def about():
    return render_template('about.html')

# ---------------- CONTACT NOTE ----------------
@app.route('/contact')
def contact():
    return render_template('contact.html')


# ---------------- FORGOT_PASSWORD NOTE ----------------
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        user_input = request.form['user']
        new_password = request.form['password']

        hashed_password = generate_password_hash(new_password)

        conn = get_db_connection()
        cur = conn.cursor()

        # Update directly using email or username
        cur.execute("""
            UPDATE users 
            SET password=? 
            WHERE email=? OR username=?
        """, (hashed_password, user_input, user_input))

        conn.commit()

        if cur.rowcount > 0:
            flash("Password updated successfully! Please login.", "success")
            cur.close()
            conn.close()
            return redirect(url_for('login'))
        else:
            flash("User not found!", "danger")

        cur.close()
        conn.close()

    return render_template('forgot_password.html')




# ---------------- DELETE ACCOUNT ----------------
@app.route('/delete_account', methods=['GET', 'POST'])
def delete_account():

    # Check if user logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # 🔥 Delete user's notes first
        cur.execute("DELETE FROM notes WHERE user_id = ?", (user_id,))

        # 🔥 Then delete user
        cur.execute("DELETE FROM users WHERE user_id = ?", (user_id,))

        conn.commit()

    except Exception as e:
        conn.rollback()
        print("Error deleting account:", e)

    finally:
        cur.close()
        conn.close()

    session.clear()
    flash("Account deleted successfully!", "success")
    return redirect(url_for('register'))




def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Create Users Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Create Notes Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        image TEXT,
        file TEXT,
        pdf TEXT,
        user_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()




# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()   # 👈 This creates database & tables
    app.run(debug=True)
