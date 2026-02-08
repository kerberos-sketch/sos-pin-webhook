from flask import Flask, request, jsonify
import random
import os
import psycopg2
from psycopg2 import OperationalError

app = Flask(__name__)

# Get database URL from environment variable (set by Render)
DATABASE_URL = os.environ.get('DATABASE_URL')
SECRET_KEY = os.environ.get('SECRET_KEY')

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable not set")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable not set")

def get_db_connection():
    """Create a new database connection"""
    try:
        return psycopg2.connect(DATABASE_URL)
    except OperationalError as e:
        app.logger.error(f"Database connection failed: {e}")
        raise

def init_db():
    """Create the pins table if it doesn't exist"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pins (
            id SERIAL PRIMARY KEY,
            current_pin VARCHAR(4) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

# Run table creation once when app starts
init_db()

def load_pin():
    """Get the most recent PIN from the database"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT current_pin FROM pins ORDER BY id DESC LIMIT 1;")
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else None

def save_pin(pin):
    """Save a new PIN (overwrites old one)"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO pins (current_pin) VALUES (%s);", (pin,))
    conn.commit()
    cur.close()
    conn.close()

@app.route('/current', methods=['GET'])
def get_current():
    key = request.args.get('key')
    if key != SECRET_KEY:
        return jsonify({'error': 'Unauthorized'}), 401
    
    current = load_pin()
    if current:
        return current, 200
    return 'No PIN set', 200

@app.route('/generate', methods=['GET'])
def generate():
    key = request.args.get('key')
    if key != SECRET_KEY:
        return jsonify({'error': 'Unauthorized'}), 401
    
    new_pin = f"{random.randint(0, 9999):04d}"
    save_pin(new_pin)
    return new_pin, 200

if __name__ == '__main__':
    # For local development only - Render uses Gunicorn
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)