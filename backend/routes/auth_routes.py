from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from backend.extensions import limiter

from backend.database import get_db_connection

auth_routes = Blueprint("auth", __name__)


# REGISTER
@auth_routes.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid request data."
        }), 400

    username = data.get("username")
    password = data.get("password")

    # Validate username
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Username and password must be text."
        }), 400

    username = username.strip()

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required."
        }), 400

    if len(username) < 3 or len(username) > 30:
        return jsonify({
            "success": False,
            "message": "Username must contain between 3 and 30 characters."
        }), 400

    if not username.replace("_", "").isalnum():
        return jsonify({
            "success": False,
            "message": "Username can only contain letters, numbers and underscores."
        }), 400

    if len(password) < 12:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 12 characters."
        }), 400

    if len(password) > 128:
        return jsonify({
            "success": False,
            "message": "Password cannot exceed 128 characters."
        }), 400

    # Hash password before storing it
    password_hash = generate_password_hash(
        password,
        method="scrypt"
    )

    connection = get_db_connection()

    try:
        connection.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password_hash)
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Account successfully created!"
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "message": "Username already exists."
        }), 409

    finally:
        connection.close()


# LOGIN
@auth_routes.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid request data."
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Invalid username or password."
        }), 400

    username = username.strip()

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required."
        }), 400

    if len(username) > 30 or len(password) > 128:
        return jsonify({
            "success": False,
            "message": "Invalid username or password."
        }), 400

    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT id, username, password FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if not user or not check_password_hash(user["password"], password):
            return jsonify({
                "success": False,
                "message": "Invalid username or password."
            }), 401

        # Clear any previous session data
        session.clear()

        # Create a new authenticated session
        session.permanent = True
        session["user_id"] = user["id"]

        return jsonify({
            "success": True,
            "message": "Login successful!",
            "user": {
                "id": user["id"],
                "username": user["username"]
            }
        }), 200

    finally:
        connection.close()


# LOGOUT
@auth_routes.route("/logout", methods=["POST"])
def logout():

    session.clear()

    response = jsonify({
        "success": True,
        "message": "Logged out successfully."
    })

    return response, 200