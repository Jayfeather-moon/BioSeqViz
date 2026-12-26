"""应用配置：仅从环境变量或 .env 读取，密钥与数据库凭据禁止硬编码入库。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # BioSeqViz/


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///database/bioseqviz_dev.db")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-secret-change-in-production")
FLASK_DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://127.0.0.1:5173")
LOG_DIR = Path(os.environ.get("LOG_DIR", str(BASE_DIR / "logs")))
