"""序列碱基组成与 GC 含量统计（GC 分母不含 N）。"""
from collections import Counter


def compute_composition(seq: str, seq_type: str = "DNA"):
    upper = seq.upper()
    counts = Counter(upper)
    length = len(upper)
    a = counts.get("A", 0)
    t = counts.get("T", 0)
    c = counts.get("C", 0)
    g = counts.get("G", 0)
    n = counts.get("N", 0)
    effective = length - n
    gc = round((g + c) / effective * 100, 2) if (effective > 0 and seq_type in ("DNA", "RNA")) else 0.0
    alphabet = {"DNA": "ATCGN", "RNA": "AUGCN"}.get(seq_type, "ACDEFGHIKLMNPQRSTVWY")
    distribution = [
        {"base": ch, "count": counts.get(ch, 0), "ratio": round(counts.get(ch, 0) / length * 100, 2)}
        for ch in alphabet
    ]
    return {
        "length": length,
        "a_count": a,
        "t_count": t,
        "c_count": c,
        "g_count": g,
        "n_count": n,
        "gc_content": gc,
        "distribution": distribution,
    }
