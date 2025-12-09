from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import os

# ---------- FOLDER SETUP ----------
UPLOAD_FOLDER = 'uploads/tasks'
INTERNSHIP_UPLOAD_FOLDER = 'uploads/internship_applications'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(INTERNSHIP_UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = 'super_secret_key'

# ---------- DATABASE CONNECTION ----------
def db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="internship_db"
    )

# ---------- HOME ----------
@app.route('/')
def index():
    return render_template('index.html')

# ---------- REGISTER ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        con = db()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password, role))
        con.commit()
        con.close()

        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        con = db()
        cur = con.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        con.close()

        if user:
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']

            flash('Login successful!')

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('intern_dashboard'))
        else:
            flash('Invalid email or password!')
    return render_template('login.html')

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.')
    return redirect(url_for('index'))

# ---------- ADMIN DASHBOARD ----------
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized Access!')
        return redirect(url_for('login'))

    con = db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM internships")
    internships = cur.fetchall()
    con.close()

    return render_template('dashboard.html', internships=internships, user=session)

# ---------- ADD INTERNSHIP ----------
@app.route('/add_internship', methods=['GET', 'POST'])
def add_internship():
    if 'user_id' not in session:
        flash("Please log in first.", "danger")
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        duration = request.form['duration']

        con = db()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO internships (title, description, duration)
            VALUES (%s, %s, %s)
        """, (title, description, duration))
        con.commit()
        con.close()

        flash("Internship added successfully!", "success")

        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('intern_dashboard'))

    return render_template('add_internship.html', user=session)

# ---------- ADD TASK ----------
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():
    if 'user_id' not in session:
        flash('Unauthorized Access!')
        return redirect(url_for('login'))

    if request.method == 'POST':
        task_title = request.form['task_title']
        description = request.form['description']
        deadline = request.form['deadline']

        con = db()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO tasks (task_title, description, deadline)
            VALUES (%s, %s, %s)
        """, (task_title, description, deadline))
        con.commit()
        con.close()

        flash('Task added successfully!')

        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('intern_dashboard'))

    return render_template('add_task.html', user=session)

# ---------- INTERN DASHBOARD ----------
@app.route('/intern_dashboard')
def intern_dashboard():
    if 'user_id' not in session or session.get('role') != 'intern':
        flash('Unauthorized Access!')
        return redirect(url_for('login'))

    con = db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM tasks")
    tasks = cur.fetchall()
    con.close()

    return render_template('intern_dashboard.html', tasks=tasks, user=session)

# ---------- APPLY INTERNSHIP ----------
@app.route('/apply_internship', methods=['GET', 'POST'])
def apply_internship():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        internship_title = request.form['internship_title']

        # ✅ Example: Save data to DB (optional)
        # db.insert_internship_application(name, email, phone, internship_title)

        flash("✅ Internship application submitted successfully!")
        return redirect(url_for('apply_internship'))  # reload page to show message

    return render_template('apply_internship.html')

# ---------- APPLY TASK ----------
@app.route('/apply_task', methods=['GET', 'POST'])
def apply_task():
    if request.method == 'POST':
        task_name = request.form['task_name']
        task_description = request.form['task_description']

        # ✅ Example: you can save this data in your database here
        # db.insert_task(task_name, task_description)

        flash("✅ Task submitted successfully!")
        return redirect(url_for('apply_task'))  # reload page to show message

    return render_template('add_task.html')

# ---------- PERFORMANCE ----------
@app.route('/performance')
def performance():
    if 'user_id' not in session:
        flash('Please log in to continue.')
        return redirect(url_for('login'))

    return render_template('performance.html', user=session)

# ---------- PROGRESS ----------
@app.route('/progress')
def progress():
    if 'user_id' not in session:
        flash('Please log in to continue.')
        return redirect(url_for('login'))

    return render_template('progress.html', user=session)

# ---------- STATIC PAGES ----------
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True, port=5055)
