import os
import pymysql
from flask import Flask, request, jsonify
app = Flask(__name__)
DB_CONFIG = dict(host=os.environ['RDS_HOST'], user=os.environ['RDS_USER'], password=os.environ['RDS_PASSWORD'], database=os.getenv('RDS_DB','feedbackdb'), ssl={'ca':os.environ['RDS_CA']}, ssl_verify_identity=True, cursorclass=pymysql.cursors.DictCursor)
@app.get('/')
def health():
    return jsonify(status='Flask is running')
@app.post('/submit')
def submit():
    data = request.get_json(silent=True) or {}
    if not all(isinstance(data.get(k),str) and data[k].strip() for k in ('name','email','feedback')):
        return jsonify(message='All fields are required'), 400
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute('INSERT INTO feedback (name,email,feedback) VALUES (%s,%s,%s)', tuple(data[k] for k in ('name','email','feedback')))
        conn.commit()
    finally:
        conn.close()
    return jsonify(message='Feedback submitted successfully!')
