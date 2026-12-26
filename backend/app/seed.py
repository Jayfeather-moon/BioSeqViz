"""脱敏/模拟示例数据初始化：不含任何真实患者或真实临床数据。"""
import json
import random

from .db import session_scope
from .security import hash_password
from .services.stats import compute_composition

SAMPLE_SEQUENCES = [
    ("SIM_TP53_001", "TP53", "Homo sapiens", "DNA", 240, "肿瘤抑制基因模拟片段", "cell cycle arrest", "GO:0007050"),
    ("SIM_EGFR_002", "EGFR", "Homo sapiens", "DNA", 270, "表皮生长因子受体模拟片段", "MAPK signaling", "GO:0007173"),
    ("SIM_BRCA1_003", "BRCA1", "Homo sapiens", "DNA", 230, "DNA 修复相关模拟片段", "homologous recombination", "GO:0000724"),
    ("SIM_KRAS_004", "KRAS", "Homo sapiens", "DNA", 210, "小 GTP 酶模拟片段", "Ras signaling", "GO:0007265"),
    ("SIM_MYC_005", "MYC", "Homo sapiens", "DNA", 220, "转录因子模拟片段", "cell proliferation", "GO:0008284"),
    ("SIM_PTEN_006", "PTEN", "Homo sapiens", "DNA", 250, "磷酸酶模拟片段", "PI3K-Akt signaling", "GO:0016311"),
    ("SIM_VEGFA_007", "VEGFA", "Homo sapiens", "RNA", 200, "血管生成因子模拟转录本", "angiogenesis", "GO:0001525"),
    ("SIM_IL6_008", "IL6", "Homo sapiens", "RNA", 190, "炎症因子模拟转录本", "cytokine signaling", "GO:0006954"),
]

TAGS = [
    ("肿瘤标志物", "#F56C6C"),
    ("药物靶点", "#409EFF"),
    ("差异表达", "#E6A23C"),
    ("模拟数据集", "#67C23A"),
    ("优先复核", "#909399"),
]


def _mock_sequence(length: int, seq_type: str, rng: random.Random) -> str:
    alphabet = "ATCGN" if seq_type == "DNA" else "AUGCN"
    weights = [28, 22, 22, 24, 4] if seq_type == "DNA" else [28, 22, 22, 24, 4]
    return "".join(rng.choices(alphabet, weights=weights, k=length))


def seed_if_empty() -> None:
    with session_scope() as db:
        existing = db.fetchone("SELECT COUNT(*) AS c FROM sys_user")
        if existing and existing["c"] > 0:
            return
        salt, hashed = hash_password("demo123456")
        db.execute(
            "INSERT INTO sys_user (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
            ("demo", hashed, salt, "researcher"),
        )
        user_id = db.execute("SELECT id FROM sys_user WHERE username = ?", ("demo",)).fetchone()[0]

        rng = random.Random(20261226)
        seq_ids = {}
        for accession, gene, organism, seq_type, length, desc, pathway, go in SAMPLE_SEQUENCES:
            seq = _mock_sequence(length, seq_type, rng)
            stats = compute_composition(seq, seq_type)
            db.execute(
                """INSERT INTO sequence
                   (accession, gene_name, organism, seq_type, sequence, length,
                    a_count, t_count, c_count, g_count, n_count, gc_content, owner_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (accession, gene, organism, seq_type, seq, stats["length"],
                 stats["a_count"], stats["t_count"], stats["c_count"], stats["g_count"],
                 stats["n_count"], stats["gc_content"], user_id),
            )
            sid = db.execute("SELECT id FROM sequence WHERE accession = ?", (accession,)).fetchone()[0]
            seq_ids[gene] = sid
            db.execute(
                """INSERT INTO annotation (sequence_id, version, go_term, description, pathway, reference_pubmed, created_by)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (sid, 1, go, desc + "（初版模拟注释）", pathway, "SIM-PUBMED-0001", user_id),
            )
            if gene in ("TP53", "EGFR", "BRCA1"):
                db.execute(
                    """INSERT INTO annotation (sequence_id, version, go_term, description, pathway, reference_pubmed, created_by)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (sid, 2, go, desc + "（复核补充功能位点说明）", pathway, "SIM-PUBMED-0002", user_id),
                )

        tag_ids = {}
        for name, color in TAGS:
            db.execute("INSERT INTO tag (name, color) VALUES (?, ?)", (name, color))
            tag_ids[name] = db.execute("SELECT id FROM tag WHERE name = ?", (name,)).fetchone()[0]

        for gene, tag_name in [
            ("TP53", "肿瘤标志物"), ("EGFR", "药物靶点"), ("BRCA1", "肿瘤标志物"),
            ("KRAS", "药物靶点"), ("VEGFA", "差异表达"), ("IL6", "差异表达"),
        ]:
            db.execute("INSERT INTO sequence_tag (sequence_id, tag_id) VALUES (?, ?)", (seq_ids[gene], tag_ids[tag_name]))
        for gene in ("TP53", "EGFR", "BRCA1", "KRAS"):
            db.execute("INSERT INTO sequence_tag (sequence_id, tag_id) VALUES (?, ?)", (seq_ids[gene], tag_ids["模拟数据集"]))

        for gene in ("TP53", "EGFR", "BRCA1"):
            db.execute(
                "INSERT INTO collection (user_id, sequence_id, note) VALUES (?, ?, ?)",
                (user_id, seq_ids[gene], "候选靶点，待送入分析工作台"),
            )

        db.execute(
            """INSERT INTO analysis_result (user_id, title, analysis_type, input_sequence_ids, params, result_payload)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, "示例：TP53/EGFR 质量与隐私扫描", "quality",
             json.dumps([seq_ids["TP53"], seq_ids["EGFR"]]),
             json.dumps({"scan_sensitive": True}),
             json.dumps({"summary": "模拟数据无敏感患者字段，质量评分 96"})
            ),
        )
        db.execute(
            "INSERT INTO operation_logs (user_id, action, target_type, target_id, detail, ip) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, "seed", "database", "init", "初始化脱敏模拟示例数据 8 条序列", "127.0.0.1"),
        )
