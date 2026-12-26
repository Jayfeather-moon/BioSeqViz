"""关键操作日志写入：记录用户、动作、目标、详情与来源 IP。"""
from flask import request


def client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.split(",")[0].strip() if forwarded else (request.remote_addr or "")


def write_log(db, action: str, target_type: str = "", target_id="", detail: str = "", user_id=None) -> None:
    db.execute(
        "INSERT INTO operation_logs (user_id, action, target_type, target_id, detail, ip) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, action, target_type, str(target_id), detail[:512], client_ip()),
    )
