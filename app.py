from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

import os
import psycopg2

app = Flask(__name__)  # this creates your actual Flask application object.
CORS(app)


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


# Why bother returning the new id in the response at all? Because whoever called this
# endpoint (a frontend) will likely want to immediately do something with that specific workout next —
# like navigate to GET /workouts/14 or
# let the user add exercise entries to it — and they have no way to know what id Postgres assigned unless you hand it back.


# request.args is Flask's way of reading what comes after that ?. request.args.get("user_id") specifically reads the
# value tied to the name user_id in that query string — giving you "1" (as a string, worth noting — not an integer).
@app.route("/workouts", methods=["GET"])
def get_workouts():
    user_id = request.args.get("user_id")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, user_id, date, notes FROM workouts WHERE user_id = %s",
        (user_id,),
    )
    rows = cur.fetchall()

    cur.close()
    conn.close()

    workouts = []
    for row in rows:
        workouts.append(
            {
                "id": row[0],
                "user_id": row[1],
                "date": row[2].isoformat(),
                "notes": row[3],
            }
        )

    return jsonify(workouts), 200


@app.route("/workouts", methods=["POST"])
def create_workout():
    data = request.get_json()
    user_id = data["user_id"]
    date = data["date"]
    # get("notes") returns none if notes are empty
    notes = data.get("notes")

    conn = get_db_connection()
    cur = conn.cursor()

    # RETURNING id tells Postgres: "after you insert this row, hand me back the value of its id column."
    # Here's why it's needed. Normally, INSERT just inserts — it doesn't give you anything back.
    # But id in your workouts table is SERIAL, meaning Postgres auto-generates it (1, 2, 3, ...) at the moment of insertion
    cur.execute(
        "INSERT INTO workouts (user_id, date, notes) VALUES (%s, %s, %s) RETURNING id",
        (user_id, date, notes),
    )
    workout_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()

    return (
        jsonify({"message": "Workout created successfully", "workout_id": workout_id}),
        201,
    )


@app.route("/workouts/<id>", methods=["GET"])
def get_workout(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, user_id, date, notes FROM workouts WHERE id = %s",
        (id,),
    )
    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        return jsonify({"message": "Workout not found"}), 404

    workout = {
        "id": row[0],
        "user_id": row[1],
        "date": row[2].isoformat(),
        "notes": row[3],
    }

    return jsonify(workout), 200


@app.route("/workouts/<id>", methods=["PUT"])
def update_workout(id):
    data = request.get_json()
    date = data["date"]
    notes = data.get("notes")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE workouts SET date = %s, notes = %s WHERE id = %s",
        (date, notes, id),
    )
    updated = cur.rowcount

    conn.commit()
    cur.close()
    conn.close()

    if updated == 0:
        return jsonify({"message": "Workout not found!"}), 404

    return jsonify({"message": "Workout updated successfully"}), 200


@app.route("/workouts/<id>", methods=["DELETE"])
def delete_workout(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM exercise_entries WHERE workout_id = %s", (id,))
    cur.execute("DELETE FROM workouts WHERE id = %s", (id,))
    deleted = cur.rowcount

    conn.commit()
    cur.close()
    conn.close()

    if deleted == 0:
        return jsonify({"message": "Workout not found!"}), 404

    return jsonify({"message": "Workout deleted successfully"}), 200


@app.route("/workouts/<id>/entries", methods=["GET"])
def get_entries(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, workout_id, exercise_name, sets, reps, weight, notes FROM exercise_entries WHERE workout_id = %s",
        (id,),
    )
    rows = cur.fetchall()

    cur.close()
    conn.close()

    entries = []
    for row in rows:
        entries.append(
            {
                "id": row[0],
                "workout_id": row[1],
                "exercise_name": row[2],
                "sets": row[3],
                "reps": row[4],
                "weight": float(row[5]) if row[5] is not None else None,
                "notes": row[6],
            }
        )

    return jsonify(entries), 200


@app.route("/workouts/<id>/entries", methods=["POST"])
def create_entry(id):
    data = request.get_json()
    exercise_name = data["exercise_name"]
    sets = data.get("sets")
    reps = data.get("reps")
    weight = data.get("weight")
    notes = data.get("notes")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO exercise_entries (workout_id, exercise_name, sets, reps, weight, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (id, exercise_name, sets, reps, weight, notes),
    )
    entry_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Entry created successfully", "entry_id": entry_id}), 201


@app.route("/entries/<id>", methods=["PUT"])
def update_entry(id):
    data = request.get_json()
    exercise_name = data["exercise_name"]
    sets = data.get("sets")
    reps = data.get("reps")
    weight = data.get("weight")
    notes = data.get("notes")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE exercise_entries
        SET exercise_name = %s, sets = %s, reps = %s, weight = %s, notes = %s
        WHERE id = %s
        """,
        (exercise_name, sets, reps, weight, notes, id),
    )

    updated = cur.rowcount

    conn.commit()
    cur.close()
    conn.close()

    if updated == 0:
        return jsonify({"message": "Entry not found"}), 404

    return jsonify({"message": "Entry updated successfully"}), 200


@app.route("/entries/<id>", methods=["DELETE"])
def delete_entry(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM exercise_entries WHERE id = %s", (id,))
    deleted = cur.rowcount

    conn.commit()
    cur.close()
    conn.close()

    if deleted == 0:
        return jsonify({"message": "Entry not found"}), 404

    return jsonify({"message": "Entry deleted successfully"}), 200
