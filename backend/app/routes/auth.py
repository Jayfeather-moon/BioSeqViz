"""身份认证接口：注册、登录与当前用户信息。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import create_token, current_user, hash_password, verify_password

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if len(username) < 3 or len(username) > 64:
        return jsonify({"error": "用户名长度需为 3-64 个字符"}), 400
    if len(password) < 6:
        return jsonify({"error": "密码长度不得少于 6 位"}), 400
    salt, hashed = hash_password(password)
    with session_scope() as db:
        exists = db.fetchone("SELECT id FROM sys_user WHERE username = ?", (username,))
        if exists:
            return jsonify({"error": "用户名已存在"}), 409
        db.execute(
            "INSERT INTO sys_user (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
            (username, hashed, salt, "researcher"),
        )
        uid = db.fetchone("SELECT id FROM sys_user WHERE username = ?", (username,))["id"]
        write_log(db, "register", "sys_user", uid, f"用户 {username} 注册", user_id=uid)
    return jsonify({"token": create_token(uid, username), "user": {"id": uid, "username": username}}), 201


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    with session_scope() as db:
        row = db.fetchone("SELECT * FROM sys_user WHERE username = ?", (username,))
        if not row or not verify_password(password, row["salt"], row["password_hash"]):
            return jsonify({"error": "用户名或密码错误"}), 401
        write_log(db, "login", "sys_user", row["id"], f"用户 {username} 登录成功", user_id=row["id"])
    return jsonify({"token": create_token(row["id"], username), "user": {"id": row["id"], "username": username}})


@bp.get("/me")
def me():
    user = current_user()
    if not user:
        return jsonify({"error": "未登录"}), 401
    return jsonify({"user": {"id": user["uid"], "username": user["u"]}})
