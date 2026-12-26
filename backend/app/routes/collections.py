"""标签与个人收藏夹接口：支持序列打标、收藏、笔记与我的收藏查询。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import current_user, login_required

bp = Blueprint("collections", __name__, url_prefix="/api")


@bp.get("/tags")
def list_tags():
    with session_scope() as db:
        rows = db.fetchall("SELECT * FROM tag ORDER BY id")
    return jsonify({"items": rows})


@bp.post("/tags")
@login_required
def create_tag():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    color = str(data.get("color", "#409EFF"))
    if not name:
        return jsonify({"error": "标签名不能为空"}), 400
    user = current_user()
    with session_scope() as db:
        if db.fetchone("SELECT 1 FROM tag WHERE name = ?", (name,)):
            return jsonify({"error": "标签已存在"}), 409
        db.execute("INSERT INTO tag (name, color) VALUES (?, ?)", (name, color))
        tid = db.fetchone("SELECT id FROM tag WHERE name = ?", (name,))["id"]
        write_log(db, "create_tag", "tag", tid, f"新建标签 {name}", user_id=user["uid"])
    return jsonify({"id": tid, "name": name, "color": color}), 201


@bp.post("/sequences/<int:sid>/tags")
@login_required
def attach_tag(sid: int):
    data = request.get_json(silent=True) or {}
    tag_id = data.get("tag_id")
    tag_name = str(data.get("name", "")).strip()
    user = current_user()
    with session_scope() as db:
        if not db.fetchone("SELECT 1 FROM sequence WHERE id = ?", (sid,)):
            return jsonify({"error": "序列不存在"}), 404
        if tag_id is None and tag_name:
            row = db.fetchone("SELECT id FROM tag WHERE name = ?", (tag_name,))
            tag_id = row["id"] if row else None
            if tag_id is None:
                db.execute("INSERT INTO tag (name, color) VALUES (?, ?)", (tag_name, "#409EFF"))
                tag_id = db.fetchone("SELECT id FROM tag WHERE name = ?", (tag_name,))["id"]
        if tag_id is None:
            return jsonify({"error": "请提供 tag_id 或标签名"}), 400
        if not db.fetchone("SELECT 1 FROM sequence_tag WHERE sequence_id = ? AND tag_id = ?", (sid, tag_id)):
            db.execute("INSERT INTO sequence_tag (sequence_id, tag_id) VALUES (?, ?)", (sid, tag_id))
        write_log(db, "attach_tag", "sequence", sid, f"序列 #{sid} 关联标签 #{tag_id}", user_id=user["uid"])
    return jsonify({"sequence_id": sid, "tag_id": tag_id}), 201


@bp.delete("/sequences/<int:sid>/tags/<int:tag_id>")
@login_required
def detach_tag(sid: int, tag_id: int):
    with session_scope() as db:
        db.execute("DELETE FROM sequence_tag WHERE sequence_id = ? AND tag_id = ?", (sid, tag_id))
    return jsonify({"message": "已移除标签"})


@bp.post("/collections")
@login_required
def add_collection():
    data = request.get_json(silent=True) or {}
    sid = data.get("sequence_id")
    note = str(data.get("note", ""))
    user = current_user()
    with session_scope() as db:
        if not db.fetchone("SELECT 1 FROM sequence WHERE id = ?", (sid,)):
            return jsonify({"error": "序列不存在"}), 404
        exists = db.fetchone("SELECT 1 FROM collection WHERE user_id = ? AND sequence_id = ?", (user["uid"], sid))
        if exists:
            db.execute("UPDATE collection SET note = ? WHERE user_id = ? AND sequence_id = ?", (note, user["uid"], sid))
        else:
            db.execute(
                "INSERT INTO collection (user_id, sequence_id, note) VALUES (?, ?, ?)",
                (user["uid"], sid, note),
            )
        write_log(db, "favorite", "collection", sid, f"收藏序列 #{sid}", user_id=user["uid"])
    return jsonify({"user_id": user["uid"], "sequence_id": sid, "note": note}), 201


@bp.delete("/collections/<int:sid>")
@login_required
def remove_collection(sid: int):
    user = current_user()
    with session_scope() as db:
        db.execute("DELETE FROM collection WHERE user_id = ? AND sequence_id = ?", (user["uid"], sid))
        write_log(db, "unfavorite", "collection", sid, f"取消收藏序列 #{sid}", user_id=user["uid"])
    return jsonify({"message": "已取消收藏"})


@bp.get("/me/collections")
@login_required
def my_collections():
    user = current_user()
    with session_scope() as db:
        rows = db.fetchall(
            """SELECT s.id, s.accession, s.gene_name, s.organism, s.seq_type, s.length, s.gc_content, c.note, c.created_at
               FROM collection c JOIN sequence s ON s.id = c.sequence_id
               WHERE c.user_id = ? ORDER BY c.created_at DESC""",
            (user["uid"],),
        )
    return jsonify({"items": rows, "total": len(rows)})
