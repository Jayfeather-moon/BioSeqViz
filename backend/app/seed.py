"""示例数据初始化：与融合版原型一致的公共数据库序列片段，无任何真实患者数据。"""
import json

from .db import session_scope
from .security import hash_password
from .services.stats import compute_composition

# 结构与 bioseqviz-prototype.html 中 SEQUENCES 保持一致
SAMPLE_SEQUENCES = [
    {
        "accession": "NM_000546", "gene_name": "TP53", "organism": "Homo sapiens", "seq_type": "DNA",
        "sequence": "ACGTACGTGGATCCATGGGAGGCCGGCAGGCGCACGTACGTACGTGGATCCATGAAGGAGCCGCAGTCAGATCCTAGCGTACGTGGCCACTGACAAG",
        "tags": ["肿瘤相关", "已注释"], "favorite": True,
        "annotations": [
            (3, "GO:0003677", "DNA 结合 / 转录调控", "DNA binding", "PMID:29222674"),
            (2, "GO:0006915", "细胞凋亡过程", "apoptotic process", "PMID:11535295"),
        ],
    },
    {
        "accession": "NM_000415", "gene_name": "CDKN2A", "organism": "Homo sapiens", "seq_type": "DNA",
        "sequence": "ATGGAGCCGGCGCGCGTGGGGCCGCGGGGCCGCGGGGCCGGGCGGGTGGGTGGGTGGGTGGGCGGCCGCGGGGCCGGAGCCGCGCGCGGAG",
        "tags": ["肿瘤相关", "待验证"], "favorite": True,
        "annotations": [(2, "GO:0005524", "细胞周期蛋白依赖激酶抑制", "cell cycle", "PMID:12140549")],
    },
    {
        "accession": "NM_005380", "gene_name": "EGFR", "organism": "Homo sapiens", "seq_type": "DNA",
        "sequence": "ATGCGACCCTCCGGGACGGCCGGGGCAGCGCTCCTCCGAGGCGGAGCGCGCGCTCCGGGAGCCGGAGCGAGCCGCGGCCGGAGCCGGGC",
        "tags": ["靶点", "已注释"], "favorite": False,
        "annotations": [(4, "GO:0004713", "蛋白酪氨酸激酶活性", "MAPK signaling", "PMID:19669247")],
    },
    {
        "accession": "NM_000314", "gene_name": "PTEN", "organism": "Homo sapiens", "seq_type": "DNA",
        "sequence": "ATGGCAGCCGCTTCGGGGACGTCTGACTGGGCAGGTGGCGCTTCGGGGACGTCTGACTGGGCAGGTGGCGCTCCCGCGCCGCGGCCGC",
        "tags": ["肿瘤相关"], "favorite": False,
        "annotations": [(2, "GO:0004427", "磷酸酶活性 / PI3K 通路负调控", "PI3K-Akt signaling", "PMID:10074583")],
    },
    {
        "accession": "NR_003327", "gene_name": "MALAT1", "organism": "Homo sapiens", "seq_type": "RNA",
        "sequence": "AUGGCUUUGGGCGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGCGGGGUGGGC",
        "tags": ["lncRNA", "待验证"], "favorite": False,
        "annotations": [(1, "GO:0003723", "长链非编码 RNA / 剪接调控", "RNA splicing", "PMID:16199866")],
    },
    {
        "accession": "NM_001301717", "gene_name": "BRCA1", "organism": "Homo sapiens", "seq_type": "DNA",
        "sequence": "ATGGATTTATCTGCTCTTCGCGTTGAAGAAGTACAAAATGTCATTAATGCTATGCAGAAAATCTTAGAGTGTCCCATCTGTCTGAA",
        "tags": ["肿瘤相关", "已注释"], "favorite": True,
        "annotations": [(5, "GO:0004842", "DNA 损伤修复 / 泛素连接酶", "homologous recombination", "PMID:11027677")],
    },
    {
        "accession": "NP_000537", "gene_name": "TP53", "organism": "Homo sapiens", "seq_type": "PROTEIN",
        "sequence": (
            "MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGPDEAPRMPEAAPPVAPAPAAPTPAAPAPAPSWPLSSSVPSQKTYQGSYGFRLGFLHSGTAKSVTCTYSPALNKMFCQLAKTCPVQLWVDSTPPPGTRVRAMAIYKQSQHMTEVVRRCPHHERCSDSDGLAPPQHLIRVEGNLRVEYLDDRNTFRHSVVVPYEPPEVGSDCTTIHYNYMCNSSCMGGMNRRPILTIITLEDSSGNLLGRNSFEVRVCACPGRDRRTEEENLRKKGEPHHELPPGSTKRALPNNTSSSPQPKKKPLDGEYFTLQIRGRERFEMFRELNEALELKDAQAGKEPGGSRAHSSHLKSKKGQSTSRHKKLMFKTEGPDSD"
        ),
        "tags": ["蛋白", "已注释"], "favorite": False,
        "annotations": [(3, "GO:0003677", "肿瘤蛋白 p53（翻译产物）", "DNA binding", "UniProt:P04637")],
    },
]

TAGS = [
    ("肿瘤相关", "#F56C6C"),
    ("已注释", "#409EFF"),
    ("待验证", "#E6A23C"),
    ("靶点", "#0F6E56"),
    ("lncRNA", "#534AB7"),
    ("蛋白", "#909399"),
]


def seed_if_empty() -> None:
    with session_scope() as db:
        existing = db.fetchone("SELECT COUNT(*) AS c FROM sys_user")
        if existing and existing["c"] > 0:
            return
        salt, hashed = hash_password("demo123456")
        try:
            db.execute(
                "INSERT INTO sys_user (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
                ("demo", hashed, salt, "researcher"),
            )
        except Exception:
            # 多 worker 并发初始化时用户可能已由其他进程创建，仅在确实不存在时抛出异常
            if not db.fetchone("SELECT id FROM sys_user WHERE username = ?", ("demo",)):
                raise
        user_id = db.fetchone("SELECT id FROM sys_user WHERE username = ?", ("demo",))["id"]

        seq_ids = {}
        for item in SAMPLE_SEQUENCES:
            stats = compute_composition(item["sequence"], item["seq_type"])
            db.execute(
                """INSERT INTO sequence
                   (accession, gene_name, organism, seq_type, sequence, length,
                    a_count, t_count, c_count, g_count, n_count, gc_content, owner_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (item["accession"], item["gene_name"], item["organism"], item["seq_type"],
                 item["sequence"], stats["length"], stats["a_count"], stats["t_count"],
                 stats["c_count"], stats["g_count"], stats["n_count"], stats["gc_content"], user_id),
            )
            sid = db.fetchone("SELECT id FROM sequence WHERE accession = ?", (item["accession"],))["id"]
            seq_ids[item["accession"]] = sid
            for version, go_term, desc, pathway, ref in item["annotations"]:
                db.execute(
                    """INSERT INTO annotation (sequence_id, version, go_term, description, pathway, reference_pubmed, created_by)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (sid, version, go_term, desc, pathway, ref, user_id),
                )

        tag_ids = {}
        for name, color in TAGS:
            db.execute("INSERT INTO tag (name, color) VALUES (?, ?)", (name, color))
            tag_ids[name] = db.execute("SELECT id FROM tag WHERE name = ?", (name,)).fetchone()[0]
        for item in SAMPLE_SEQUENCES:
            sid = seq_ids[item["accession"]]
            for tag_name in item["tags"]:
                db.execute("INSERT INTO sequence_tag (sequence_id, tag_id) VALUES (?, ?)", (sid, tag_ids[tag_name]))
            if item["favorite"]:
                db.execute(
                    "INSERT INTO collection (user_id, sequence_id, note) VALUES (?, ?, ?)",
                    (user_id, sid, "候选靶点，待送入分析工作台"),
                )

        db.execute(
            """INSERT INTO analysis_result (user_id, title, analysis_type, input_sequence_ids, params, result_payload)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, "示例：TP53/EGFR 质量与隐私扫描", "quality",
             json.dumps([seq_ids["NM_000546"], seq_ids["NM_005380"]]),
             json.dumps({"scan_sensitive": True}),
             json.dumps({"summary": "公共数据库序列片段无敏感患者字段，质量评分 96"})),
        )
        db.execute(
            "INSERT INTO operation_logs (user_id, action, target_type, target_id, detail, ip) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, "seed", "database", "init", "初始化公共数据库示例序列 7 条", "127.0.0.1"),
        )
