from flask import Flask, render_template, request, redirect
import sqlite3
import requests

app = Flask(__name__)

# Database Initialization
def init_db():
    conn = sqlite3.connect('crm.db')
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS leads(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        requirement TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Add Lead
@app.route('/add', methods=['POST'])
def add_lead():

    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    requirement = request.form['requirement']

    conn = sqlite3.connect('crm.db')
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO leads(name,email,phone,requirement,status)
    VALUES(?,?,?,?,?)
    """, (name, email, phone, requirement, "New Lead"))

    conn.commit()
    conn.close()

    # Demo API Integration
    try:
        requests.post(
            "https://jsonplaceholder.typicode.com/posts",
            json={
                "name": name,
                "email": email,
                "phone": phone
            },
            timeout=5
        )
    except Exception as e:
        print("API Error:", e)

    # Demo Email Log
    print(f"Email sent to {email}")

    return redirect('/dashboard')

# Dashboard
@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('crm.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM leads")
    leads = cur.fetchall()

    cur.execute("SELECT COUNT(*) FROM leads")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM leads WHERE status='Won'")
    won = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM leads WHERE status='Lost'")
    lost = cur.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        leads=leads,
        total=total,
        won=won,
        lost=lost
    )

# Update Lead Status
@app.route('/update/<int:id>/<status>')
def update(id, status):

    conn = sqlite3.connect('crm.db')
    cur = conn.cursor()

    cur.execute(
        "UPDATE leads SET status=? WHERE id=?",
        (status, id)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')

if __name__ == '__main__':
    app.run(debug=True)
