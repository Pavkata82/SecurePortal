from flask import Blueprint, request, jsonify, session

from backend.database import get_db_connection

comments_routes = Blueprint("comments", __name__)


# GET COMMENTS
@comments_routes.route("/comments", methods=["GET"])
def get_comments():

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "You must be logged in."
        }), 401

    connection = get_db_connection()

    try:
        comments = connection.execute("""
            SELECT comments.id, comments.content, users.username
            FROM comments
            JOIN users ON comments.user_id = users.id
            ORDER BY comments.id DESC
        """).fetchall()

        return jsonify({
            "success": True,
            "comments": [dict(comment) for comment in comments]
        }), 200

    finally:
        connection.close()


# ADD COMMENT
@comments_routes.route("/comments", methods=["POST"])
def add_comment():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "success": False,
            "message": "Authentication required."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid request data."
        }), 400

    content = data.get("content")

    if not isinstance(content, str):
        return jsonify({
            "success": False,
            "message": "Comment must be text."
        }), 400

    content = content.strip()

    if not content:
        return jsonify({
            "success": False,
            "message": "Comment cannot be empty."
        }), 400

    if len(content) > 500:
        return jsonify({
            "success": False,
            "message": "Comment cannot exceed 500 characters."
        }), 400

    connection = get_db_connection()

    try:
        connection.execute(
            "INSERT INTO comments (user_id, content) VALUES (?, ?)",
            (user_id, content)
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Comment successfully posted!"
        }), 201

    finally:
        connection.close()