"""FASTA 批量导入接口：解析、校验、统计入库并生成初版注释。"""
from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import current_user, login_required
from ..services.fasta import parse_fasta
from ..services.stats import compute_composition

bp = Blueprint("import_fasta", __name__, url_prefix="/api/sequences")


@bp.post("/import-fasta")
@bp.post("/import")
@login_required
def import_fasta():
    data = request.get_json(silent=True) or {}
    text = data.get("fasta_text", "")
    if not text and "file" in request.files:
        text = request.files["file"].read().decode("utf-8", errors="replace")
    if not str(text).strip():
        return jsonify({"error": "请提供 FASTA 文本或上传 .fa/.fasta 文件"}), 400
    try:
        records = parse_fasta(str(text))
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    user = current_user()
    imported, skipped, errors = [], [], []
    with session_scope() as db:
        for rec in records:
            try:
                exists = db.fetchone("SELECT id FROM sequence WHERE accession = ?", (rec["accession"],))
                if exists:
                    skipped.append({"accession": rec["accession"], "reason": "accession 已存在"})
                    continue
                stats = compute_composition(rec["sequence"], rec["seq_type"])
                db.execute(
                    """INSERT INTO sequence
                       (accession, gene_name, organism, seq_type, sequence, length,
                        a_count, t_count, c_count, g_count, n_count, gc_content, owner_id)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (rec["accession"], rec["gene_name"], rec["organism"], rec["seq_type"],
                     rec["sequence"], stats["length"], stats["a_count"], stats["t_count"],
                     stats["c_count"], stats["g_count"], stats["n_count"], stats["gc_content"], user["uid"]),
                )
                sid = db.fetchone("SELECT id FROM sequence WHERE accession = ?", (rec["accession"],))["id"]
                db.execute(
                    """INSERT INTO annotation (sequence_id, version, go_term, description, pathway, created_by)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (sid, 1, "", "FASTA 导入自动生成初版记录", "", user["uid"]),
                )
                imported.append({"id": sid, "accession": rec["accession"], "gene_name": rec["gene_name"],
                                 "seq_type": rec["seq_type"], "gc_content": stats["gc_content"]})
            except ValueError as err:
                errors.append({"accession": rec["accession"], "reason": str(err)})
        write_log(db, "import_fasta", "sequence", "batch",
                  f"FASTA 导入：成功 {len(imported)}，跳过 {len(skipped)}，错误 {len(errors)}", user_id=user["uid"])
    return jsonify({"imported": imported, "skipped": skipped, "errors": errors,
                    "total_parsed": len(records)}), 201
