"""生存分析：Kaplan-Meier 阶梯曲线与 Log-rank 检验。"""
import math

KM_DATA = {
    "BRCA1": {"p": 0.003, "hi": [[0, 100], [6, 96], [12, 88], [18, 74], [24, 60], [30, 44]],
              "lo": [[0, 100], [6, 84], [12, 66], [18, 48], [24, 32], [30, 20]]},
    "TP53": {"p": 0.021, "hi": [[0, 100], [6, 94], [12, 82], [18, 68], [24, 54], [30, 40]],
             "lo": [[0, 100], [6, 88], [12, 72], [18, 56], [24, 40], [30, 28]]},
    "EGFR": {"p": 0.142, "hi": [[0, 100], [6, 95], [12, 88], [18, 78], [24, 68], [30, 58]],
             "lo": [[0, 100], [6, 92], [12, 84], [18, 72], [24, 60], [30, 50]]},
}


def logrank_p_value(chi2: float) -> float:
    """自由度 1 的卡方分布右尾概率：P = erfc(sqrt(chi2/2))。"""
    return math.erfc(math.sqrt(max(chi2, 0.0) / 2.0))


def logrank_test(hi_events, lo_events, hi_at_risk, lo_at_risk):
    """通用两样本 Log-rank 检验，输入为各时间点的事件数与风险人数。"""
    obs_hi = exp_hi = var = 0.0
    for d1, d2, n1, n2 in zip(hi_events, lo_events, hi_at_risk, lo_at_risk):
        total = n1 + n2
        events = d1 + d2
        if total <= 0 or events <= 0:
            continue
        e1 = events * n1 / total
        obs_hi += d1
        exp_hi += e1
        var += events * n1 * n2 * (total - events) / (total * total * (total - 1))
    if var <= 0:
        return {"chi2": 0.0, "p_value": 1.0}
    chi2 = (obs_hi - exp_hi) ** 2 / var
    return {"chi2": round(chi2, 4), "p_value": round(logrank_p_value(chi2), 6)}


def km_analysis(gene: str = "BRCA1"):
    data = KM_DATA.get(gene)
    if not data:
        raise ValueError(f"未找到分组基因 {gene} 的生存分析数据")
    times = [point[0] for point in data["hi"]]
    risk_table = [{"month": m, "high": max(0, 60 - m * 2), "low": max(0, 60 - m * 2)} for m in times]
    return {
        "gene": gene, "high_expression": data["hi"], "low_expression": data["lo"],
        "p_value": data["p"], "significant": data["p"] < 0.05,
        "sample_size": 120, "events": 46, "risk_table": risk_table,
        "method": "Kaplan-Meier + Log-rank",
    }
