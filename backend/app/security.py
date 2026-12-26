"""安全工具：PBKDF2 加盐哈希、HMAC 签名令牌与登录校验。"""
import base64
import hashlib
import hmac
import json
import os
import time
from functools import wraps

from flask import g, jsonify, request

from . import config

PBKDF2_ITERATIONS = 200_000
TOKEN_TTL = 7 * 24 * 3600


def hash_password(password: str):
    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ITERATIONS)
    return salt, digest.hex()


def verify_password(password: str, salt: str, expected_hash: str) -> bool:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ITERATIONS)
    return hmac.compare_digest(digest.hex(), expected_hash)


def create_token(user_id: int, username: str, ttl: int = TOKEN_TTL) -> str:
    payload = {"uid": user_id, "u": username, "exp": int(time.time()) + ttl}
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii").rstrip("=")
    sig = hmac.new(config.SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def parse_token(token: str):
    try:
        body, sig = token.split(".", 1)
        expected = hmac.new(config.SECRET_KEY.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        padded = body + "=" * (-len(body) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
        if payload.get("exp", 0) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def current_user():
    if hasattr(g, "current_user"):
        return g.current_user
    auth = request.headers.get("Authorization", "")
    payload = parse_token(auth[7:].strip()) if auth.startswith("Bearer ") else None
    g.current_user = payload
    return payload


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return jsonify({"error": "需要登录后才能执行此操作"}), 401
        return fn(*args, **kwargs)
    return wrapper
