import os
from datetime import timedelta
from flask import Flask, render_template, send_from_directory, session, redirect, url_for, jsonify
from flask_wtf.csrf import CSRFProtect, generate_csrf
from pathlib import Path
from dotenv import load_dotenv
from backend.extensions import limiter


from backend.database import initialize_database
from backend.routes.auth_routes import auth_routes
from backend.routes.user_routes import user_routes
from backend.routes.comments_routes import comments_routes
from backend.routes.search_routes import search_routes

load_dotenv()

FRONTEND_FOLDER = Path(__file__).resolve().parent / "frontend"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_FOLDER / "templates")
)

csrf = CSRFProtect(app)
limiter.init_app(app)

# Secure session configuration
app.secret_key = os.environ.get("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY environment variable is not configured.")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    # Temporary before HTTPS
    SESSION_COOKIE_SECURE=False,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_NAME="secureportal_session",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    SESSION_REFRESH_EACH_REQUEST=True
)

# Register API routes
app.register_blueprint(auth_routes, url_prefix="/api")
app.register_blueprint(user_routes, url_prefix="/api")
app.register_blueprint(comments_routes, url_prefix="/api")
app.register_blueprint(search_routes, url_prefix="/api")

@app.route("/api/csrf-token", methods=["GET"])
def get_csrf_token():
    return jsonify({
        "csrf_token": generate_csrf()
    })

@app.errorhandler(429)
def rate_limit_error(error):
    return jsonify({
        "success": False,
        "message": "Too many login attempts. Please try again later."
    }), 429


@app.route("/favicon.ico")
def favicon():
    return send_from_directory(
        FRONTEND_FOLDER / "images",
        "favicon.ico"
    )


# Frontend routes
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("dashboard_page"))

    return render_template("pages/register.html")


@app.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("dashboard_page"))

    return render_template("pages/login.html")


@app.route("/dashboard")
def dashboard_page():
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    return render_template("pages/dashboard.html")


@app.route("/comments")
def comments_page():
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    return render_template("pages/comments.html")


@app.route("/add_comment")
def add_comment_page():
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    return render_template("pages/add_comment.html")


@app.route("/search")
def search_page():
    return render_template("pages/search.html")


# Static frontend files
@app.route("/css/<path:filename>")
def css_files(filename):
    return send_from_directory(FRONTEND_FOLDER / "css", filename)


@app.route("/js/<path:filename>")
def js_files(filename):
    return send_from_directory(FRONTEND_FOLDER / "js", filename)


if __name__ == "__main__":
    initialize_database()
    app.run(host="127.0.0.1", port=5050, debug=True)