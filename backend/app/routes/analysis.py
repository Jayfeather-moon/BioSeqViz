"""BioViz 专业分析引擎接口：联动总览、四类分析、方案保存与历史回存。"""
import json

from flask import Blueprint, jsonify, request

from ..db import session_scope
from ..logging_util import write_log
from ..security import current_user, login_required
from ..services import pharmacology, quality, survival, volcano

bp = Blueprint("analysis", __name__, url_prefix="/api/analysis")


def _load_sequences(db, sequence_ids):
    if not sequence_ids:
        return []
    placeholders = ",".join("?" for _ in sequence_ids)
    return db.fetchall(f"SELECT * FROM sequence WHERE id IN ({placeholders})", sequence_ids)


@bp.post("/overview")
def overview():
    data = request.get_json(silent=True) or {}
    ids = [int(x) for x in data.get("sequence_ids", []) if str(x).isdigit()]
    with session_scope() as db:
        rows = _load_sequences(db, ids)
        ann_versions = {}
        for r in rows:
            v = db.fetchone("SELECT COALESCE(MAX(version), 0) AS v FROM annotation WHERE sequence_id = ?", (r["id"],))
            ann_versions[r["id"]] = v["v"]
    nucleic = [r for r in rows if r["seq_type"] != "PROTEIN"]
    total_len = sum(r["length"] for r in rows)
    avg_gc = round(sum(r["gc_content"] for r in nucleic) / len(nucleic), 2) if nucleic else 0.0
    scan = quality.privacy_scan([r["sequence"] for r in rows] + [r["gene_name"] for r in rows])
    qscore = quality.quality_score(rows)
    return jsonify({
        "sequence_count": len(rows), "total_length": total_len, "avg_gc": avg_gc,
        "privacy_passed": scan["passed"], "privacy_findings": scan["findings"],
        "quality_score": qscore["score"], "batch_effect": quality.batch_effect_hint([r["gc_content"] for r in nucleic]),
        "annotation_versions": sum(ann_versions.values()),
        "gc_bars": [{"accession": r["accession"], "gene_name": r["gene_name"], "gc_content": r["gc_content"]}
                    for r in nucleic],
    })


@bp.post("/quality")
def quality_scan():
    data = request.get_json(silent=True) or {}
    ids = [int(x) for x in data.get("sequence_ids", []) if str(x).isdigit()]
    with session_scope() as db:
        rows = _load_sequences(db, ids)
    texts = [r["sequence"] for r in rows] + [r["gene_name"] for r in rows]
    scan = quality.privacy_scan(texts)
    score = quality.quality_score(rows)
    batch = quality.batch_effect_hint([r["gc_content"] for r in rows if r["seq_type"] != "PROTEIN"])
    return jsonify({"privacy": scan, "quality": score, "batch_effect": batch})


@bp.post("/volcano")
def analyze_volcano():
    data = request.get_json(silent=True) or {}
    fc = float(data.get("fc_cutoff", 1.0))
    p = float(data.get("p_cutoff", 1.3))
    return jsonify(volcano.analyze_volcano(fc, p))


@bp.post("/dose")
@bp.post("/ic50")
def analyze_dose():
    data = request.get_json(silent=True) or {}
    if data.get("concentrations") and data.get("inhibitions"):
        return jsonify(pharmacology.fit_ic50(data["concentrations"], data["inhibitions"]))
    selected = data.get("compounds")
    return jsonify({"curves": pharmacology.dose_curves(selected), "model": "4-parameter Logistic"})


@bp.post("/km")
def analyze_km():
    data = request.get_json(silent=True) or {}
    return jsonify(survival.km_analysis(data.get("gene", "BRCA1")))


@bp.post("/plate")
def analyze_plate():
    data = request.get_json(silent=True) or {}
    size = int(data.get("size", 96))
    if size not in (96, 384):
        raise ValueError("孔板规格仅支持 96 或 384")
    return jsonify(pharmacology.plate_screen(size))


@bp.post("/save")
@login_required
def save_analysis():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip() or "未命名分析方案"
    analysis_type = str(data.get("analysis_type", "overview"))
    ids = [int(x) for x in data.get("input_sequence_ids", []) if str(x).isdigit()]
    params = data.get("params", {})
    payload = data.get("result_payload", {})
    user = current_user()
    with session_scope() as db:
        db.execute(
            """INSERT INTO analysis_result
               (user_id, title, analysis_type, input_sequence_ids, params, result_payload)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user["uid"], title, analysis_type, json.dumps(ids, ensure_ascii=False),
             json.dumps(params, ensure_ascii=False), json.dumps(payload, ensure_ascii=False)),
        )
        rid = db.fetchone("SELECT LAST_INSERT_ROWID() AS id")["id"] if db.dialect == "sqlite" else db.conn.insert_id()
        write_log(db, "save_analysis", "analysis_result", rid, f"保存分析方案：{title}", user_id=user["uid"])
    return jsonify({"id": rid, "title": title, "analysis_type": analysis_type}), 201


@bp.get("/history")
@login_required
def analysis_history():
    user = current_user()
    with session_scope() as db:
        rows = db.fetchall(
            "SELECT * FROM analysis_result WHERE user_id = ? ORDER BY id DESC LIMIT 50", (user["uid"],)
        )
    for r in rows:
        for key in ("input_sequence_ids", "params", "result_payload"):
            try:
                r[key] = json.loads(r[key])
            except Exception:
                pass
    return jsonify({"items": rows, "total": len(rows)})
