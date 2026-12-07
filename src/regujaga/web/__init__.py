"""Application factory untuk aplikasi lokal ReguJaga."""
from pathlib import Path
import hmac
import secrets

from flask import Flask, abort, redirect, render_template, request, session
from werkzeug.exceptions import HTTPException, SecurityError


def format_clock(minutes):
    """Tampilkan menit sejak tengah malam dalam format HH:MM."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def create_app(config_dict=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=str(Path.cwd() / "instance" / "regujaga.sqlite3"),
        SECRET_KEY=secrets.token_hex(32),
        MAX_CONTENT_LENGTH=12 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        TRUSTED_HOSTS=["localhost", "127.0.0.1", "[::1]"],
        CSRF_ENABLED=True,
    )
    if config_dict:
        app.config.update(config_dict)

    from . import board, dashboard, history, media, operations, planning, roster, store
    with app.app_context():
        Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
        store.init_db()
    for module in (roster, board, operations, history, dashboard, planning):
        app.register_blueprint(module.bp)

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["avatar_of"] = media.avatar_info
    app.jinja_env.filters["clock"] = format_clock

    @app.before_request
    def check_token():
        if request.method not in {"GET", "HEAD", "OPTIONS"} and app.config["CSRF_ENABLED"]:
            expected = session.get("csrf_token", "")
            received = request.form.get("csrf_token", "")
            if not expected or not hmac.compare_digest(expected.encode(), received.encode()):
                abort(400, description="Sesi formulir berakhir. Buka kembali halaman dan kirim ulang.")

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store" if request.endpoint != "static" else "no-cache"
        return response

    @app.get("/")
    def index():
        events = store.list_events()
        active = next((e for e in events if e["status"] != "Archived"), None)
        return redirect(f"/e/{active['id']}/" if active else "/events")

    @app.errorhandler(ValueError)
    def invalid(exc):
        return render_template("error.html", title="Perubahan belum tersimpan", detail=str(exc)), 400

    @app.errorhandler(LookupError)
    def missing(exc):
        return render_template("error.html", title="Data tidak ditemukan", detail=str(exc)), 404

    @app.errorhandler(HTTPException)
    def http_error(exc):
        if isinstance(exc, SecurityError):
            return exc.get_response()
        return render_template("error.html", title=f"Permintaan gagal ({exc.code})",
                               detail=exc.description), exc.code

    return app
