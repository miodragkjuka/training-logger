from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

import os
import psycopg2

app = Flask(__name__)  # this creates your actual Flask application object.


# This is a decorator — the @ syntax attaches extra behavior to the function defined right below it.
# In plain terms: it tells your app object "whenever an HTTP request comes in for the URL path /
@app.route("/")
def hello():
    return "Hello, World!"


def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    # • Cursor (conn.cursor()) — the object you actually run
    # SQL through; a connection alone can't execute statements.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            date DATE NOT NULL,
            notes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exercise_entries (
            id SERIAL PRIMARY KEY,
            workout_id INTEGER NOT NULL REFERENCES workouts(id),
            exercise_name TEXT NOT NULL,
            sets INTEGER,
            reps INTEGER,
            weight NUMERIC,
            notes TEXT
        )
    """)

    conn.commit()
    cur.close()
    conn.close()

    # method=POST -> Create a new user
    @app.route("/users", methods=["POST"])
    def create_user():
        # Request is Flask's object holding the incoming HTTP call's details;
        # .get_json() reads its body and converts it into a Python dict.
        # So after this line, data is something like {"email": "mio@example.com", "password": "abc123"}.
        data = request.get_json()
        email = data["email"]
        password = data["password"]

        password_hash = generate_password_hash(password)

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (email, password_hash) VALUES (%s, %s)",
            (email, password_hash),
        )

        conn.commit()
        cur.close()
        conn.close()
        # 201 means created
        # jsonify({"message": "User created successfully"}) —
        # takes a Python dict and converts it into a proper JSON HTTP response body
        return jsonify({"message": "User created successfully"}), 201

    # POST /login will take an email + password, look up the user by email,
    # and check the password against the stored hash using check_password_hash() (from werkzeug.security — the sibling
    # function to generate_password_hash() you've already used). If it matches, it confirms identity.

    @app.route("/login", methods=["POST"])
    def login():
        data = request.get_json()
        email = data["email"]
        password = data["password"]

        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT id, password_hash FROM users WHERE email = %s", (email,))
        
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user is None:
            return jsonify({"message": "Invalid email or password"}), 401

        user_id, password_hash = user

        if not check_password_hash(password_hash, password):
            return jsonify({"message": "Invalid email or password"}), 401

        return jsonify({"message": "Login successful", "user_id": user_id}), 200
  