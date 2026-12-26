"""功能注释与版本追溯接口：每次修改生成新版本，保留历史与修改人。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import current_user, login_required

bp = Blueprint("annotations", __name__, url_prefix="/api/sequences")


@bp.get("/<int:sid>/annotations")
def list_annotations(sid: int):
    with session_scope() as db:
        if not db.fetchone("SELECT 1 FROM sequence WHERE id = ?", (sid,)):
            return jsonify({"error": "序列不存在"}), 404
        rows = db.fetchall("SELECT * FROM annotation WHERE sequence_id = ? ORDER BY version DESC", (sid,))
    return jsonify({"items": rows, "total": len(rows)})


@bp.post("/<int:sid>/annotations")
@login_required
def add_annotation(sid: int):
    data = request.get_json(silent=True) or {}
    user = current_user()
    with session_scope() as db:
        if not db.fetchone("SELECT 1 FROM sequence WHERE id = ?", (sid,)):
            return jsonify({"error": "序列不存在"}), 404
        row = db.fetchone("SELECT COALESCE(MAX(version), 0) AS v FROM annotation WHERE sequence_id = ?", (sid,))
        version = row["v"] + 1
        db.execute(
            """INSERT INTO annotation
               (sequence_id, version, go_term, description, pathway, reference_pubmed, created_by)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (sid, version, data.get("go_term", ""), data.get("description", ""),
             data.get("pathway", ""), data.get("reference_pubmed", ""), user["uid"]),
        )
        write_log(db, "add_annotation", "annotation", sid, f"新增注释版本 v{version}", user_id=user["uid"])
    return jsonify({"id": sid, "version": version}), 201
