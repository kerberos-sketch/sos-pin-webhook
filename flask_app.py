from flask import Flask, request
import random
import os
import psycopg2  # For PostgreSQL

app = Flask(__name__)

# Get DB connection from env var (Render provides DATABASE_URL)
def get_db_connection():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    return conn

def load_pin():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS pin_table (id SERIAL PRIMARY KEY, current_pin VARCHAR(4));")
    cur.execute("SELECT current_pin FROM pin_table LIMIT 1;")
    row = cur.fetchone()
    if row:
        return row[0]
    return None

def save_pin(pin):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM pin_table;")  # Clear old
    cur.execute("INSERT INTO pin_table (current_pin) VALUES (%s);", (pin,))
    conn.commit()
    cur.close()
    conn.close()

SECRET_KEY = os.environ.get('SECRET_KEY', '5b9ZXkHjYJYXO7O4lLvVm70D8w_kn9Uv2rrtEMn3oTc')  # Set in Render env vars

@app.route('/current', methods=['GET'])
def get_current():
    key = request.args.get('key')
    if key != SECRET_KEY:
        return 'Unauthorized', 401
    current = load_pin()
    return current if current else 'No PIN set'

@app.route('/generate', methods=['GET'])
def generate():
    key = request.args.get('key')
    if key != SECRET_KEY:
        return 'Unauthorized', 401
    new_pin = '{:04d}'.format(random.randint(0, 9999))
    save_pin(new_pin)
    return new_pin

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))