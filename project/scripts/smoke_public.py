#!/usr/bin/env python3
"""Verify the public storefront and authenticated investigator through HTTPS."""
import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen
import uuid


class ProductImage(HTMLParser):
    url = None

    def handle_starttag(self, tag, attrs):
        if tag == "img" and self.url is None:
            src = dict(attrs).get("src", "")
            if "-home_default/" in src:
                self.url = src


def request(url, *, opener=urlopen, question=None, form=None, origin=None, cookie=None):
    headers = {"Origin": origin} if origin else {}
    data = None
    if question is not None:
        data = json.dumps({"question": question}).encode()
        headers["Content-Type"] = "application/json"
    if form is not None:
        data = urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = Request(url, headers=headers, data=data)
    if cookie:
        req.add_unredirected_header("Cookie", cookie)
    try:
        response = opener(req, timeout=35)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.read(), response.geturl()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Public HTTPS URL of the proxy")
    parser.add_argument("password_file", type=Path)
    parser.add_argument("--chat-url", required=True, help="Separate HTTPS origin for the chatbot")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    chat = args.chat_url.rstrip("/")
    if not base.startswith("https://") or not chat.startswith("https://") or base == chat:
        parser.error("Use distinct HTTPS origins for the storefront and chatbot.")
    password = args.password_file.read_text().strip()
    print(f"Public HTTPS smoke test at {datetime.now(timezone.utc).isoformat()}", flush=True)

    marker = f"ragsmoke{uuid.uuid4().hex}"
    status, page, final_url = request(f"{base}/index.php?rag_smoke={marker}")
    assert status == 200 and final_url.startswith(base + "/") and b"product" in page.lower()
    print("PASS: public HTTPS storefront and canonical URL", flush=True)
    image = ProductImage()
    image.feed(page.decode())
    assert image.url, "No product image found in the storefront"
    image_url = urljoin(final_url, image.url)
    assert image_url.startswith(base + "/")
    status, body, _ = request(image_url)
    assert status == 200 and body.startswith(b"\xff\xd8"), image_url
    print("PASS: storefront product image loads over HTTPS", flush=True)

    status, page, final_url = request(chat + "/chat/")
    assert status == 200 and final_url == chat + "/chat/login" and b"Sign in" in page
    assert request(chat + "/chat/assets/login.css")[0] == 200
    for path in ("/chat/health", "/chat/assets/chat.js", "/chat/question"):
        assert request(chat + path)[0] == 401, path
    assert request(base + "/internal/logs")[0] == 404
    assert request(base + "/admin-api")[0] == 404
    print("PASS: anonymous chatbot access and public internal routes blocked", flush=True)

    cookies = CookieJar()
    authenticated = build_opener(HTTPCookieProcessor(cookies)).open
    status, _, _ = request(
        chat + "/chat/login", opener=authenticated, origin=chat,
        form={"username": "operator", "password": "invalid"},
    )
    assert status == 401 and not list(cookies)
    status, page, final_url = request(
        chat + "/chat/login", opener=authenticated, origin=chat,
        form={"username": "operator", "password": password},
    )
    assert status == 200 and final_url == chat + "/chat/" and b"<title>Log Investigator</title>" in page
    assert b"Sign out" in page
    session, = list(cookies)
    assert session.secure and session.path == "/chat/" and session.has_nonstandard_attr("HttpOnly")
    assert request(chat + "/chat/internal/logs", opener=authenticated)[0] == 404
    for asset in ("chat.js", "style.css"):
        assert request(f"{chat}/chat/assets/{asset}", opener=authenticated)[0] == 200
    status, body, _ = request(chat + "/chat/health", opener=authenticated)
    assert status == 200 and json.loads(body) == {"status": "ok"}
    print("PASS: authenticated chatbot page, assets, and API health", flush=True)

    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        status, body, _ = request(
            chat + "/chat/question",
            opener=authenticated,
            question=f"What timestamp is recorded for the PrestaShop request with marker {marker}?",
        )
        if status == 200:
            result = json.loads(body)
            for item in result.get("evidence", []):
                if item["service"] == "prestashop" and marker in item["excerpt"] and item["timestamp"]:
                    assert result["status"] == "answered" and result["answer"]
                    print(f"PASS: authenticated live answer cites new storefront log at {item['timestamp']}", flush=True)
                    status, _, _ = request(chat + "/chat/logout", opener=authenticated, form={}, origin=base)
                    assert status == 403
                    status, _, final_url = request(
                        chat + "/chat/logout", opener=authenticated, form={}, origin=chat,
                    )
                    assert status == 200 and final_url == chat + "/chat/login"
                    assert request(chat + "/chat/health", opener=authenticated)[0] == 401
                    assert request(chat + "/chat/health", cookie=f"{session.name}={session.value}")[0] == 401
                    print("PASS: logout revokes the session and rejects reuse of the old cookie")
                    return
        time.sleep(2)
    raise SystemExit("The authenticated API did not cite the new storefront request.")


if __name__ == "__main__":
    main()
