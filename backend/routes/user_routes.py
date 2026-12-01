from flask import Blueprint, jsonify, session

from backend.database import get_db_connection

user_routes = Blueprint("users", __name__)


# GET CURRENT USER INFORMATION
@user_routes.route("/user", methods=["GET"])
def get_user():

    # Verify authentication
    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success": False,
            "message": "You must be logged in."
        }), 401

    connection = get_db_connection()

    try:
        # Retrieve information using the authenticated user's ID
        user = connection.execute(
            "SELECT id, username FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not user:
            session.clear()

            return jsonify({
                "success": False,
                "message": "User not found."
            }), 404

        return jsonify({
            "success": True,
            "user": {
                "id": user["id"],
                "username": user["username"]
            }
        }), 200

    finally:
        connection.close()