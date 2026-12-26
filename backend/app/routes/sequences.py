"""序列资产库接口：多维检索、CRUD 与碱基组成统计。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import current_user, login_required
from ..services.fasta import validate_sequence
from ..services.stats import compute_composition

bp = Blueprint("sequences", __name__, url_prefix="/api/sequences")

SELECT_FIELDS = """
    s.id, s.accession, s.gene_name, s.organism, s.seq_type, s.length,
    s.a_count, s.t_count, s.c_count, s.g_count, s.n_count, s.gc_content,
    s.created_at, s.updated_at
"""


def _decorate(db, rows, user_id=None):
    items = []
    for row in rows:
        sid = row["id"]
        tags = db.fetchall(
            "SELECT t.id, t.name, t.color FROM tag t JOIN sequence_tag st ON t.id = st.tag_id WHERE st.sequence_id = ?",
            (sid,),
        )
        ver = db.fetchone("SELECT MAX(version) AS v FROM annotation WHERE sequence_id = ?", (sid,))
        fav = 0
        if user_id:
            fav = 1 if db.fetchone("SELECT 1 FROM collection WHERE user_id = ? AND sequence_id = ?", (user_id, sid)) else 0
        item = dict(row)
        item["tags"] = tags
        item["annotation_version"] = ver["v"] if ver and ver["v"] else 0
        item["favorite"] = fav
        items.append(item)
    return items


@bp.get("")
def list_sequences():
    args = request.args
    user = current_user()
    user_id = user["uid"] if user else None
    where, params = [], []

    q = (args.get("q") or args.get("keyword") or "").strip()
    if q:
        where.append("(s.gene_name LIKE ? OR s.accession LIKE ? OR s.organism LIKE ? OR s.sequence LIKE ?)")
        params.extend([f"%{q}%"] * 4)
    for col in ("seq_type", "organism"):
        if args.get(col):
            where.append(f"s.{col} = ?")
            params.append(args.get(col))
    if args.get("min_gc"):
        where.append("s.gc_content >= ?")
        params.append(float(args.get("min_gc")))
    if args.get("max_gc"):
        where.append("s.gc_content <= ?")
        params.append(float(args.get("max_gc")))
    if args.get("min_len"):
        where.append("s.length >= ?")
        params.append(int(args.get("min_len")))
    if args.get("max_len"):
        where.append("s.length <= ?")
        params.append(int(args.get("max_len")))
    if args.get("motif"):
        where.append("UPPER(s.sequence) LIKE ?")
        params.append(f"%{args.get('motif').upper()}%")
    if args.get("tag"):
        where.append("EXISTS (SELECT 1 FROM sequence_tag st JOIN tag t ON t.id = st.tag_id WHERE st.sequence_id = s.id AND t.name = ?)")
        params.append(args.get("tag"))
    if args.get("favorite") == "1":
        if not user_id:
            return jsonify({"error": "筛选收藏需先登录"}), 401
        where.append("EXISTS (SELECT 1 FROM collection c WHERE c.sequence_id = s.id AND c.user_id = ?)")
        params.append(user_id)
    if args.get("ids"):
        raw_ids = [int(x) for x in args.get("ids").split(",") if x.strip().isdigit()]
        if raw_ids:
            where.append("s.id IN (" + ",".join("?" for _ in raw_ids) + ")")
            params.extend(raw_ids)

    clause = "WHERE " + " AND ".join(where) if where else ""
    page = max(1, int(args.get("page", 1)))
    size = min(100, max(1, int(args.get("size", 20))))
    with session_scope() as db:
        total = db.fetchone(f"SELECT COUNT(*) AS c FROM sequence s {clause}", params)["c"]
        rows = db.fetchall(
            f"SELECT {SELECT_FIELDS} FROM sequence s {clause} ORDER BY s.id DESC LIMIT ? OFFSET ?",
            params + [size, (page - 1) * size],
        )
        items = _decorate(db, rows, user_id)
    return jsonify({"total": total, "page": page, "size": size, "items": items})


@bp.get("/<int:sid>")
def get_sequence(sid: int):
    user = current_user()
    user_id = user["uid"] if user else None
    with session_scope() as db:
        row = db.fetchone(f"SELECT {SELECT_FIELDS}, s.sequence FROM sequence s WHERE s.id = ?", (sid,))
        if not row:
            return jsonify({"error": "序列不存在"}), 404
        item = _decorate(db, [row], user_id)[0]
        item["annotations"] = db.fetchall(
            "SELECT * FROM annotation WHERE sequence_id = ? ORDER BY version DESC", (sid,)
        )
        item["composition"] = compute_composition(row["sequence"], row["seq_type"])
    return jsonify(item)


@bp.post("")
@login_required
def create_sequence():
    data = request.get_json(silent=True) or {}
    accession = str(data.get("accession", "")).strip()
    gene_name = str(data.get("gene_name", "")).strip()
    if not accession or not gene_name:
        return jsonify({"error": "accession 与 gene_name 为必填项"}), 400
    seq_type, sequence = validate_sequence(str(data.get("sequence", "")))
    stats = compute_composition(sequence, seq_type)
    user = current_user()
    with session_scope() as db:
        if db.fetchone("SELECT 1 FROM sequence WHERE accession = ?", (accession,)):
            return jsonify({"error": "该 accession 已存在"}), 409
        db.execute(
            """INSERT INTO sequence
               (accession, gene_name, organism, seq_type, sequence, length,
                a_count, t_count, c_count, g_count, n_count, gc_content, owner_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (accession, gene_name, data.get("organism", "Homo sapiens"), seq_type, sequence,
             stats["length"], stats["a_count"], stats["t_count"], stats["c_count"],
             stats["g_count"], stats["n_count"], stats["gc_content"], user["uid"]),
        )
        sid = db.fetchone("SELECT id FROM sequence WHERE accession = ?", (accession,))["id"]
        write_log(db, "create_sequence", "sequence", sid, f"新增序列 {accession}", user_id=user["uid"])
    return jsonify({"id": sid, "accession": accession, "seq_type": seq_type, **stats}), 201


@bp.put("/<int:sid>")
@login_required
def update_sequence(sid: int):
    data = request.get_json(silent=True) or {}
    user = current_user()
    with session_scope() as db:
        row = db.fetchone("SELECT * FROM sequence WHERE id = ?", (sid,))
        if not row:
            return jsonify({"error": "序列不存在"}), 404
        db.execute(
            "UPDATE sequence SET gene_name = ?, organism = ?, accession = ? WHERE id = ?",
            (data.get("gene_name", row["gene_name"]), data.get("organism", row["organism"]),
             data.get("accession", row["accession"]), sid),
        )
        write_log(db, "update_sequence", "sequence", sid, f"更新序列元数据 #{sid}", user_id=user["uid"])
    return jsonify({"message": "序列元数据已更新"})


@bp.delete("/<int:sid>")
@login_required
def delete_sequence(sid: int):
    user = current_user()
    with session_scope() as db:
        row = db.fetchone("SELECT accession FROM sequence WHERE id = ?", (sid,))
        if not row:
            return jsonify({"error": "序列不存在"}), 404
        db.execute("DELETE FROM sequence WHERE id = ?", (sid,))
        write_log(db, "delete_sequence", "sequence", sid, f"删除序列 {row['accession']}", user_id=user["uid"])
    return jsonify({"message": "已删除"})


@bp.get("/<int:sid>/composition")
def composition(sid: int):
    with session_scope() as db:
        row = db.fetchone("SELECT sequence, seq_type FROM sequence WHERE id = ?", (sid,))
        if not row:
            return jsonify({"error": "序列不存在"}), 404
    return jsonify(compute_composition(row["sequence"], row["seq_type"]))
