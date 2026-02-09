from flask import Flask, render_template, request, redirect, url_for, flash, Response, session, send_file
import sqlite3, csv, io, os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'leeswift_premium_2026_rideinfuture'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session: return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('password') == 'admin123':
            session['logged_in'] = True
            return redirect(url_for('index'))
        flash('Invalid Key!', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    db = get_db()
    leads = db.execute('SELECT * FROM leads ORDER BY priority DESC, created_at DESC').fetchall()
    total = db.execute('SELECT COUNT(*) FROM leads').fetchone()[0]
    pending = db.execute('SELECT COUNT(*) FROM leads WHERE status = "Pending"').fetchone()[0]
    hot = db.execute('SELECT COUNT(*) FROM leads WHERE priority = "Hot"').fetchone()[0]
    db.close()
    return render_template('index.html', leads=leads, total=total, pending=pending, hot=hot)

@app.route('/add_lead', methods=['POST'])
@login_required
def add_lead():
    db = get_db()
    db.execute('INSERT INTO leads (client_name, phone, project_details, priority, follow_up_date) VALUES (?, ?, ?, ?, ?)', 
               (request.form.get('name'), request.form.get('phone'), request.form.get('details'), request.form.get('priority'), request.form.get('fdate')))
    db.commit()
    db.close()
    return redirect(url_for('index'))

@app.route('/edit_lead/<int:id>', methods=['POST'])
@login_required
def edit_lead(id):
    db = get_db()
    db.execute('UPDATE leads SET client_name=?, phone=?, project_details=?, priority=?, follow_up_date=? WHERE id=?', 
               (request.form.get('name'), request.form.get('phone'), request.form.get('details'), request.form.get('priority'), request.form.get('fdate'), id))
    db.commit()
    db.close()
    return redirect(url_for('index'))

@app.route('/toggle_status/<int:id>')
@login_required
def toggle_status(id):
    db = get_db()
    curr = db.execute('SELECT status FROM leads WHERE id = ?', (id,)).fetchone()
    new_s = 'Completed' if curr['status'] == 'Pending' else 'Pending'
    db.execute('UPDATE leads SET status = ? WHERE id = ?', (new_s, id))
    db.commit()
    db.close()
    return redirect(url_for('index'))

@app.route('/backup')
@login_required
def backup_db():
    return send_file('database.db', as_attachment=True)

@app.route('/delete/<int:id>')
@login_required
def delete_lead(id):
    db = get_db()
    db.execute('DELETE FROM leads WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)

