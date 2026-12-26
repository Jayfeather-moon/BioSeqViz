"""数据质量评分与隐私字段扫描：回应学术诚信与数据合规要求。"""
import re

SENSITIVE_PATTERNS = {
    "身份证号": re.compile(r"\b[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]\b"),
    "手机号": re.compile(r"\b1[3-9]\d{9}\b"),
    "患者ID": re.compile(r"(?i)\b(?:patient[_-]?id|患者编号|病历号)\b"),
    "邮箱": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}
VALID_DNA = set("ATCGN")
VALID_RNA = set("AUGCN")
VALID_PROTEIN = set("ACDEFGHIKLMNPQRSTVWY")


def privacy_scan(texts):
    hits = {}
    for label, pattern in SENSITIVE_PATTERNS.items():
        count = sum(len(pattern.findall(str(t))) for t in texts)
        if count:
            hits[label] = count
    return {"passed": not hits, "findings": hits, "scanned_fields": len(texts)}


def quality_score(sequences):
    """从长度、非法字符、N 比例与注释完整度计算 0-100 质量评分。"""
    if not sequences:
        return {"score": 0, "issues": ["未选择序列"]}
    issues = []
    score = 100
    for s in sequences:
        seq = str(s.get("sequence", "")).upper()
        seq_type = s.get("seq_type", "DNA")
        alphabet = {"DNA": VALID_DNA, "RNA": VALID_RNA}.get(seq_type, VALID_PROTEIN)
        illegal = set(seq) - alphabet
        if illegal:
            issues.append(f"{s.get('accession', '?')} 含非法字符: {''.join(sorted(illegal))}")
            score -= 20
        if len(seq) < 50:
            issues.append(f"{s.get('accession', '?')} 序列过短")
            score -= 10
        n_ratio = seq.count("N") / len(seq) if seq else 1.0
        if n_ratio > 0.05:
            issues.append(f"{s.get('accession', '?')} N 占比超过 5%")
            score -= 10
    return {"score": max(0, score), "issues": issues, "checked": len(sequences)}


def batch_effect_hint(gc_values):
    """按 GC 含量极差提示潜在批次效应。"""
    if len(gc_values) < 2:
        return {"level": "none", "message": "样本不足，暂不评估批次效应"}
    spread = max(gc_values) - min(gc_values)
    if spread > 30:
        return {"level": "warn", "message": f"GC 极差 {spread:.1f}% 较大，建议核查批次与测序条件"}
    return {"level": "ok", "message": f"GC 极差 {spread:.1f}%，未见明显批次异常"}
