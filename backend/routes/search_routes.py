from flask import Blueprint, request, jsonify
from backend.database import get_db_connection

search_routes = Blueprint("search", __name__)

@search_routes.route("/search", methods=["GET"])
def search_users():

    username = request.args.get("username", "")

    if not isinstance(username, str):
        return jsonify({
            "success": False,
            "message": "Invalid search input."
        }), 400

    username = username.strip()

    if not username:
        return jsonify({
            "success": False,
            "message": "Please enter a username to search."
        }), 400

    if len(username) > 30:
        return jsonify({
            "success": False,
            "message": "Search input cannot exceed 30 characters."
        }), 400

    connection = get_db_connection()

    try:
        query = """
            SELECT id, username
            FROM users
            WHERE username LIKE ?
        """

        search_pattern = f"%{username}%"

        users = connection.execute(
            query,
            (search_pattern,)
        ).fetchall()

        return jsonify({
            "success": True,
            "users": [dict(user) for user in users]
        }), 200

    finally:
        connection.close()