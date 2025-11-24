from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os, io, csv
try:
    import pandas as pd
except:
    pd = None
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
except:
    canvas = None

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)
DB_PATH = os.path.join(os.path.dirname(__file__), "feedback.db")

def connect_db():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = connect_db(); c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, department TEXT,
        category TEXT, message TEXT, status TEXT, date TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS intern_feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, status TEXT, date TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, password TEXT, role TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, item_type TEXT, item_id INTEGER,
        action TEXT, old_status TEXT, new_status TEXT, admin_user TEXT, note TEXT, timestamp TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS surveys (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, created_at TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS survey_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, survey_id INTEGER, question TEXT, qtype TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS survey_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, survey_id INTEGER, question_id INTEGER, respondent TEXT, answer TEXT, submitted_at TIMESTAMP)""")
    # seed users
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)", ('admin','admin123','admin'))
    conn.commit(); conn.close()

init_db()

@app.route('/', defaults={'path': 'home.html'})
@app.route('/<path:path>')
def static_proxy(path):
    if os.path.exists(path):
        return send_from_directory('.', path)
    return send_from_directory('.', 'home.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    username = data.get('username'); password = data.get('password')
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT id, role FROM users WHERE username=? AND password=?', (username, password))
    row = c.fetchone(); conn.close()
    if row:
        return jsonify({'status':'success','role': row[1]})
    return jsonify({'status':'fail'})

@app.route('/api/submit', methods=['POST'])
def submit_feedback():
    data = request.json or {}
    conn = connect_db(); c = conn.cursor()
    c.execute('INSERT INTO feedback (name, department, category, message, status, date) VALUES (?, ?, ?, ?, ?, ?)',
              (data.get('name'), data.get('department'), data.get('category'), data.get('message'), 'Pending', datetime.now()))
    fid = c.lastrowid
    c.execute('INSERT INTO history (item_type,item_id,action,old_status,new_status,admin_user,note,timestamp) VALUES (?,?,?,?,?,?,?,?)',
              ('feedback', fid, 'created', None, 'Pending', None, None, datetime.now()))
    conn.commit(); conn.close()
    return jsonify({'message':'Feedback submitted!'})

@app.route('/api/submit_intern', methods=['POST'])
def submit_intern():
    data = request.json or {}
    conn = connect_db(); c = conn.cursor()
    c.execute('INSERT INTO intern_feedback (message, status, date) VALUES (?, ?, ?)', (data.get('message'), 'Pending', datetime.now()))
    iid = c.lastrowid
    c.execute('INSERT INTO history (item_type,item_id,action,old_status,new_status,admin_user,note,timestamp) VALUES (?,?,?,?,?,?,?,?)',
              ('intern', iid, 'created', None, 'Pending', None, None, datetime.now()))
    conn.commit(); conn.close()
    return jsonify({'message':'Intern feedback submitted!'})

@app.route('/api/get_feedback')
def get_feedback():
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT * FROM feedback ORDER BY date DESC')
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'name':r[1],'department':r[2],'category':r[3],'message':r[4],'status':r[5],'date':str(r[6])} for r in rows])

@app.route('/api/get_intern_feedback')
def get_intern_feedback():
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT * FROM intern_feedback ORDER BY date DESC')
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'message':r[1],'status':r[2],'date':str(r[3])} for r in rows])

@app.route('/api/update_status', methods=['POST'])
def update_status():
    data = request.json or {}
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT status FROM feedback WHERE id=?', (data.get('id'),))
    old_row = c.fetchone()
    old = old_row[0] if old_row else None
    c.execute('UPDATE feedback SET status=? WHERE id=?', (data.get('status'), data.get('id')))
    c.execute('INSERT INTO history (item_type,item_id,action,old_status,new_status,admin_user,note,timestamp) VALUES (?,?,?,?,?,?,?,?)',
              ('feedback', data.get('id'), 'status_update', old, data.get('status'), data.get('admin') or 'admin', data.get('note'), datetime.now()))
    conn.commit(); conn.close()
    return jsonify({'message':'Updated'})

@app.route('/api/update_intern_status', methods=['POST'])
def update_intern_status():
    data = request.json or {}
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT status FROM intern_feedback WHERE id=?', (data.get('id'),))
    old_row = c.fetchone()
    old = old_row[0] if old_row else None
    c.execute('UPDATE intern_feedback SET status=? WHERE id=?', (data.get('status'), data.get('id')))
    c.execute('INSERT INTO history (item_type,item_id,action,old_status,new_status,admin_user,note,timestamp) VALUES (?,?,?,?,?,?,?,?)',
              ('intern', data.get('id'), 'status_update', old, data.get('status'), data.get('admin') or 'admin', data.get('note'), datetime.now()))
    conn.commit(); conn.close()
    return jsonify({'message':'Updated'})

@app.route('/api/analytics')
def analytics():
    conn = connect_db(); c = conn.cursor()
    c.execute("SELECT status, COUNT(*) FROM feedback GROUP BY status")
    status_counts = dict(c.fetchall())
    c.execute("SELECT department, COUNT(*) FROM feedback GROUP BY department")
    dept_counts = dict(c.fetchall())
    c.execute("SELECT category, COUNT(*) FROM feedback GROUP BY category")
    cat_counts = dict(c.fetchall())
    c.execute("SELECT date FROM feedback")
    rows = c.fetchall()
    dates = {}
    for r in rows:
        d = str(r[0])[:10]
        dates[d] = dates.get(d,0)+1
    conn.close()
    return jsonify({'status_counts':status_counts,'dept_counts':dept_counts,'cat_counts':cat_counts,'time_series':dates})

@app.route('/api/history')
def get_history():
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT id,item_type,item_id,action,old_status,new_status,admin_user,note,timestamp FROM history ORDER BY timestamp DESC LIMIT 200')
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'item_type':r[1],'item_id':r[2],'action':r[3],'old_status':r[4],'new_status':r[5],'admin_user':r[6],'note':r[7],'timestamp':str(r[8])} for r in rows])

@app.route('/api/surveys', methods=['GET','POST'])
def surveys():
    conn = connect_db(); c = conn.cursor()
    if request.method=='POST':
        data = request.json or {}
        c.execute('INSERT INTO surveys (title,description,created_at) VALUES (?,?,?)', (data.get('title'), data.get('description'), datetime.now()))
        conn.commit(); conn.close()
        return jsonify({'message':'Created'})
    c.execute('SELECT id,title,description,created_at FROM surveys ORDER BY created_at DESC')
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'title':r[1],'description':r[2],'created_at':str(r[3])} for r in rows])

@app.route('/api/surveys/<int:sid>/questions', methods=['GET','POST'])
def survey_questions(sid):
    conn = connect_db(); c = conn.cursor()
    if request.method=='POST':
        data = request.json or {}
        c.execute('INSERT INTO survey_questions (survey_id,question,qtype) VALUES (?,?,?)', (sid, data.get('question'), data.get('qtype','text')))
        conn.commit(); conn.close()
        return jsonify({'message':'Added'})
    c.execute('SELECT id,question,qtype FROM survey_questions WHERE survey_id=?', (sid,))
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'question':r[1],'qtype':r[2]} for r in rows])

@app.route('/api/surveys/<int:sid>/submit', methods=['POST'])
def survey_submit(sid):
    data = request.json or {}
    responses = data.get('responses',[])
    respondent = data.get('respondent','anonymous')
    conn = connect_db(); c = conn.cursor()
    for resp in responses:
        c.execute('INSERT INTO survey_responses (survey_id,question_id,respondent,answer,submitted_at) VALUES (?,?,?,?,?)',
                  (sid, resp.get('question_id'), respondent, resp.get('answer'), datetime.now()))
    conn.commit(); conn.close()
    return jsonify({'message':'Submitted'})

@app.route('/api/surveys/<int:sid>/results')
def survey_results(sid):
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT question_id,answer,COUNT(*) FROM survey_responses WHERE survey_id=? GROUP BY question_id,answer', (sid,))
    rows = c.fetchall(); conn.close()
    results = {}
    for r in rows:
        qid = r[0]; ans = r[1]; cnt = r[2]
        results.setdefault(str(qid), {})[ans] = cnt
    return jsonify(results)

@app.route('/api/export/csv')
def export_csv():
    conn = connect_db(); c = conn.cursor()
    c.execute('SELECT id,name,department,category,message,status,date FROM feedback')
    rows = c.fetchall(); conn.close()
    si = io.StringIO(); cw = csv.writer(si)
    cw.writerow(['id','name','department','category','message','status','date'])
    cw.writerows(rows)
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=feedback.csv"
    output.headers["Content-type"] = "text/csv"
    return output

if __name__ == '__main__':
    app.run(debug=True)
