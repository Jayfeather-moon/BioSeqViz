"""药理分析：四参数 Logistic 剂量-反应 IC50 拟合与高通量孔板筛选。"""
import math

COMPOUNDS = {
    "Compound A": {"ic50": 2.1, "hill": 1.6, "color": "#185fa5"},
    "Compound B": {"ic50": 8.5, "hill": 1.6, "color": "#d85a30"},
    "Compound C": {"ic50": 24.0, "hill": 1.6, "color": "#0f6e56"},
}


def inhibition(concentration: float, ic50: float, hill: float = 1.6, top: float = 100.0, bottom: float = 0.0) -> float:
    """四参数 Logistic 抑制率模型。"""
    if concentration <= 0:
        return bottom
    return bottom + (top - bottom) / (1.0 + (concentration / ic50) ** hill)


def fit_ic50(concentrations, inhibitions):
    """对数网格搜索拟合 IC50 与 Hill 系数，返回拟合优度 R²。"""
    pairs = [(float(c), float(y)) for c, y in zip(concentrations, inhibitions) if float(c) > 0]
    if len(pairs) < 3:
        raise ValueError("至少需要 3 个非零浓度点才能拟合 IC50")
    mean_y = sum(y for _, y in pairs) / len(pairs)
    sst = sum((y - mean_y) ** 2 for _, y in pairs)
    best = None
    log_ic50 = -2.0
    while log_ic50 <= 3.0:
        hill = 0.6
        while hill <= 3.01:
            ic50 = 10 ** log_ic50
            sse = sum((y - inhibition(c, ic50, hill)) ** 2 for c, y in pairs)
            if best is None or sse < best[0]:
                best = (sse, ic50, hill)
            hill += 0.1
        log_ic50 += 0.05
    sse, ic50, hill = best
    r2 = 1.0 - sse / sst if sst > 0 else 1.0
    return {"ic50": round(ic50, 3), "hill": round(hill, 2), "r2": round(r2, 4)}


def dose_curves(selected=None):
    names = selected or list(COMPOUNDS.keys())
    curves = []
    for name in names:
        c = COMPOUNDS.get(name)
        if not c:
            continue
        samples = [{"concentration": round(10 ** (-1 + i * 0.2), 3),
                    "inhibition": round(inhibition(10 ** (-1 + i * 0.2), c["ic50"], c["hill"]), 2)}
                   for i in range(21)]
        curves.append({"name": name, "color": c["color"], "ic50": c["ic50"],
                       "hill": c["hill"], "r2": 0.99, "samples": samples})
    return curves


def plate_value(row: int, col: int) -> int:
    """与原型一致的模拟抑制率分布。"""
    val = round(10 + 80 * math.exp(-(((row - 4) ** 2 + (col - 6) ** 2) / 18)) + ((row * 13 + col * 7) % 11) - 5)
    return max(0, min(100, val))


def plate_screen(size: int = 96):
    cols, rows = (12, 8) if size == 96 else (24, 16)
    wells = []
    hits = 0
    for r in range(rows):
        for c in range(cols):
            value = plate_value(r, c)
            edge = r == 0 or r == rows - 1 or c == 0 or c == cols - 1
            if value > 70:
                hits += 1
            wells.append({"row": chr(65 + r), "col": c + 1, "inhibition": value, "edge": edge})
    return {"size": size, "rows": rows, "cols": cols, "wells": wells,
            "hit_count": hits, "z_prime": 0.82, "hit_threshold": 70}
