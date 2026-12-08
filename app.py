"""User Profile Card Generator - Flask backend.

POST /profile validates the submitted data and returns it as JSON.
The browser builds the profile card from that response.
"""
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request

# ---- Validation rules (one place to change them) ----
NAME_MAX = 50
BIO_MAX = 200
URL_MAX = 500
THEMES = ("classic", "ocean", "sunset", "forest")
DEFAULT_THEME = "classic"


class ValidationError(Exception):
    """Raised when submitted profile data is invalid."""

    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


def validate_image_url(url):
    """Image URL must be a real https:// URL (no spaces, no embedded login)."""
    if not url.startswith("https://"):
        raise ValidationError("Image URL must start with https://", "image_url")
    if len(url) > URL_MAX or any(c.isspace() for c in url):
        raise ValidationError("Image URL is not valid.", "image_url")
    try:
        parts = urlparse(url)
        valid = bool(parts.hostname) and parts.username is None and parts.password is None
    except ValueError:
        valid = False
    if not valid:
        raise ValidationError("Image URL is not valid.", "image_url")


def validate_profile(data):
    """Return cleaned profile data or raise ValidationError."""
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    cleaned = {}
    for field, label in (("name", "Name"), ("bio", "Bio"), ("image_url", "Image URL")):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(f"{label} is required.", field)
        cleaned[field] = value.strip()

    if len(cleaned["name"]) > NAME_MAX:
        raise ValidationError(f"Name must be at most {NAME_MAX} characters.", "name")
    if len(cleaned["bio"]) > BIO_MAX:
        raise ValidationError(f"Bio must be at most {BIO_MAX} characters.", "bio")
    validate_image_url(cleaned["image_url"])

    # Optional card theme: only whitelisted values are accepted
    theme = data.get("theme", DEFAULT_THEME)
    if theme not in THEMES:
        raise ValidationError("Theme is not valid.", "theme")
    cleaned["theme"] = theme

    return cleaned


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        MAX_CONTENT_LENGTH=16 * 1024,  # reject huge requests
        RATE_LIMIT=30,                 # max POST /profile requests ...
        RATE_WINDOW=60,                # ... per this many seconds, per client
    )
    if test_config:
        app.config.update(test_config)

    hits = defaultdict(deque)

    @app.before_request
    def rate_limit():
        if request.endpoint != "create_profile":
            return None
        now = time.monotonic()
        recent = hits[request.remote_addr]
        while recent and now - recent[0] > app.config["RATE_WINDOW"]:
            recent.popleft()
        if len(recent) >= app.config["RATE_LIMIT"]:
            return jsonify({"error": "Too many requests. Please slow down."}), 429
        recent.append(now)
        return None

    @app.route("/")
    def home():
        return render_template(
            "home.html", name_max=NAME_MAX, bio_max=BIO_MAX, themes=THEMES
        )

    @app.route("/profile", methods=["POST"])
    def create_profile():
        data = request.get_json(silent=True)
        return jsonify(validate_profile(data)), 200

    @app.errorhandler(ValidationError)
    def handle_validation_error(err):
        body = {"error": err.message}
        if err.field:
            body["field"] = err.field
        return jsonify(body), 400

    @app.errorhandler(413)
    def handle_too_large(_err):
        return jsonify({"error": "Request is too large."}), 413

    @app.after_request
    def add_security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
