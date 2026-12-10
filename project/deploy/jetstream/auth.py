"""Session authentication for Caddy on the private loopback interface."""
from hashlib import sha256
from html import escape
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import secrets
import sqlite3
from threading import BoundedSemaphore
import time
from urllib.parse import parse_qs

import bcrypt

HOST = os.environ["RAG_PUBLIC_HOST"]
ORIGIN = f"https://{HOST}:8443"
PASSWORD_HASH = os.environ["RAG_CHAT_HASH"].encode()
STATE = Path(os.environ["STATE_DIRECTORY"]) / "sessions.sqlite3"
TEMPLATE = Path(__file__).with_name("login.html").read_text()
COOKIE = "__Secure-rag_session"
SESSION_AGE = 8 * 60 * 60
LOGIN_WINDOW = 5 * 60
VERIFY_SLOTS = BoundedSemaphore(2)


def initialize():
    with sqlite3.connect(STATE) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (digest TEXT PRIMARY KEY, expires INTEGER);
            CREATE TABLE IF NOT EXISTS attempts (source TEXT, ts INTEGER);
        """)


class Auth(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, *, body="", location=None, cookie=None):
        payload = body.encode()
        self.send_response(status)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        if body:
            self.send_header("Content-Type", "text/html; charset=utf-8")
        if location:
            self.send_header("Location", location)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        if payload:
            self.wfile.write(payload)

    def login_page(self, status=HTTPStatus.OK, message=""):
        feedback = f'<p class="error" role="alert">{escape(message)}</p>' if message else ""
        body = TEMPLATE.replace("<!-- status -->", feedback).replace("<!-- storefront -->", escape(HOST))
        self.reply(status, body=body)

    def token_digest(self):
        cookies = SimpleCookie()
        cookies.load(self.headers.get("Cookie", ""))
        if COOKIE in cookies and re.fullmatch(r"[\w-]{43}", cookies[COOKIE].value, re.ASCII):
            return sha256(cookies[COOKIE].value.encode()).hexdigest()
        return ""

    def authenticated(self):
        digest = self.token_digest()
        if not digest:
            return False
        with sqlite3.connect(STATE) as db:
            return db.execute(
                "SELECT 1 FROM sessions WHERE digest = ? AND expires > ?",
                (digest, int(time.time())),
            ).fetchone() is not None

    def do_GET(self):
        if self.path == "/login":
            if self.authenticated():
                self.reply(HTTPStatus.SEE_OTHER, location="/chat/")
            else:
                self.login_page()
        elif self.path == "/verify":
            if self.authenticated():
                self.reply(HTTPStatus.NO_CONTENT)
            elif self.headers.get("X-Forwarded-Uri", "").partition("?")[0] in ("/", "/chat/"):
                self.reply(HTTPStatus.SEE_OTHER, location="/chat/login")
            else:
                self.reply(HTTPStatus.UNAUTHORIZED)
        else:
            self.reply(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        if self.headers.get("Origin") != ORIGIN:
            self.reply(HTTPStatus.FORBIDDEN)
        elif self.path == "/login":
            self.sign_in()
        elif self.path == "/logout":
            with sqlite3.connect(STATE) as db:
                db.execute("DELETE FROM sessions WHERE digest = ?", (self.token_digest(),))
            self.reply(HTTPStatus.SEE_OTHER, location="/chat/login", cookie=self.cookie("", 0))
        else:
            self.reply(HTTPStatus.NOT_FOUND)

    @staticmethod
    def cookie(value, max_age):
        return f"{COOKIE}={value}; Path=/chat/; Max-Age={max_age}; Secure; HttpOnly; SameSite=Strict"

    def sign_in(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096 or self.headers.get_content_type() != "application/x-www-form-urlencoded":
                raise ValueError
            form = parse_qs(self.rfile.read(size).decode(), max_num_fields=4)
        except (UnicodeDecodeError, ValueError):
            self.reply(HTTPStatus.BAD_REQUEST)
            return

        now = int(time.time())
        # Caddy sets this header to the public connection's address.
        source = self.headers.get("X-Forwarded-For", "")
        with sqlite3.connect(STATE) as db:
            db.execute("DELETE FROM attempts WHERE ts <= ?", (now - LOGIN_WINDOW,))
            count, = db.execute("SELECT count(*) FROM attempts WHERE source = ?", (source,)).fetchone()
            if count < 8:
                db.execute("INSERT INTO attempts VALUES (?, ?)", (source, now))
        if count >= 8 or not VERIFY_SLOTS.acquire(blocking=False):
            self.login_page(HTTPStatus.TOO_MANY_REQUESTS, "Too many sign-in attempts. Try again shortly.")
            return

        try:
            password = form.get("password", [""])[0].encode()
            valid = 0 < len(password) <= 72 and bcrypt.checkpw(password, PASSWORD_HASH)
        finally:
            VERIFY_SLOTS.release()
        if not valid or form.get("username") != ["operator"]:
            self.login_page(HTTPStatus.UNAUTHORIZED, "The username or password is incorrect.")
            return

        token = secrets.token_urlsafe(32)
        digest = sha256(token.encode()).hexdigest()
        with sqlite3.connect(STATE) as db:
            db.execute("DELETE FROM sessions WHERE expires <= ? OR digest = ?", (now, self.token_digest()))
            db.execute("DELETE FROM attempts WHERE source = ?", (source,))
            db.execute("INSERT INTO sessions VALUES (?, ?)", (digest, now + SESSION_AGE))
        self.reply(HTTPStatus.SEE_OTHER, location="/chat/", cookie=self.cookie(token, SESSION_AGE))


if __name__ == "__main__":
    initialize()
    ThreadingHTTPServer(("127.0.0.1", 9480), Auth).serve_forever()
