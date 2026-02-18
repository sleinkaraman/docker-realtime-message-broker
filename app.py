import eventlet
eventlet.monkey_patch()

import os
import time
import logging
from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit
import redis
import psycopg2
from psycopg2.extras import RealDictCursor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'devops_secret_key'

# Configuration 
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = "chatdb"
DB_USER = "postgres"
DB_PASS = "password"


socketio = SocketIO(
    app,
    message_queue=f"redis://{REDIS_HOST}:6379/0",
    cors_allowed_origins="*",
    async_mode="eventlet"
)

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )


# Database 
def init_db():
    conn = None
    for i in range(10):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASS
            )
            conn.autocommit = True
            break
        except Exception:
            logger.warning(f"Waiting for DB... ({i+1}/10)")
            time.sleep(2)

    if conn is None:
        logger.error("Could not connect to DB server.")
        return

    cur = conn.cursor()
    cur.execute(
        f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_NAME}'"
    )
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {DB_NAME}")

    conn.close()

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id SERIAL PRIMARY KEY,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.commit()
    conn.close()

    logger.info("Database and table initialized successfully.")


@socketio.on('connect')
def handle_connect():
    logger.info("A user connected to the chat.")

@socketio.on('send_message')
def handle_message(data):
    conn = get_db_connection()
    if conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO chat_messages (username, message) VALUES (%s, %s)", 
                    (data['username'], data['message']))
        conn.commit()
        conn.close()
    
    emit('receive_message', data, broadcast=True)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# HTML Template 
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Chat</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <style>
        body { font-family: sans-serif; max-width: 500px; margin: 50px auto; background: #eceff1; }
        #chat { height: 300px; border: 1px solid #ccc; background: white; overflow-y: scroll; padding: 10px; border-radius: 8px; }
        input { width: 80%; padding: 10px; margin-top: 10px; }
        button { padding: 10px; }
        .msg { margin-bottom: 10px; padding: 5px; border-bottom: 1px solid #eee; }
        .user { font-weight: bold; color: #3498db; }
    </style>
</head>
<body>
    <h2>🚀 Real-Time Broker Chat</h2>
    <div id="chat"></div>
    <input id="username" type="text" placeholder="Username">
    <input id="message" type="text" placeholder="Type a message...">
    <button onclick="sendMessage()">Send</button>

    <script>
        var socket = io();
        var chat = document.getElementById('chat');

        socket.on('receive_message', function(data) {
            chat.innerHTML += '<div class="msg"><span class="user">' + data.username + ':</span> ' + data.message + '</div>';
            chat.scrollTop = chat.scrollHeight;
        });

        function sendMessage() {
            var user = document.getElementById('username').value;
            var msg = document.getElementById('message').value;
            if(user && msg) {
                socket.emit('send_message', {username: user, message: msg});
                document.getElementById('message').value = '';
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    init_db()
    socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)