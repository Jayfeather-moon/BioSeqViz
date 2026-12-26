"""差异表达分析：BH-FDR 多重检验校正与双阈值火山图数据。"""
import math

# 模拟差异表达统计结果（log2FC, -log10 原始 P），不含真实患者数据
GENES = [
    ("TP53", 2.4, 5.2), ("CDKN2A", 3.1, 4.4), ("BRCA1", -2.8, 4.8), ("EGFR", 1.9, 3.1),
    ("PTEN", -1.5, 2.6), ("MALAT1", 0.8, 1.4), ("MYC", 2.9, 6.1), ("VEGFA", 1.2, 2.2),
    ("BAX", -2.2, 3.8), ("CCND1", 0.4, 0.9), ("RB1", -3.4, 5.5), ("ERBB2", 2.1, 3.9),
    ("ATM", -1.1, 1.8), ("BCL2", 1.6, 2.9), ("KRAS", 0.9, 1.2), ("APC", -2.6, 4.1),
    ("SMAD4", -0.6, 0.7), ("CTNNB1", 1.3, 2.0), ("CDH1", -1.9, 3.2), ("PIK3CA", 0.5, 1.1),
    ("ALK", 2.7, 4.9), ("MET", 1.7, 2.5), ("ESR1", -1.3, 2.1), ("FOXO3", -2.0, 3.0),
]


def bh_fdr(p_values):
    """Benjamini-Hochberg 校正，返回与输入等长的 q 值列表。"""
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    q = [0.0] * m
    prev = 1.0
    for rank in range(m, 0, -1):
        idx = order[rank - 1]
        val = min(1.0, p_values[idx] * m / rank)
        prev = min(prev, val)
        q[idx] = prev
    return q


def analyze_volcano(fc_cutoff: float = 1.0, p_cutoff: float = 1.3):
    raw_p = [10 ** (-neg_log10_p) for _, _, neg_log10_p in GENES]
    q_values = bh_fdr(raw_p)
    points = []
    up = down = 0
    for idx, ((gene, log2fc, neg_log10_p), q) in enumerate(zip(GENES, q_values)):
        neg_log10_q = round(-math.log10(max(q, 1e-12)), 2)
        significant = abs(log2fc) >= fc_cutoff and neg_log10_q >= p_cutoff
        direction = "up" if (significant and log2fc > 0) else ("down" if significant else "ns")
        if direction == "up":
            up += 1
        elif direction == "down":
            down += 1
        points.append({
            "gene": gene, "log2fc": log2fc, "p_value": raw_p[idx],
            "q_value": round(q, 6), "neg_log10_q": neg_log10_q, "direction": direction,
            "significant": significant,
        })
    return {
        "points": points, "up_count": up, "down_count": down, "total": len(points),
        "thresholds": {"fc_cutoff": fc_cutoff, "p_cutoff": p_cutoff}, "fdr_method": "BH",
    }
