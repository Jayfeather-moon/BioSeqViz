"""应用关键操作日志查询接口（管理员可查全部，普通用户查本人）。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..security import current_user, login_required

bp = Blueprint("logs", __name__, url_prefix="/api")


@bp.get("/logs")
@login_required
def list_logs():
    user = current_user()
    args = request.args
    where, params = [], []
    if user.get("role") != "admin":
        where.append("user_id = ?")
        params.append(user["uid"])
    if args.get("action"):
        where.append("action = ?")
        params.append(args.get("action"))
    clause = "WHERE " + " AND ".join(where) if where else ""
    limit = min(200, max(1, int(args.get("limit", 50))))
    with session_scope() as db:
        rows = db.fetchall(
            f"SELECT * FROM operation_logs {clause} ORDER BY id DESC LIMIT ?", params + [limit]
        )
    return jsonify({"items": rows, "total": len(rows)})
