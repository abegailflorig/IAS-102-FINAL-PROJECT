from flask import Flask, request, jsonify, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import re
import time
from collections import defaultdict

app = Flask(__name__)
app.secret_key = "SUPER_SECRET_RANDOM_KEY_123"

# DATABASE (Demo Only)
secure_users = {}
insecure_users = {}

# BRUTE FORCE PROTECTION
failed_attempts = defaultdict(list)
lockouts = {}

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_TIME = 20

# PASSWORD CHECKER

def is_strong_password(password):
    return re.match(
        r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$",
        password
    )

# RATE LIMITING HELPERS

def cleanup_attempts(username):
    now = time.time()

    failed_attempts[username] = [
        t for t in failed_attempts[username]
        if now - t < 60
    ]

def is_locked(username):

    if username not in lockouts:
        return False, 0

    remaining = int(lockouts[username] - time.time())

    if remaining <= 0:
        del lockouts[username]
        return False, 0

    return True, remaining

def record_failed_attempt(username):

    now = time.time()

    failed_attempts[username].append(now)

    cleanup_attempts(username)

    if len(failed_attempts[username]) >= MAX_FAILED_ATTEMPTS:

        lockouts[username] = now + LOCKOUT_TIME

        failed_attempts[username].clear()

# INSECURE REGISTER

@app.route("/api/insecure/register", methods=["POST"])
def insecure_register():

    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "")

    if username in insecure_users:
        return jsonify({
            "ok": False,
            "message": "User already exists"
        }), 409

    #BAD PRACTICE
    insecure_users[username] = {
        "password": password
    }

    return jsonify({
        "ok": True,
        "message": "INSECURE account created. Password stored in plain text."
    })

# INSECURE LOGIN

@app.route("/api/insecure/login", methods=["POST"])
def insecure_login():

    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = insecure_users.get(username)

    if not user:
        return jsonify({
            "ok": False,
            "message": "Invalid credentials"
        }), 401

    # Direct comparison
    if user["password"] == password:

        session["user"] = username
        session["mode"] = "insecure"

        return jsonify({
            "ok": True,
            "message": "Logged in using INSECURE system"
        })

    return jsonify({
        "ok": False,
        "message": "Invalid credentials"
    }), 401

# SECURE REGISTER

@app.route("/api/secure/register", methods=["POST"])
def secure_register():

    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "")

    if username in secure_users:
        return jsonify({
            "ok": False,
            "message": "User already exists"
        }), 409

    # SECURITY CHECK
    if not is_strong_password(password):

        return jsonify({
            "ok": False,
            "message": "Weak password detected"
        }), 400

    #HASH PASSWORD
    hashed_password = generate_password_hash(password)

    secure_users[username] = {
        "password_hash": hashed_password
    }

    return jsonify({
        "ok": True,
        "message": "SECURE account created with hashed password"
    })

# SECURE LOGIN

@app.route("/api/secure/login", methods=["POST"])
def secure_login():

    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "")

    locked, remaining = is_locked(username)

    if locked:
        return jsonify({
            "ok": False,
            "message": f"Account locked. Try again in {remaining} seconds"
        }), 429

    user = secure_users.get(username)

    if not user:

        record_failed_attempt(username)

        return jsonify({
            "ok": False,
            "message": "Invalid credentials"
        }), 401

    if check_password_hash(user["password_hash"], password):

        session["user"] = username
        session["mode"] = "secure"

        failed_attempts[username].clear()

        return jsonify({
            "ok": True,
            "message": "Secure login successful"
        })

    record_failed_attempt(username)

    return jsonify({
        "ok": False,
        "message": "Invalid credentials"
    }), 401


# SESSION

@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "ok": True,
        "message": "Logged out"
    })

@app.route("/api/status")
def status():

    if "user" in session:

        return jsonify({
            "logged_in": True,
            "user": session["user"],
            "mode": session["mode"]
        })

    return jsonify({
        "logged_in": False
    })

# FRONTEND

@app.route("/")
def home():
    return send_from_directory("static", "index.html")

# RUN

if __name__ == "__main__":
    app.run(debug=True)