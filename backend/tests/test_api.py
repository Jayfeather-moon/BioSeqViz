"""后端接口自检脚本：python tests/test_api.py（使用 Flask test_client，无需启动服务）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import create_app  # noqa: E402

app = create_app()
client = app.test_client()
token = client.post("/api/auth/login", json={"username": "demo", "password": "demo123456"}).json["token"]
auth = {"Authorization": "Bearer " + token}


def check(name, resp, expect=200):
    assert resp.status_code == expect, f"{name}: expected {expect}, got {resp.status_code} {resp.json}"
    print(f"PASS {name} -> {resp.status_code}")
    return resp.json


check("健康检查", client.get("/api/health"))
items = check("序列多维检索", client.get("/api/sequences?keyword=TP53"))["items"]
assert len(items) >= 2, "应包含 TP53 DNA 与蛋白两条记录"
check("序列详情", client.get(f"/api/sequences/{items[0]['id']}"))
check("注释版本", client.get(f"/api/sequences/{items[0]['id']}/annotations"))["total"] >= 1
assert len(check("标签列表", client.get("/api/tags"))["items"]) >= 1
check("我的收藏", client.get("/api/me/collections", headers=auth))["total"] >= 1
check("总览联动", client.post("/api/analysis/overview", json={"sequence_ids": [i["id"] for i in items]}))
check("质量隐私扫描", client.post("/api/analysis/quality", json={"sequence_ids": [i["id"] for i in items]}))
check("火山图", client.post("/api/analysis/volcano", json={"fc_cutoff": 1.0, "p_cutoff": 1.3}))["up_count"] > 0
check("剂量反应", client.post("/api/analysis/dose", json={}))["curves"][0]["ic50"] == 2.1
check("KM生存", client.post("/api/analysis/km", json={"gene": "BRCA1"}))["p_value"] == 0.003
check("孔板筛选", client.post("/api/analysis/plate", json={"size": 384}))["size"] == 384
check("方案保存", client.post("/api/analysis/save", headers=auth,
                          json={"title": "自检方案", "analysis_type": "volcano",
                                "input_sequence_ids": [1], "params": {}, "result_payload": {}}), 201)
check("方案历史", client.get("/api/analysis/history", headers=auth))["total"] >= 1
check("操作日志", client.get("/api/logs", headers=auth))["total"] >= 1
print("ALL API CHECKS PASSED")
